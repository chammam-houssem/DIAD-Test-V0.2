"""Step 5: canonical state — deterministic, idempotent event-sourced reducers."""

import json
from pathlib import Path

from nabdico.runtime.cis import CisRegistry, registered_bindings
from nabdico.runtime.events import load_trace
from nabdico.runtime.state import CanonicalState, fold, fold_trace, load_seed_state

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


def test_seed_state_loads_the_declared_empty_entities():
    state = load_seed_state(SANDBOX, SCENARIO)
    assert state.version == "canonical-state/v0.1"
    assert state.scenario_id == SCENARIO
    assert (state.cases, state.sessions, state.approvals, state.payments) == ({}, {}, {}, {})


def test_happy_path_folds_to_the_golden_state():
    state = folded_happy_path()
    expected = json.loads(GOLDEN.read_text(encoding="utf-8"))
    assert state.model_dump(mode="json") == expected


def test_happy_path_produces_the_expected_entities_and_facts():
    state = folded_happy_path()
    assert set(state.sessions) == {"session::case_001"}
    assert state.sessions["session::case_001"]["status"] == "active"
    assert set(state.approvals) == {"approval::case_001"}
    assert set(state.payments) == {"payment::case_001"}
    assert state.facts_for("case_001") == {
        "scoped_session_exists",
        "valid_approval_exists",
        "valid_approval_exists_in_canonical_record",
        "decision_recorded_for_case",
        "identity_verified",
        "evidence_complete",
        "active_application_exists",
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
    assert state.has_fact("case_001", "scoped_session_exists") is True
    assert state.has_fact("case_999", "scoped_session_exists") is False
    assert state.has_fact("case_001", "valid_redaction_exists") is None


def test_session_reducer_is_bound_to_its_cis_module():
    import nabdico.runtime.state  # noqa: F401  (ensures decorators ran)

    bindings = registered_bindings("scoped_session_v0")
    reducer = next(binding for binding in bindings if binding.role == "state_reducer")
    assert reducer.import_path == "nabdico.runtime.state.apply_session_created"
    assert reducer.events == ["session_creation_requested"]

    registry = CisRegistry.load(SANDBOX)
    assert registry.modules_for_function("nabdico.runtime.state.apply_session_created") == [
        "scoped_session_v0"
    ]
