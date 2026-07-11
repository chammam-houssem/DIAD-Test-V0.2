"""Global component graph over compiled rules.

Two graphs in one document: the nested per-statement graph (statement
container nodes with component child nodes, linked by `parent`) and the
global shared-vocabulary graph (one node per actor/object/action/condition
class, e.g. `actor_class::external_agent`, shared by every rule that binds
it). Both are built purely from the compiler's `expanded_edges` — nothing is
re-derived here, so the compiler keeps owning institutional semantics.
"""

import json
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from nabdico.compiler import SandboxCompilation


class GraphNode(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    kind: str  # rule | component | actor_class | object_class | action_class | condition_class
    label: str
    parent: str | None = None  # statement container id for component nodes
    rule_id: str | None = None
    component: str | None = None  # A | B | I | C.activation | C.execution | O.on_compliance | entity
    ref: str | None = None  # global vocabulary node a component binds to
    data: dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    model_config = ConfigDict(extra="forbid")

    edge_id: str
    type: str
    interface: str  # resource | event_condition | workflow
    source: dict[str, Any]
    target: dict[str, Any]
    label: str | None = None
    derivation: dict[str, Any]


class GraphGap(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: str
    label: str
    rule_id: str
    detail: str


class ComponentGraph(BaseModel):
    model_config = ConfigDict(extra="forbid")

    version: str = "component-graph/v0.1"
    nodes: list[GraphNode] = Field(default_factory=list)
    edges: list[GraphEdge] = Field(default_factory=list)
    gaps: list[GraphGap] = Field(default_factory=list)

    def rules_referencing(self, global_id: str) -> set[str]:
        """All rule ids with a component bound to the given global node id."""
        rules: set[str] = set()
        for node in self.nodes:
            if node.ref == global_id and node.rule_id:
                rules.add(node.rule_id)
        for edge in self.edges:
            endpoints = (edge.source, edge.target)
            if any(endpoint.get("id") == global_id for endpoint in endpoints):
                for endpoint in endpoints:
                    rule_id = endpoint.get("rule_id")
                    if rule_id:
                        rules.add(rule_id)
        return rules

    def stable_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json", exclude_none=True)

    def stable_json(self) -> str:
        return json.dumps(self.stable_dict(), indent=2, sort_keys=True) + "\n"


def _node_from_endpoint(endpoint: dict[str, Any]) -> GraphNode:
    kind = endpoint["kind"]
    if kind == "component":
        data: dict[str, Any] = {}
        if endpoint.get("properties"):
            data["properties"] = endpoint["properties"]
        return GraphNode(
            id=endpoint["id"],
            kind="component",
            label=endpoint["label"],
            parent=f"rule::{endpoint['rule_id']}",
            rule_id=endpoint["rule_id"],
            component=endpoint["component"],
            ref=endpoint.get("ref"),
            data=data,
        )
    return GraphNode(id=endpoint["id"], kind=kind, label=endpoint["label"], rule_id=endpoint.get("rule_id"))


def build_component_graph(compilation: SandboxCompilation) -> ComponentGraph:
    nodes: dict[str, GraphNode] = {}
    edges: list[GraphEdge] = []
    seen_edges: set[str] = set()

    for rule in compilation.rules:
        statement_id = f"rule::{rule.rule_id}"
        nodes[statement_id] = GraphNode(
            id=statement_id,
            kind="rule",
            label=rule.rule_id,
            rule_id=rule.rule_id,
            data={
                "statement_type": rule.statement_type,
                "institutional_level": rule.institutional_level,
                "action_situation": rule.action_situation,
                "workflow_stage": rule.workflow_stage,
                "deontic_operator": rule.norm.get("deontic_operator"),
                "nesting_type": (rule.guard.get("nesting") or {}).get("nesting_type"),
                "iad_rule_type": rule.iad_rule_type,
            },
        )
        deontic = rule.norm.get("deontic_operator")
        if deontic:
            nodes[f"rule::{rule.rule_id}::D::{deontic}"] = GraphNode(
                id=f"rule::{rule.rule_id}::D::{deontic}",
                kind="component",
                label=deontic,
                parent=statement_id,
                rule_id=rule.rule_id,
                component="D",
                data={"provenance": {"source": "compiled_ir"}},
            )
        entity = (rule.norm.get("constituted_entity") or {}).get("entity_type")
        if entity:
            entity_id = f"rule::{rule.rule_id}::entity::{entity}"
            nodes[entity_id] = GraphNode(
                id=entity_id,
                kind="component",
                label=entity,
                parent=statement_id,
                rule_id=rule.rule_id,
                component="entity",
            )

    for rule in compilation.rules:
        for edge in rule.expanded_edges:
            if edge["edge_id"] in seen_edges:
                continue
            seen_edges.add(edge["edge_id"])
            edges.append(GraphEdge(**edge))
            for endpoint in (edge["source"], edge["target"]):
                nodes.setdefault(endpoint["id"], _node_from_endpoint(endpoint))

    # Annotate condition nodes with their vocabulary kind, read from the
    # compiled rules (never re-derived from labels here).
    condition_kinds: dict[str, str] = {}
    for rule in compilation.rules:
        condition_kinds.update(rule.condition_types)
    for node in nodes.values():
        is_condition_component = node.kind == "component" and node.component in (
            "C.activation",
            "C.execution",
        )
        if (node.kind == "condition_class" or is_condition_component) and node.label in condition_kinds:
            node.data["condition_kind"] = condition_kinds[node.label]

    return ComponentGraph(
        nodes=sorted(nodes.values(), key=lambda node: node.id),
        edges=sorted(edges, key=lambda edge: edge.edge_id),
        gaps=[
            GraphGap(kind=gap.kind, label=gap.label, rule_id=gap.rule_id, detail=gap.detail)
            for gap in compilation.gaps
        ],
    )
