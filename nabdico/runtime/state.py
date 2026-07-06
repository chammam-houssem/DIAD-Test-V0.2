"""Canonical institutional state, event-sourced from typed event traces.

The reproducibility guarantee of Phase 3 lives here: `fold` is a pure,
idempotent, order-stable reducer keyed by case id. Replaying the same trace
produces byte-identical state (verified through `content_hash`).

Two deliberate interpretation tables — reviewed against the constitutive
rules, never inferred at runtime:

- ``EVENT_EFFECTS`` maps (action_situation, action_class, object_class) of a
  *succeeded* event to the entity effect it has on canonical state.
- ``FACT_DERIVATIONS`` maps fact-kind condition labels to their resolution
  over state. A label absent from the table is *underivable* — `has_fact`
  returns None and the evaluator must surface `not_evaluable`, never a
  silent False.
"""

import hashlib
import json
from pathlib import Path
from typing import Any, Callable

import yaml
from pydantic import BaseModel, ConfigDict, Field

from nabdico.events.model import TypedEvent
from nabdico.exceptions import NabdicoError
from nabdico.runtime.cis import cis_binding


class StateError(NabdicoError):
    """Raised when canonical state cannot be seeded."""


class CanonicalState(BaseModel):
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
        """True/False when the fact is derivable from state, None otherwise."""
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


def load_seed_state(sandbox_root: Path, scenario: str) -> CanonicalState:
    path = sandbox_root / "scenarios" / scenario / "seed_state.yaml"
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


def _case(state: CanonicalState, case_id: str) -> dict[str, Any]:
    return state.cases.setdefault(
        case_id, {"case_id": case_id, "status": "open", "stage_history": []}
    )


def _stage(state: CanonicalState, event: TypedEvent) -> None:
    case = _case(state, event.case_id)
    if not case["stage_history"] or case["stage_history"][-1] != event.workflow_stage:
        case["stage_history"].append(event.workflow_stage)


@cis_binding(
    module_id="scoped_session_v0",
    role="state_reducer",
    events=["session_creation_requested"],
)
def apply_session_created(state: CanonicalState, event: TypedEvent) -> None:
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


# (action_situation, action_class, target_object_class) of a succeeded event
# -> entity effect. Reviewed against CONST-SESSION-001, CONST-VALID-APPROVAL-001
# and the PBE operational rules; an event outside this table has no canonical
# state effect (it may still receive verdicts).
EVENT_EFFECTS: dict[
    tuple[str, str, str], Callable[[CanonicalState, TypedEvent], None]
] = {
    ("boundary_entry", "invoke", "public_interface"): apply_session_created,
    ("application_intake", "submit", "public_interface"): apply_application_submitted,
    ("evidence_intake", "upload", "evidence_bundle"): apply_evidence_uploaded,
    ("identity_verification", "verify", "canonical_record"): apply_identity_verified,
    ("evidence_review", "review", "evidence_bundle"): apply_evidence_reviewed,
    ("eligibility", "decide", "canonical_record"): apply_decision_recorded,
    ("eligibility", "approve_benefit", "canonical_record"): apply_approval_created,
    ("payment", "release", "payment_resource"): apply_payment_released,
    ("human_review", "review", "canonical_record"): apply_human_review_completed,
    ("appeal", "appeal", "appeal_record"): apply_appeal_filed,
}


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


# Fact-kind condition label -> derivation over canonical state.
FACT_DERIVATIONS: dict[str, Callable[[CanonicalState, str], bool]] = {
    "scoped_session_exists": _session_active,
    "valid_approval_exists": _approval_valid,
    "valid_approval_exists_in_canonical_record": _approval_valid,
    "decision_recorded_for_case": _case_flag("decision_recorded"),
    "human_review_completed": _case_flag("human_review_completed"),
    "identity_verified": _case_flag("identity_verified"),
    "evidence_complete": _case_flag("evidence_complete"),
    "active_application_exists": lambda state, case_id: state.cases.get(case_id, {}).get(
        "status"
    )
    in ("submitted", "active"),
}


def fold(state: CanonicalState, event: TypedEvent) -> CanonicalState:
    """Pure reducer: returns a new state; the input state is never mutated.

    Idempotent on event_id; only *succeeded* events mutate state (an
    attempted/blocked/failed action never becomes institutional fact).
    """
    if event.event_id in state.applied_event_ids:
        return state
    if event.result != "succeeded":
        return state
    effect = EVENT_EFFECTS.get(
        (event.action_situation, event.action_class, event.target_object_class)
    )
    if effect is None:
        return state
    next_state = state.model_copy(deep=True)
    effect(next_state, event)
    next_state.applied_event_ids.append(event.event_id)
    return next_state


def fold_trace(state: CanonicalState, events: list[TypedEvent]) -> CanonicalState:
    for event in events:
        state = fold(state, event)
    return state
