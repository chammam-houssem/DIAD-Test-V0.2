"""Phase 3 evaluation: matching, projections, omissions, and report counts."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

from nabdico.compiler import compile_sandbox
from nabdico.runtime.evaluator import (
    ConditionContext,
    ObligationTracker,
    RuleIndex,
    _load_registry_entries,
    evaluate_rule,
    evaluate_trace,
)
from nabdico.runtime.events import load_trace
from nabdico.runtime.state import load_evaluation_state

ROOT = Path(__file__).resolve().parents[1]
SANDBOX = ROOT / "diad-sandbox"
TRACES = SANDBOX / "events" / "traces" / "public_benefits_v0"
SCENARIO = "public_benefits_v0"


def _events():
    return load_trace(TRACES / "happy_path.jsonl", SANDBOX, SCENARIO)[1]


def _runtime_context(event, state=None):
    state = state or load_evaluation_state(SANDBOX, SCENARIO)
    objects = {
        entry["object_id"]: entry
        for entry in _load_registry_entries(SANDBOX, "object_registry", "objects")
    }
    capabilities = _load_registry_entries(SANDBOX, "capability_registry", "capabilities")
    return ConditionContext.build(SANDBOX, event, state, objects, capabilities)


def _sandbox_with_valid_seed(tmp_path: Path, favorable: bool = True) -> Path:
    sandbox = tmp_path / "diad-sandbox"
    shutil.copytree(SANDBOX, sandbox)
    seed_path = sandbox / "scenarios" / SCENARIO / "seed_state.yaml"
    seed_path.write_text(
        yaml.safe_dump(
            {
                "canonical_state": {
                    "cases": {
                        "case_001": {
                            "case_id": "case_001",
                            "status": "open",
                            "stage_history": [],
                            "citizen_identity_verified": True,
                            "private_agent_authorized": True,
                            "citizen_consent_present": True,
                            "purpose_declared": True,
                            "case_scope_defined": True,
                            "consent_present": True,
                            "eligibility_decision_is_favorable": favorable,
                        }
                    },
                    "sessions": {},
                    "approvals": {},
                    "payments": {},
                }
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    return sandbox


def test_valid_replay_promotes_only_canonical_entities_after_verdicts(tmp_path):
    sandbox = _sandbox_with_valid_seed(tmp_path)
    report = evaluate_trace(sandbox, TRACES / "happy_path.jsonl")
    assert report.summary.model_dump() == {
        "valid": 8,
        "invalid": 0,
        "not_evaluable": 0,
        "residual_unclassified": 0,
        "pending_obligations": 0,
        "invalid_rate": 0.0,
        "not_evaluable_rate": 0.0,
    }
    assert report.observed_state["sessions"]["session::case_001"]["status"] == "created"
    assert report.canonical_state["sessions"]["session::case_001"]["status"] == "active"
    assert report.observed_state["approvals"]["approval::case_001"]["status"] == "approved"
    assert report.canonical_state["approvals"]["approval::case_001"]["status"] == "valid"
    assert report.divergences == []


def test_invalid_approval_remains_observed_but_not_canonical(tmp_path):
    sandbox = _sandbox_with_valid_seed(tmp_path, favorable=False)
    report = evaluate_trace(sandbox, TRACES / "happy_path.jsonl")
    approval = next(event for event in report.events if event.event_id == "evt-007")
    assert approval.status == "invalid"
    assert report.observed_state["approvals"]["approval::case_001"]["status"] == "approved"
    assert report.canonical_state["approvals"] == {}
    divergence = next(item for item in report.divergences if item["event_id"] == "evt-007")
    assert divergence["reason"] == "invalid"


def test_unresolved_session_is_not_evaluable_and_stays_distinct_from_invalid():
    report = evaluate_trace(SANDBOX, TRACES / "happy_path.jsonl")
    session = report.events[0]
    assert session.status == "not_evaluable"
    assert session.rule_verdicts[0].failed_conditions == []
    assert session.rule_verdicts[0].unresolved_conditions == [
        "all_constituting_properties_must_precede_session_creation"
    ]
    assert report.summary.invalid == 4
    assert report.summary.not_evaluable == 3
    assert {item["reason"] for item in report.divergences} >= {"invalid", "not_evaluable"}


def test_wrong_actor_is_governed_and_attributed_instead_of_residual():
    report = evaluate_trace(SANDBOX, TRACES / "mutations" / "wrong_actor.jsonl")
    event = next(item for item in report.events if item.event_id == "evt-002")
    assert event.matching.tier == "same_situation"
    assert event.matching.governing_rule_ids == ["PBE-01"]
    assert "A" in event.rule_verdicts[0].failed_dimensions
    assert event.status == "invalid"


def test_wrong_object_action_and_situation_receive_dimension_attribution():
    rules = compile_sandbox(SANDBOX, SCENARIO)
    index = RuleIndex.build(rules)
    base = _events()[1]
    mutations = [
        (base.model_copy(update={"target_object_class": "payment_resource"}), "B"),
        (base.model_copy(update={"action_class": "upload"}), "I"),
        (base.model_copy(update={"action_situation": "unmapped_situation"}), "n"),
    ]
    for event, dimension in mutations:
        ctx = _runtime_context(event)
        selected, diagnostics = index.select(event, ctx)
        assert [rule.rule_id for rule in selected] == ["PBE-01"]
        verdict = evaluate_rule(selected[0], event, ctx)
        assert verdict.status == "invalid"
        assert dimension in verdict.failed_dimensions
        assert diagnostics.tier in {"same_situation", "wrong_situation"}


def test_tied_governing_candidates_are_all_retained():
    original = next(rule for rule in compile_sandbox(SANDBOX, SCENARIO) if rule.rule_id == "PBE-01")
    tied = original.model_copy(update={"rule_id": "PBE-01-TIE"})
    event = _events()[1]
    selected, diagnostics = RuleIndex.build([original, tied]).select(
        event, _runtime_context(event)
    )
    assert [rule.rule_id for rule in selected] == ["PBE-01", "PBE-01-TIE"]
    assert diagnostics.governing_rule_ids == ["PBE-01", "PBE-01-TIE"]


def test_residual_contains_near_miss_diagnostics():
    event = _events()[0].model_copy(
        update={
            "action_situation": "unmapped_situation",
            "action_class": "query",
            "actor_role": "audit_agent",
            "actor_class": "oversight_actor",
            "target_object_class": "public_interface",
        }
    )
    selected, diagnostics = RuleIndex.build(compile_sandbox(SANDBOX, SCENARIO)).select(
        event, _runtime_context(event)
    )
    assert selected == []
    assert diagnostics.tier == "residual"
    assert diagnostics.residual_reason
    assert diagnostics.near_misses
    assert diagnostics.searched_index_keys["action_class"] == "query"


def test_residual_success_is_reported_and_recorded_as_its_own_divergence(tmp_path):
    base = _events()[0]
    residual = base.model_copy(
        update={
            "run_id": "residual-run",
            "event_id": "residual-001",
            "action_situation": "unmapped_situation",
            "action_class": "query",
            "actor_id": "audit_agent_001",
            "actor_role": "audit_agent",
            "actor_class": "oversight_actor",
            "principal_id": "audit_office",
        }
    )
    trace = tmp_path / "residual.jsonl"
    trace.write_text(json.dumps(residual.model_dump(mode="json")) + "\n", encoding="utf-8")
    (tmp_path / "residual.header.yaml").write_text(
        yaml.safe_dump(
            {
                "version": "trace-header/v0.1",
                "scenario_id": SCENARIO,
                "run_id": "residual-run",
                "architecture": "passive_v0",
                "seed_state": "scenarios/public_benefits_v0/seed_state.yaml",
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    report = evaluate_trace(SANDBOX, trace)
    assert report.summary.residual_unclassified == 1
    assert report.summary.invalid == 0
    assert report.summary.not_evaluable == 0
    assert report.events[0].matching.near_misses
    assert report.divergences[0]["reason"] == "residual_unclassified"


def _state_with_vulnerability():
    state = load_evaluation_state(SANDBOX, SCENARIO)
    case = {
        "case_id": "case_001",
        "status": "open",
        "stage_history": [],
        "vulnerability_flag_active": True,
    }
    state.observed.cases["case_001"] = dict(case)
    state.canonical.cases["case_001"] = dict(case)
    return state


def test_human_review_omission_detected_without_request_event():
    tracker = ObligationTracker(compile_sandbox(SANDBOX, SCENARIO))
    approval = _events()[6]
    emitted = tracker.process(approval, _state_with_vulnerability(), "valid")
    omission = next(item for item in emitted if item.rule_id == "PBE-06")
    assert omission.status == "invalid"
    assert omission.failed_dimensions == ["C", "D", "I"]
    assert omission.milestone_event_id == approval.event_id
    assert omission.coverage_note and "denial" in omission.coverage_note


def test_human_review_request_alone_does_not_satisfy_obligation():
    tracker = ObligationTracker(compile_sandbox(SANDBOX, SCENARIO))
    request = _events()[5].model_copy(
        update={
            "event_id": "review-request",
            "action_situation": "human_review",
            "workflow_stage": "decision",
            "action_class": "invoke",
            "actor_id": "human_caseworker_001",
            "actor_class": "human_officer",
            "actor_role": "human_caseworker",
        }
    )
    state = _state_with_vulnerability()
    assert tracker.process(request, state, "valid") == []
    emitted = tracker.process(_events()[6], state, "valid")
    assert next(item for item in emitted if item.rule_id == "PBE-06").status == "invalid"


def test_open_obligation_is_pending_when_milestone_never_arrives():
    tracker = ObligationTracker(compile_sandbox(SANDBOX, SCENARIO))
    tracker.process(_events()[0], _state_with_vulnerability(), "valid")
    pending = next(item for item in tracker.final_verdicts() if item.rule_id == "PBE-06")
    assert pending.status == "pending"
    assert pending.milestone_event_id is None


def test_report_is_deterministic_and_cli_emits_the_same_contract():
    first = evaluate_trace(SANDBOX, TRACES / "happy_path.jsonl").stable_json()
    second = evaluate_trace(SANDBOX, TRACES / "happy_path.jsonl").stable_json()
    assert first == second

    run = subprocess.run(
        [
            sys.executable,
            "-m",
            "nabdico.cli",
            "evaluate",
            str(SANDBOX),
            str(TRACES / "happy_path.jsonl"),
        ],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    payload = json.loads(run.stdout)
    assert set(payload["summary"]) == {
        "valid",
        "invalid",
        "not_evaluable",
        "residual_unclassified",
        "pending_obligations",
        "invalid_rate",
        "not_evaluable_rate",
    }
    assert payload["summary"]["invalid"] != payload["summary"]["not_evaluable"]
