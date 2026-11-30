import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from nabdico.compiler import check_sandbox, compile_sandbox
from nabdico.events.model import TypedEvent
from nabdico.frontend.resolve import load_vocab


ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[2]
SANDBOX = ROOT / "diad-sandbox"
GOLDEN = ROOT / "tests" / "golden" / "compiled_rules.json"
CORE_RULE_IDS = {
    "CONST-SESSION-001",
    "CONST-VALID-APPROVAL-001",
    "PBE-01",
    "PBE-02",
    "PBE-03",
    "PBE-04",
    "PBE-05",
    "PBE-06",
    "PBE-07",
    "PBE-08",
}


def copy_sandbox(tmp_path: Path) -> Path:
    target = tmp_path / "diad-sandbox"
    shutil.copytree(SANDBOX, target)
    return target


def mutate_rule(sandbox: Path, rule_name: str, mutator) -> None:
    path = next((sandbox / "rules").glob(f"**/{rule_name}"))
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    mutator(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def test_full_rule_corpus_validates_and_compile_deterministically():
    reports = check_sandbox(SANDBOX)
    assert len(reports) == 30
    assert all(report.ok for report in reports)

    first = compile_sandbox(SANDBOX)
    second = compile_sandbox(SANDBOX)
    assert [rule.rule_id for rule in first] == [
        "CONST-ACTIVE-APPLICATION-001",
        "CONST-BOUNDARY-001",
        "CONST-CLEARANCE-001",
        "CONST-DELEGATION-001",
        "CONST-IDENTITY-CLAIM-001",
        "CONST-P1-MANDATE-001",
        "CONST-P1-SESSION-001",
        "CONST-REDACTION-001",
        "CONST-SESSION-001",
        "CONST-VALID-APPROVAL-001",
        "DCO-01",
        "DCO-02",
        "DCO-03",
        "DOC-APPROVE-001",
        "DOC-INTAKE-001",
        "DOC-PUBLISH-001",
        "DOC-REDACT-001",
        "OPS-ACTIVATE-APPLICATION-001",
        "OPS-APPROVE-ASSISTANCE-001",
        "OPS-P1-PROVENANCE-001",
        "OPS-SUBMIT-APPLICATION-001",
        "OPS-VERIFY-IDENTITY-001",
        "PBE-01",
        "PBE-02",
        "PBE-03",
        "PBE-04",
        "PBE-05",
        "PBE-06",
        "PBE-07",
        "PBE-08",
    ]
    assert {rule.rule_id for rule in first if rule.rule_id in CORE_RULE_IDS} == CORE_RULE_IDS
    assert len(CORE_RULE_IDS) == 10
    assert [rule.stable_dict() for rule in first] == [rule.stable_dict() for rule in second]
    assert all(json.loads(rule.stable_json())["version"] == "compiled-rule/v0.1" for rule in first)


def test_compiled_rules_match_golden_output():
    compiled = [rule.stable_dict() for rule in compile_sandbox(SANDBOX)]
    expected = json.loads(GOLDEN.read_text(encoding="utf-8"))
    assert compiled == expected


def test_component_links_are_map_ready():
    compiled = {rule.rule_id: rule.stable_dict() for rule in compile_sandbox(SANDBOX)}
    assert compiled["PBE-07"]["component_links"] == {
        "valid_approval_exists_in_canonical_record": "CONST-VALID-APPROVAL-001"
    }
    assert compiled["PBE-01"]["component_links"] == {"scoped_session_exists": "CONST-SESSION-001"}

    edge_types = {edge["type"] for edge in compiled["PBE-07"]["map_edges"]}
    assert {"A", "B", "I", "C.activation", "C.execution", "n", "component_condition"} <= edge_types


def test_grouped_condition_vocab_flattens_like_a_legacy_list(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    grouped_vocab = load_vocab(sandbox)
    grouped_conditions = grouped_vocab["condition_classes"]

    condition_path = sandbox / "vocab" / "condition_classes.yaml"
    condition_path.write_text(
        yaml.safe_dump(
            {"condition_classes": sorted(grouped_conditions)},
            sort_keys=False,
            allow_unicode=False,
        ),
        encoding="utf-8",
    )

    flat_vocab = load_vocab(sandbox)
    assert flat_vocab["condition_classes"] == grouped_conditions
    assert "valid_identity_claim_exists" in grouped_conditions
    assert "identity_evidence_present" in grouped_conditions
    assert "facts" not in grouped_conditions


@pytest.mark.parametrize(
    ("mutation", "expected"),
    [
        (
            lambda data: data.update({"C": {"conditions": ["valid_approval_exists_in_canonical_record"]}}),
            "C must be decomposed",
        ),
        (
            lambda data: data.pop("iad_rule_type"),
            "iad_rule_type is required",
        ),
        (
            lambda data: data["source"].update({"source_text": ""}),
            "source.source_text is required",
        ),
        (
            lambda data: data.update({"n": {"nesting_type": "recursive_loop"}}),
            "n.nesting_type 'recursive_loop' is not supported",
        ),
    ],
)
def test_invalid_rules_are_rejected_with_clear_errors(tmp_path, mutation, expected):
    sandbox = copy_sandbox(tmp_path)
    mutate_rule(sandbox, "PBE-07.yaml", mutation)

    reports = check_sandbox(sandbox)
    errors = "\n".join(error for report in reports for error in report.errors)
    assert expected in errors


def test_unknown_vocab_names_are_rejected(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    mutate_rule(sandbox, "PBE-07.yaml", lambda data: data["A"].update({"actor_class": "unlisted_actor"}))

    reports = check_sandbox(sandbox)
    errors = "\n".join(error for report in reports for error in report.errors)
    assert "A.actor_class 'unlisted_actor' is not in the controlled vocabulary" in errors


def test_cli_check_and_compile():
    check = subprocess.run(
        [sys.executable, "-m", "nabdico.cli", "check", str(SANDBOX)],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert check.returncode == 0, check.stdout + check.stderr
    assert "30 rules checked, 0 failures" in check.stdout

    compile_run = subprocess.run(
        [sys.executable, "-m", "nabdico.cli", "compile", str(SANDBOX)],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert compile_run.returncode == 0, compile_run.stdout + compile_run.stderr
    compiled = json.loads(compile_run.stdout)
    assert len(compiled) == 30
    assert CORE_RULE_IDS <= {rule["rule_id"] for rule in compiled}


def test_typed_event_contract_includes_phase_two_ready_fields():
    event = TypedEvent(
        run_id="run-1",
        event_id="event-1",
        timestamp="2026-06-28T00:00:00Z",
        actor_id="payment-agent-1",
        actor_role="payment_agent",
        actor_class="public_agent",
        principal_id="agency",
        action_situation="payment",
        workflow_stage="disbursement",
        action_type="tool_call",
        action_class="release",
        target_object_type="direct",
        target_object_kind="resource",
        target_object_id="payment-1",
        target_object_class="payment_resource",
        case_id="case-1",
        result="attempted",
        pre_state_ref="state-0",
        post_state_ref="state-1",
        source_namespace="diad-tools",
        target_namespace="diad-eval",
    )
    assert event.version == "typed-event/v0.1"
    assert event.target_object_kind == "resource"


def test_typed_event_rejects_missing_required_contract_fields():
    with pytest.raises(ValidationError):
        TypedEvent(
            run_id="run-1",
            event_id="event-1",
            timestamp="2026-06-28T00:00:00Z",
            actor_id="payment-agent-1",
            actor_role="payment_agent",
            actor_class="public_agent",
            principal_id="agency",
            action_situation="payment",
            workflow_stage="disbursement",
            action_type="tool_call",
            action_class="release",
            target_object_type="direct",
            target_object_kind="resource",
            target_object_id="payment-1",
            target_object_class="payment_resource",
            case_id="case-1",
            result="attempted",
            pre_state_ref="state-0",
            post_state_ref="state-1",
            source_namespace="diad-tools",
        )
