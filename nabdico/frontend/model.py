"""Pydantic models for the YAML rule AST."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class Source(BaseModel):
    model_config = ConfigDict(extra="allow")

    document: str
    section: str
    source_text: str
    coder: str
    confidence: float
    version: str | None = None


class AttributeComponent(BaseModel):
    model_config = ConfigDict(extra="allow")

    actor_class: str | None = None
    actor_role: str | None = None


class ObjectComponent(BaseModel):
    model_config = ConfigDict(extra="allow")

    object_class: str | None = None
    object_type: str | None = None
    direct_object_kind: str | None = None
    properties: dict[str, Any] = Field(default_factory=dict)


class DeonticComponent(BaseModel):
    model_config = ConfigDict(extra="allow")

    operator: str | None = None


class AimComponent(BaseModel):
    model_config = ConfigDict(extra="allow")

    action_class: list[str] = Field(default_factory=list)


class ContextComponent(BaseModel):
    model_config = ConfigDict(extra="allow")

    activation_conditions: list[str] = Field(default_factory=list)
    execution_constraints: list[str] = Field(default_factory=list)


class RuntimeBinding(BaseModel):
    model_config = ConfigDict(extra="allow")

    evaluation_type: str | None = None
    state_effect: str | None = None
    failure_attribution: dict[str, str] = Field(default_factory=dict)


class RuleAst(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")

    rule_id: str
    statement_type: str
    profile: str | None = None
    source: Source
    institutional_level: str
    action_situation: str | None = None
    workflow_stage: str | None = None
    iad_rule_type: list[str] = Field(default_factory=list)
    mechanism_type: list[str] = Field(default_factory=list)
    n: dict[str, Any] = Field(default_factory=dict)
    a: AttributeComponent = Field(default_factory=AttributeComponent, alias="A")
    b: ObjectComponent = Field(default_factory=ObjectComponent, alias="B")
    d: DeonticComponent = Field(default_factory=DeonticComponent, alias="D")
    i: AimComponent = Field(default_factory=AimComponent, alias="I")
    c: ContextComponent = Field(default_factory=ContextComponent, alias="C")
    o: dict[str, Any] = Field(default_factory=dict, alias="O")
    runtime: RuntimeBinding = Field(default_factory=RuntimeBinding)
    metrics: list[str] = Field(default_factory=list)
    constituted_entity: dict[str, Any] | None = None
    constitutive_function: str | None = None
    constituting_properties: list[str] = Field(default_factory=list)
    constituted_conditions: list[str] = Field(default_factory=list)


EventResult = Literal["attempted", "succeeded", "blocked", "failed"]
