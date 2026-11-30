"""Step 5: canonical state — deterministic, idempotent event-sourced reducers."""

import json
from pathlib import Path

import pytest

from nabdico.runtime.cis import CisRegistry, registered_bindings
from nabdico.runtime.events import load_trace
from nabdico.runtime.state import (
    CanonicalState,
    StateError,
    fold,
    fold_trace,
    load_evaluation_state,
    load_seed_state,
    observe_event,
    resolve_event,
)

ROOT = Path(__file__).resolve().parents[1]
SANDBOX = ROOT / "diad-sandbox"
TRACES = SANDBOX / "events" / "traces" / "public_benefits_v0"
GOLDEN = ROOT / "tests" / "golden" / "state" / "happy_path.json"
SCENARIO = "public_benefits_v0"


def happy_path_events():
    _, events = load_trace(TRACES / "happy_path.jsonl", SANDBOX, SCENARIO)
    return events


def folded_happy_path() -> CanonicalState:
    return fold_trace(load_seed_state(SANDBOX, SCENARIO), happy_path_events())


def test_seed_state_loads_the_declared_valid_initial_case():
    state = load_seed_state(SANDBOX, SCENARIO)
    assert state.version == "canonical-state/v0.1"
    assert state.scenario_id == SCENARIO
    assert state.cases["case_001"]["status"] == "open"
    assert state.cases["case_001"]["eligibility_decision_is_favorable"] is True
    assert all(
        state.cases["case_001"][fact] is True
        for fact in (
            "citizen_identity_verified",
            "private_agent_authorized",
            "citizen_consent_present",
            "purpose_declared",
            "case_scope_defined",
            "consent_present",
        )
    )
    assert (state.sessions, state.approvals, state.payments) == ({}, {}, {})


def test_declared_seed_state_cannot_escape_the_sandbox_root():
    with pytest.raises(StateError, match="escapes sandbox root"):
        load_seed_state(SANDBOX, SCENARIO, "../../outside.yaml")


def test_happy_path_folds_to_the_observed_golden_state():
    state = folded_happy_path()
    expected = json.loads(GOLDEN.read_text(encoding="utf-8"))
    assert state.model_dump(mode="json") == expected


def test_happy_path_produces_the_expected_entities_and_facts():
    state = folded_happy_path()
    assert set(state.sessions) == {"session::case_001"}
    assert state.sessions["session::case_001"]["status"] == "created"
    assert set(state.approvals) == {"approval::case_001"}
    assert state.approvals["approval::case_001"]["status"] == "approved"
    assert set(state.payments) == {"payment::case_001"}
    assert state.facts_for("case_001") == {
        "decision_recorded_for_case",
        "identity_verified",
        "evidence_complete",
    }
    assert state.facts_for("case_999") == set()


def test_fold_is_idempotent_and_pure():
    seed = load_seed_state(SANDBOX, SCENARIO)
    events = happy_path_events()
    once = fold(seed, events[0])
    twice = fold(once, events[0])
    assert twice is once  # already-applied event is a structural no-op
    assert seed.sessions == {}  # the input state was never mutated


def test_fold_ignores_non_succeeded_events():
    seed = load_seed_state(SANDBOX, SCENARIO)
    blocked = happy_path_events()[0].model_copy(update={"result": "blocked"})
    assert fold(seed, blocked) is seed


def test_folding_is_deterministic_and_hash_stable():
    first = folded_happy_path()
    second = folded_happy_path()
    assert first.model_dump() == second.model_dump()
    assert first.content_hash() == second.content_hash()
    assert first.content_hash() != load_seed_state(SANDBOX, SCENARIO).content_hash()


def test_underivable_fact_is_none_not_false():
    state = folded_happy_path()
    assert state.has_fact("case_001", "scoped_session_exists") is False
    assert state.has_fact("case_999", "scoped_session_exists") is False
    assert state.has_fact("case_001", "valid_redaction_exists") is None


def test_observed_success_does_not_gain_canonical_force_without_valid_verdict():
    runtime = load_evaluation_state(SANDBOX, SCENARIO)
    event = happy_path_events()[0]
    observed = observe_event(runtime, event)
    assert observed.observed.sessions["session::case_001"]["status"] == "created"
    assert observed.canonical.sessions == {}

    unresolved = resolve_event(
        observed, event, "not_evaluable", ["CONST-SESSION-001"]
    )
    assert unresolved.canonical.sessions == {}
    assert unresolved.divergences[0].reason == "not_evaluable"


def test_valid_verdict_promotes_neutral_observation_to_canonical_status():
    runtime = load_evaluation_state(SANDBOX, SCENARIO)
    event = happy_path_events()[0]
    runtime = observe_event(runtime, event)
    runtime = resolve_event(runtime, event, "valid", ["CONST-SESSION-001"])
    assert runtime.observed.sessions["session::case_001"]["status"] == "created"
    assert runtime.canonical.sessions["session::case_001"]["status"] == "active"
    assert runtime.canonical.has_fact("case_001", "scoped_session_exists") is True


def test_submitted_application_is_not_a_canonical_active_application():
    state = fold(load_seed_state(SANDBOX, SCENARIO), happy_path_events()[1])
    assert state.cases["case_001"]["status"] == "submitted"
    assert state.has_fact("case_001", "active_application_exists") is False


def test_session_reducer_is_bound_to_its_cis_module():
    import nabdico.runtime.state  # noqa: F401  (ensures decorators ran)

    bindings = registered_bindings("scoped_session_v0")
    reducer = next(binding for binding in bindings if binding.role == "state_reducer")
    assert reducer.import_path == "nabdico.runtime.state.apply_session_created"
    assert reducer.events == ["session_creation_requested"]

    registry = CisRegistry.load(SANDBOX)
    # session_scope_validity_v0 (P1) reuses the same reducer for the
    # mandate-constituted session in delegated_case_operation_v0.
    assert registry.modules_for_function("nabdico.runtime.state.apply_session_created") == [
        "scoped_session_v0",
        "session_scope_validity_v0",
    ]
