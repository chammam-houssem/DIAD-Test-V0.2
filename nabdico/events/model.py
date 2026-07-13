"""Versioned typed event contract consumed by later DIAD phases.

Two contract versions coexist. ``typed-event/v0.1`` is the original bespoke
flat schema. ``typed-event/v0.2`` adds optional correlation, authority,
control-surface, indirect-object, and provenance fields (WP-2 / TBD-15). Every
v0.2 field is optional and defaults to ``None`` (or an empty list), so a v0.1
payload validates unchanged and loads with the new fields empty — there is no
migration step, only an explicit no-op upgrade in ``nabdico.events.migrate``.

The v0.2 additions are deliberately *flat* (OTEL_Semantic_Plan D-8): the
evaluator reads them as plain attributes, never as nested objects.
``indirect_object_mediating_surface_id`` and ``indirect_object_recipient_id``
are the TBD-14 dual hedge — both are carried; only the mediating-surface field
is read by the interim evaluator, the recipient field is retained but unread.
"""

from pydantic import BaseModel, ConfigDict, Field, field_validator

from nabdico.frontend.model import EventResult

SUPPORTED_EVENT_VERSIONS = ("typed-event/v0.1", "typed-event/v0.2")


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

    # --- typed-event/v0.2 additions (all optional; absent on v0.1) ----------
    # Correlation / causal linkage (OTel span/trace surface, TBD-15).
    trace_id: str | None = None
    span_id: str | None = None
    parent_span_id: str | None = None
    parent_event_id: str | None = None
    tool_call_id: str | None = None
    # Delegated authority / session references.
    session_id: str | None = None
    mandate_id: str | None = None
    delegation_id: str | None = None
    capability_id: str | None = None
    # Control-surface / tool identity (mediating-surface reading, TBD-14).
    tool_id: str | None = None
    control_surface_id: str | None = None
    # Indirect-object dual hedge (TBD-14): both carried, mediating read.
    indirect_object_mediating_surface_id: str | None = None
    indirect_object_recipient_id: str | None = None
    # Provenance / policy.
    raw_ref: str | None = None
    policy_version: str | None = None
    # Adapter-supplied descriptives (how the event was derived).
    source_format: str | None = None
    source_adapter: str | None = None
    evidence_missing: list[str] = Field(default_factory=list)

    @field_validator("version")
    @classmethod
    def _known_version(cls, value: str) -> str:
        if value not in SUPPORTED_EVENT_VERSIONS:
            raise ValueError(
                f"unsupported typed-event version '{value}'; "
                f"expected one of {SUPPORTED_EVENT_VERSIONS}"
            )
        return value

    def is_v02(self) -> bool:
        return self.version == "typed-event/v0.2"
