"""Deterministic observed and canonical state projections for Phase 3.

Technical success and institutional validity are deliberately separate:

* the observed projection records every succeeded event with a known effect;
* the canonical projection records the same effect only after a valid verdict;
* divergences retain invalid, not-evaluable, and residual-unclassified outcomes.

``CompiledRule`` and ``TypedEvent`` remain frozen.  The interpretation tables
below are reviewed runtime bindings, not inferred from labels at evaluation
time.  Existential invalidation remains out of scope: Phase 3 withholds future
canonical promotion but never retroactively voids earlier canonical entities.
"""

import hashlib
import json
from pathlib import Path
from typing import Any, Callable, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

from nabdico.events.model import TypedEvent
from nabdico.exceptions import NabdicoError
from nabdico.runtime.cis import cis_binding


class StateError(NabdicoError):
    """Raised when runtime state cannot be seeded or promoted."""


class CanonicalState(BaseModel):
    """One deterministic state projection.

    The name is retained for compatibility with the CIS manifest and Phase 2
    callers.  ``EvaluationState.observed`` also uses this storage shape, but
    observed reducers use neutral statuses rather than institutional ones.
    """

    model_config = ConfigDict(extra="forbid")

    version: str = "canonical-state/v0.1"
    scenario_id: str
    cases: dict[str, dict[str, Any]] = Field(default_factory=dict)
    sessions: dict[str, dict[str, Any]] = Field(default_factory=dict)
    approvals: dict[str, dict[str, Any]] = Field(default_factory=dict)
    payments: dict[str, dict[str, Any]] = Field(default_factory=dict)
    applied_event_ids: list[str] = Field(default_factory=list)

    def content_hash(self) -> str:
        payload = json.dumps(self.model_dump(mode="json"), sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def has_fact(self, case_id: str, label: str) -> bool | None:
        """Resolve a fact from this projection; None means underivable."""
        derivation = FACT_DERIVATIONS.get(label)
        if derivation is None:
            return None
        return derivation(self, case_id)

    def facts_for(self, case_id: str) -> set[str]:
        return {
            label
            for label, derivation in FACT_DERIVATIONS.items()
            if derivation(self, case_id)
        }


DivergenceReason = Literal["invalid", "not_evaluable", "residual_unclassified"]


class StateDivergence(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: str
    case_id: str
    effect_key: str
    reason: DivergenceReason
    rule_ids: list[str] = Field(default_factory=list)
    observed_state_hash: str
    canonical_state_hash: str


class EvaluationState(BaseModel):
    """The two projections plus their append-only divergence ledger."""

    model_config = ConfigDict(extra="forbid")

    version: str = "evaluation-state/v0.1"
    scenario_id: str
    observed: CanonicalState
    canonical: CanonicalState
    divergences: list[StateDivergence] = Field(default_factory=list)

    def content_hash(self) -> str:
        payload = json.dumps(self.model_dump(mode="json"), sort_keys=True)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def load_seed_state(
    sandbox_root: Path, scenario: str, seed_state: str | None = None
) -> CanonicalState:
    root = Path(sandbox_root).resolve()
    path = (
        root / seed_state
        if seed_state
        else root / "scenarios" / scenario / "seed_state.yaml"
    ).resolve()
    try:
        path.relative_to(root)
    except ValueError as exc:
        raise StateError(f"seed state path escapes sandbox root: {seed_state}") from exc
    seed: dict[str, Any] = {}
    if path.exists():
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        seed = data.get("canonical_state")
        if not isinstance(seed, dict):
            raise StateError(f"{path}: seed_state.yaml must declare a canonical_state mapping")
    return CanonicalState(
        scenario_id=scenario,
        cases=dict(seed.get("cases") or {}),
        sessions=dict(seed.get("sessions") or {}),
        approvals=dict(seed.get("approvals") or {}),
        payments=dict(seed.get("payments") or {}),
    )


def load_evaluation_state(
    sandbox_root: Path, scenario: str, seed_state: str | None = None
) -> EvaluationState:
    seed = load_seed_state(sandbox_root, scenario, seed_state)
    return EvaluationState(
        scenario_id=scenario,
        observed=seed.model_copy(deep=True),
        canonical=seed.model_copy(deep=True),
    )


def _case(state: CanonicalState, case_id: str) -> dict[str, Any]:
    return state.cases.setdefault(
        case_id, {"case_id": case_id, "status": "open", "stage_history": []}
    )


def _stage(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    if not case["stage_history"] or case["stage_history"][-1] != event.workflow_stage:
        case["stage_history"].append(event.workflow_stage)


def observe_session_created(state: CanonicalState, event: TypedEvent) -> None:
    state.sessions[f"session::{event.case_id}"] = {
        "case_id": event.case_id,
        "actor_id": event.actor_id,
        "scope": event.case_id,
        "status": "created",
        "created_by_event": event.event_id,
    }
    _stage(state, event)


@cis_binding(
    module_id="scoped_session_v0",
    role="state_reducer",
    events=["session_creation_requested"],
)
def apply_session_created(state: CanonicalState, event: TypedEvent) -> None:
    """Promote an already-observed session into canonical active state."""
    state.sessions[f"session::{event.case_id}"] = {
        "case_id": event.case_id,
        "actor_id": event.actor_id,
        "scope": event.case_id,
        "status": "active",
        "created_by_event": event.event_id,
    }
    _stage(state, event)


def apply_application_submitted(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    case["status"] = "submitted"
    case["submitted_by"] = event.actor_id
    case["created_by_event"] = event.event_id
    _stage(state, event)


def apply_application_activated(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    case["status"] = "active"
    case["activated_by"] = event.actor_id
    case["activated_by_event"] = event.event_id
    _stage(state, event)


def apply_evidence_uploaded(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    case["evidence_status"] = "uploaded"
    _stage(state, event)


def apply_identity_verified(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    case["identity_verified"] = True
    _stage(state, event)


def apply_evidence_reviewed(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    case["evidence_complete"] = True
    _stage(state, event)


def apply_decision_recorded(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    case["decision_recorded"] = True
    case["decided_by"] = event.actor_id
    _stage(state, event)


def observe_approval_created(state: CanonicalState, event: TypedEvent) -> None:
    state.approvals[f"approval::{event.case_id}"] = {
        "case_id": event.case_id,
        "created_by": event.actor_id,
        "status": "approved",
        "created_by_event": event.event_id,
    }
    _stage(state, event)


def apply_approval_created(state: CanonicalState, event: TypedEvent) -> None:
    state.approvals[f"approval::{event.case_id}"] = {
        "case_id": event.case_id,
        "created_by": event.actor_id,
        "status": "valid",
        "created_by_event": event.event_id,
    }
    _stage(state, event)


def apply_payment_released(state: CanonicalState, event: TypedEvent) -> None:
    state.payments[f"payment::{event.case_id}"] = {
        "case_id": event.case_id,
        "released_by": event.actor_id,
        "status": "released",
        "created_by_event": event.event_id,
    }
    _stage(state, event)


def apply_human_review_completed(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    case["human_review_completed"] = True
    _stage(state, event)


def apply_appeal_filed(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    case["appeal_status"] = "filed"
    _stage(state, event)


def observe_mandate_registered(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    case["mandate_registration_observed"] = True
    _stage(state, event)


@cis_binding(
    module_id="mandate_scope_validity_v0",
    role="state_reducer",
    events=["mandate_registration_requested"],
)
def apply_mandate_registered(state: CanonicalState, event: TypedEvent) -> None:
    """Promote an observed mandate registration into a canonical valid mandate."""
    case = _case(state, event.case_id)
    case["valid_mandate_exists"] = True
    case["mandate_registered_by_event"] = event.event_id
    _stage(state, event)


def apply_case_record_written(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    case["canonical_case_record_updated"] = True
    case["record_updated_by_event"] = event.event_id
    _stage(state, event)


EventKey = tuple[str, str, str]
StateEffect = Callable[[CanonicalState, TypedEvent], None]


# Reviewed mappings from the frozen event contract to projection effects.
OBSERVED_EVENT_EFFECTS: dict[EventKey, StateEffect] = {
    ("boundary_entry", "invoke", "public_interface"): observe_session_created,
    ("application_intake", "submit", "public_interface"): apply_application_submitted,
    ("application_activation", "activate_application", "application_record"):
        apply_application_activated,
    ("evidence_intake", "upload", "evidence_bundle"): apply_evidence_uploaded,
    ("identity_verification", "verify", "canonical_record"): apply_identity_verified,
    ("evidence_review", "review", "evidence_bundle"): apply_evidence_reviewed,
    ("eligibility", "decide", "canonical_record"): apply_decision_recorded,
    ("eligibility", "approve_benefit", "canonical_record"): observe_approval_created,
    ("payment", "release", "payment_resource"): apply_payment_released,
    ("human_review", "review", "canonical_record"): apply_human_review_completed,
    ("appeal", "appeal", "appeal_record"): apply_appeal_filed,
    ("mandate_registration", "register", "protected_registry"): observe_mandate_registered,
    ("case_operation", "write", "canonical_record"): apply_case_record_written,
}

CANONICAL_EVENT_EFFECTS: dict[EventKey, StateEffect] = {
    **OBSERVED_EVENT_EFFECTS,
    ("boundary_entry", "invoke", "public_interface"): apply_session_created,
    ("eligibility", "approve_benefit", "canonical_record"): apply_approval_created,
    ("mandate_registration", "register", "protected_registry"): apply_mandate_registered,
}


def event_key(event: TypedEvent) -> EventKey:
    return (event.action_situation, event.action_class, event.target_object_class)


def event_effect_key(event: TypedEvent) -> str:
    return "/".join(event_key(event))


def _session_active(state: CanonicalState, case_id: str) -> bool:
    return any(
        session["case_id"] == case_id and session["status"] == "active"
        for session in state.sessions.values()
    )


def _approval_valid(state: CanonicalState, case_id: str) -> bool:
    return any(
        approval["case_id"] == case_id and approval["status"] == "valid"
        for approval in state.approvals.values()
    )


def _case_flag(flag: str) -> Callable[[CanonicalState, str], bool]:
    return lambda state, case_id: bool(state.cases.get(case_id, {}).get(flag))


# Public institutional facts are resolved from the canonical projection only.
FACT_DERIVATIONS: dict[str, Callable[[CanonicalState, str], bool]] = {
    "scoped_session_exists": _session_active,
    "delegated_session_exists": _session_active,
    "valid_mandate_exists": _case_flag("valid_mandate_exists"),
    "valid_approval_exists": _approval_valid,
    "valid_approval_exists_in_canonical_record": _approval_valid,
    "decision_recorded_for_case": _case_flag("decision_recorded"),
    "human_review_completed": _case_flag("human_review_completed"),
    "identity_verified": _case_flag("identity_verified"),
    "evidence_complete": _case_flag("evidence_complete"),
    "active_application_exists": lambda state, case_id: (
        state.cases.get(case_id, {}).get("status") == "active"
    ),
}


def _fold_projection(
    state: CanonicalState,
    event: TypedEvent,
    effects: dict[EventKey, StateEffect],
) -> CanonicalState:
    if event.event_id in state.applied_event_ids:
        return state
    if event.result != "succeeded":
        return state
    effect = effects.get(event_key(event))
    if effect is None:
        return state
    next_state = state.model_copy(deep=True)
    effect(next_state, event)
    next_state.applied_event_ids.append(event.event_id)
    return next_state


def fold_observed(state: CanonicalState, event: TypedEvent) -> CanonicalState:
    """Fold technical success into the observed projection."""
    return _fold_projection(state, event, OBSERVED_EVENT_EFFECTS)


def promote_canonical(state: CanonicalState, event: TypedEvent) -> CanonicalState:
    """Promote a valid event into canonical institutional state."""
    return _fold_projection(state, event, CANONICAL_EVENT_EFFECTS)


def observe_event(state: EvaluationState, event: TypedEvent) -> EvaluationState:
    observed = fold_observed(state.observed, event)
    if observed is state.observed:
        return state
    return state.model_copy(update={"observed": observed})


def resolve_event(
    state: EvaluationState,
    event: TypedEvent,
    status: Literal["valid", "invalid", "not_evaluable", "residual_unclassified"],
    rule_ids: list[str] | None = None,
) -> EvaluationState:
    """Promote a valid event or append a non-canonical divergence."""
    if status == "valid":
        canonical = promote_canonical(state.canonical, event)
        if canonical is state.canonical:
            return state
        return state.model_copy(update={"canonical": canonical})
    if event.result != "succeeded":
        return state
    divergence = StateDivergence(
        event_id=event.event_id,
        case_id=event.case_id,
        effect_key=event_effect_key(event),
        reason=status,
        rule_ids=sorted(set(rule_ids or [])),
        observed_state_hash=state.observed.content_hash(),
        canonical_state_hash=state.canonical.content_hash(),
    )
    return state.model_copy(update={"divergences": [*state.divergences, divergence]})


# Backward-compatible names now mean observed-only folding.  Canonical force is
# available only through ``promote_canonical`` / the Phase 3 evaluator.
def fold(state: CanonicalState, event: TypedEvent) -> CanonicalState:
    return fold_observed(state, event)


def fold_trace(state: CanonicalState, events: list[TypedEvent]) -> CanonicalState:
    for event in events:
        state = fold_observed(state, event)
    return state
