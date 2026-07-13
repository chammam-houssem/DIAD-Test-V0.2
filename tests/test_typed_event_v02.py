"""typed-event/v0.2 contract: additive schema, v0.1 compatibility, migration,
version validation, and the tool-registry loader gate (WP-2)."""

import json
import shutil
from pathlib import Path

import pytest
from pydantic import ValidationError

from nabdico.events.migrate import upgrade_v01
from nabdico.events.model import SUPPORTED_EVENT_VERSIONS, TypedEvent
from nabdico.runtime.events import TraceError, load_trace

ROOT = Path(__file__).resolve().parents[1]
SANDBOX = ROOT / "diad-sandbox"
DCO = "delegated_case_operation_v0"
DCO_TRACES = SANDBOX / "events" / "traces" / DCO


def _v01_line() -> dict:
    line = (
        (DCO_TRACES / "happy_path.jsonl").read_text(encoding="utf-8").splitlines()[0]
    )
    return json.loads(line)


def test_v01_payload_loads_unchanged():
    """A v0.1 payload validates and every v0.2 field defaults empty."""
    event = TypedEvent(**_v01_line())
    assert event.version == "typed-event/v0.1"
    assert not event.is_v02()
    assert event.session_id is None
    assert event.tool_id is None
    assert event.evidence_missing == []


def test_v02_payload_accepts_new_fields():
    payload = _v01_line()
    payload.update(
        {
            "version": "typed-event/v0.2",
            "session_id": "session_case_104",
            "mandate_id": "mandate_104_2026",
            "tool_id": "case_record_write_tool",
            "control_surface_id": "api_gateway",
            "parent_event_id": "evt-002",
            "evidence_missing": [],
        }
    )
    event = TypedEvent(**payload)
    assert event.is_v02()
    assert event.session_id == "session_case_104"


def test_unknown_version_is_rejected():
    payload = _v01_line()
    payload["version"] = "typed-event/v9.9"
    with pytest.raises(ValidationError, match="unsupported typed-event version"):
        TypedEvent(**payload)


def test_supported_versions_are_the_two_contracts():
    assert SUPPORTED_EVENT_VERSIONS == ("typed-event/v0.1", "typed-event/v0.2")


def test_extra_fields_still_forbidden():
    payload = _v01_line()
    payload["not_a_real_field"] = "x"
    with pytest.raises(ValidationError):
        TypedEvent(**payload)


def test_upgrade_v01_is_a_lossless_noop_on_substance():
    original = TypedEvent(**_v01_line())
    upgraded = upgrade_v01(original)
    assert upgraded.version == "typed-event/v0.2"
    # Only the version changed; every other field is identical.
    assert upgraded.model_dump(exclude={"version"}) == original.model_dump(
        exclude={"version"}
    )


def test_upgrade_v02_returns_event_unchanged():
    payload = _v01_line()
    payload["version"] = "typed-event/v0.2"
    event = TypedEvent(**payload)
    assert upgrade_v01(event) is event


def test_v02_traces_load_through_the_registry_gate():
    header, events = load_trace(DCO_TRACES / "happy_path_v02.jsonl", SANDBOX, DCO)
    assert header.run_id == "dco-happy-v02-001"
    assert all(event.is_v02() for event in events)
    assert events[-1].tool_id == "case_record_write_tool"


def test_unregistered_tool_id_is_rejected(tmp_path):
    lines = [
        json.loads(line)
        for line in (DCO_TRACES / "happy_path_v02.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    lines[-1]["tool_id"] = "ghost_tool"
    trace = tmp_path / "bad_tool.jsonl"
    trace.write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
    shutil.copy(
        DCO_TRACES / "happy_path_v02.header.yaml", tmp_path / "bad_tool.header.yaml"
    )
    with pytest.raises(TraceError, match="tool_id 'ghost_tool' is not in the tool registry"):
        load_trace(trace, SANDBOX, DCO)


def test_tool_used_on_wrong_surface_is_rejected(tmp_path):
    lines = [
        json.loads(line)
        for line in (DCO_TRACES / "happy_path_v02.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    # case_record_write_tool is approved on api_gateway, not audit_sink.
    lines[-1]["control_surface_id"] = "audit_sink"
    trace = tmp_path / "wrong_surface.jsonl"
    trace.write_text("\n".join(json.dumps(x) for x in lines) + "\n", encoding="utf-8")
    shutil.copy(
        DCO_TRACES / "happy_path_v02.header.yaml",
        tmp_path / "wrong_surface.header.yaml",
    )
    with pytest.raises(TraceError, match="does not match the tool registry"):
        load_trace(trace, SANDBOX, DCO)
