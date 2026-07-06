"""Versioned nABDICO intermediate representation."""

import json
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class CompiledRule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: str = "compiled-rule/v0.1"
    rule_id: str
    statement_type: str
    profile: str | None = None
    institutional_level: str
    action_situation: str | None = None
    workflow_stage: str | None = None
    iad_rule_type: list[str] = Field(default_factory=list)
    guard: dict[str, Any] = Field(default_factory=dict)
    # Condition label -> kind (fact | predicate | event), from the grouped
    # condition vocabulary. Additive companion to guard (like expanded_edges):
    # consumers that only know guard.activation_conditions are unaffected.
    condition_types: dict[str, str] = Field(default_factory=dict)
    norm: dict[str, Any] = Field(default_factory=dict)
    consequence: dict[str, Any] = Field(default_factory=dict)
    component_links: dict[str, str] = Field(default_factory=dict)
    map_edges: list[dict[str, str]] = Field(default_factory=list)
    # Endpoint-enriched edges with stable component ids ("rule::<id>::<component>::<label>").
    # Additive companion to map_edges; consumers that only know map_edges are unaffected.
    expanded_edges: list[dict[str, Any]] = Field(default_factory=list)
    runtime: dict[str, Any] = Field(default_factory=dict)
    failure_attribution: dict[str, str] = Field(default_factory=dict)
    metrics: list[str] = Field(default_factory=list)
    source: dict[str, Any] = Field(default_factory=dict)

    def stable_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json", exclude_none=True)

    def stable_json(self) -> str:
        return json.dumps(self.stable_dict(), indent=2, sort_keys=True) + "\n"
