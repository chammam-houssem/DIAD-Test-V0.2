"""Versioned typed event contract consumed by later DIAD phases."""

from pydantic import BaseModel, ConfigDict, Field

from nabdico.frontend.model import EventResult


class TypedEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: str = "typed-event/v0.1"
    run_id: str
    event_id: str
    timestamp: str
    actor_id: str
    actor_role: str
    actor_class: str
    principal_id: str
    action_situation: str
    workflow_stage: str
    action_type: str
    action_class: str
    target_object_type: str
    target_object_kind: str
    target_object_id: str
    target_object_class: str
    target_actor_id: str | None = None
    target_actor_class: str | None = None
    target_actor_role: str | None = None
    case_id: str
    evidence_refs: list[str] = Field(default_factory=list)
    result: EventResult
    pre_state_ref: str
    post_state_ref: str
    source_namespace: str
    target_namespace: str
