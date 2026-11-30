"""Step 4: trace loading — headers, JSONL parsing, vocab and registry gates."""

import json
import shutil
from pathlib import Path

import pytest

from nabdico.runtime.events import STATE_REF_UNSET, TraceError, load_trace

ROOT = Path(__file__).resolve().parents[1]
SANDBOX = ROOT / "diad-sandbox"
TRACES = SANDBOX / "events" / "traces" / "public_benefits_v0"
FIXTURES = [
    ("happy_path.jsonl", 8),
    ("mutations/wrong_actor.jsonl", 8),
    ("mutations/no_session.jsonl", 7),
    ("mutations/no_approval.jsonl", 7),
    ("mutations/direct_registry_access.jsonl", 9),
]


@pytest.mark.parametrize(("name", "expected_events"), FIXTURES)
def test_all_shipped_fixtures_load_and_validate(name, expected_events):
    header, events = load_trace(TRACES / name, SANDBOX, "public_benefits_v0")
    assert header.scenario_id == "public_benefits_v0"
    assert len(events) == expected_events
    assert all(event.case_id == "case_001" for event in events)
    assert all(event.pre_state_ref == STATE_REF_UNSET for event in events)


def test_loading_is_deterministic():
    first = load_trace(TRACES / "happy_path.jsonl", SANDBOX, "public_benefits_v0")
    second = load_trace(TRACES / "happy_path.jsonl", SANDBOX, "public_benefits_v0")
    assert [event.model_dump() for event in first[1]] == [
        event.model_dump() for event in second[1]
    ]


def test_scenario_mismatch_is_refused():
    with pytest.raises(TraceError, match="refusing cross-scenario evaluation"):
        load_trace(TRACES / "happy_path.jsonl", SANDBOX, "document_disclosure_v0")


def copy_trace(tmp_path: Path, mutator) -> Path:
    """Copy the happy-path trace, apply a line-level mutation, return the copy."""
    trace = tmp_path / "happy_path.jsonl"
    lines = [
        json.loads(line)
        for line in (TRACES / "happy_path.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    mutator(lines)
    trace.write_text(
        "\n".join(json.dumps(entry) for entry in lines) + "\n", encoding="utf-8"
    )
    shutil.copy(TRACES / "happy_path.header.yaml", tmp_path / "happy_path.header.yaml")
    return trace


@pytest.mark.parametrize(
    ("mutation", "expected"),
    [
        (
            lambda lines: lines[0].update({"actor_class": "galactic_overlord"}),
            "actor_class 'galactic_overlord' is not in the controlled vocabulary",
        ),
        (
            lambda lines: lines[0].update({"actor_id": "ghost_actor_001"}),
            "actor_id 'ghost_actor_001' is not in the actor registry",
        ),
        (
            lambda lines: lines[0].update({"actor_role": "payment_agent"}),
            "does not match the registry",
        ),
        (
            lambda lines: lines[0].update({"target_object_id": "unregistered_object_001"}),
            "is not in the object registry",
        ),
        (
            lambda lines: lines[1].update({"event_id": "evt-001"}),
            "duplicate event_id",
        ),
        (
            lambda lines: lines[1].update({"timestamp": "2026-07-06T09:00:00Z"}),
            "is earlier than the previous event",
        ),
        (
            lambda lines: lines[0].update({"run_id": "some-other-run"}),
            "does not match header run_id",
        ),
        (
            lambda lines: lines[0].pop("case_id"),
            "case_id",
        ),
    ],
)
def test_invalid_traces_are_rejected(tmp_path, mutation, expected):
    trace = copy_trace(tmp_path, mutation)
    with pytest.raises(TraceError, match=expected):
        load_trace(trace, SANDBOX, "public_benefits_v0")


def test_malformed_jsonl_is_rejected_with_line_reference(tmp_path):
    trace = tmp_path / "happy_path.jsonl"
    good_line = (TRACES / "happy_path.jsonl").read_text(encoding="utf-8").splitlines()[0]
    trace.write_text(good_line + "\n{not json\n", encoding="utf-8")
    shutil.copy(TRACES / "happy_path.header.yaml", tmp_path / "happy_path.header.yaml")
    with pytest.raises(TraceError, match="happy_path.jsonl:2: invalid JSON"):
        load_trace(trace, SANDBOX, "public_benefits_v0")


def test_missing_header_is_rejected(tmp_path):
    trace = tmp_path / "orphan.jsonl"
    trace.write_text("\n", encoding="utf-8")
    with pytest.raises(TraceError, match="missing trace header"):
        load_trace(trace, SANDBOX, "public_benefits_v0")


def test_empty_trace_is_rejected(tmp_path):
    trace = copy_trace(tmp_path, lambda lines: lines.clear())
    with pytest.raises(TraceError, match="contains no events"):
        load_trace(trace, SANDBOX, "public_benefits_v0")
