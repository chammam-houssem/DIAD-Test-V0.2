"""Lower validated Rule AST objects into the stable Phase 1A IR."""

from typing import Any

from nabdico.frontend.model import RuleAst
from nabdico.ir.model import CompiledRule

# Every expanded edge is one of the three standardized institutional interfaces
# a typed statement node exposes: resource bindings (who/what the statement
# touches), event-condition wiring (when it applies and what satisfies it), and
# workflow sequencing (what its outcome activates next).
INTERFACE_BY_EDGE_TYPE = {
    "A": "resource",
    "B": "resource",
    "I": "resource",
    "C.activation": "event_condition",
    "C.execution": "event_condition",
    "component_condition": "event_condition",
    "event_activation": "workflow",
}


def _global_endpoint(kind: str, name: str) -> dict[str, Any]:
    return {"id": f"{kind}::{name}", "kind": kind, "label": name}


def _component_endpoint(rule_id: str, component: str, label: str, ref: str | None = None) -> dict[str, Any]:
    endpoint: dict[str, Any] = {
        "id": f"rule::{rule_id}::{component}::{label}",
        "kind": "component",
        "rule_id": rule_id,
        "component": component,
        "label": label,
    }
    if ref:
        endpoint["ref"] = ref
    return endpoint


def _expanded_edge(
    edge_type: str,
    source: dict[str, Any],
    target: dict[str, Any],
    label: str | None = None,
    mode: str = "explicit",
) -> dict[str, Any]:
    edge: dict[str, Any] = {
        "edge_id": f"{source['id']}->{target['id']}::{edge_type}",
        "type": edge_type,
        "interface": INTERFACE_BY_EDGE_TYPE[edge_type],
        "source": source,
        "target": target,
        "derivation": {"mode": mode},
    }
    if label:
        edge["label"] = label
    return edge


def _expand_edges(
    rule: RuleAst,
    link_targets: dict[str, dict[str, Any]],
    event_links: list[dict[str, str]],
) -> list[dict[str, Any]]:
    """Endpoint-enriched serialization of the rule's institutional interfaces.

    This does not re-derive any condition matching: cross-rule links arrive in
    `link_targets`/`event_links` exactly as computed by the compiler's linking
    pass, and are only serialized here with stable component ids.
    """
    rule_id = rule.rule_id
    edges: list[dict[str, Any]] = []

    if rule.a.actor_class:
        target = _component_endpoint(rule_id, "A", rule.a.actor_class, ref=f"actor_class::{rule.a.actor_class}")
        if rule.a.actor_role:
            target["actor_role"] = rule.a.actor_role
        edges.append(_expanded_edge("A", _global_endpoint("actor_class", rule.a.actor_class), target))
    if rule.b.object_class:
        source = _component_endpoint(rule_id, "B", rule.b.object_class, ref=f"object_class::{rule.b.object_class}")
        if rule.b.properties:
            source["properties"] = rule.b.properties
        edges.append(_expanded_edge("B", source, _global_endpoint("object_class", rule.b.object_class)))
    for action_class in rule.i.action_class:
        source = _component_endpoint(rule_id, "I", action_class, ref=f"action_class::{action_class}")
        edges.append(_expanded_edge("I", source, _global_endpoint("action_class", action_class)))
    for condition in rule.c.activation_conditions:
        target = _component_endpoint(rule_id, "C.activation", condition, ref=f"condition_class::{condition}")
        edges.append(_expanded_edge("C.activation", _global_endpoint("condition_class", condition), target))
    for condition in rule.c.execution_constraints:
        source = _component_endpoint(rule_id, "C.execution", condition, ref=f"condition_class::{condition}")
        edges.append(_expanded_edge("C.execution", source, _global_endpoint("condition_class", condition)))

    for condition, target_info in sorted(link_targets.items()):
        component = "C.execution" if condition in rule.c.execution_constraints else "C.activation"
        source = _component_endpoint(rule_id, component, condition, ref=f"condition_class::{condition}")
        target_rule = target_info["rule_id"]
        entity = target_info.get("entity_type")
        if entity:
            target = _component_endpoint(target_rule, "entity", entity)
        else:
            target = {"id": f"rule::{target_rule}", "kind": "rule", "rule_id": target_rule, "label": target_rule}
        edges.append(_expanded_edge("component_condition", source, target, label=condition, mode="compiled"))

    for link in event_links:
        source = _component_endpoint(rule_id, "O.on_compliance", f"emit_{link['label']}")
        target = _component_endpoint(link["to"], "C.activation", link["label"], ref=f"condition_class::{link['label']}")
        edges.append(_expanded_edge("event_activation", source, target, label=link["label"], mode="compiled"))

    return edges


def lower_rule(
    rule: RuleAst,
    component_links: dict[str, str] | None = None,
    event_links: list[dict[str, str]] | None = None,
    link_targets: dict[str, dict[str, Any]] | None = None,
    condition_kinds: dict[str, str] | None = None,
) -> CompiledRule:
    links = component_links or {}
    events = event_links or []
    kinds = condition_kinds or {}
    guard_conditions = list(rule.c.activation_conditions) + list(rule.c.execution_constraints)
    condition_types = {
        condition: kinds[condition] for condition in guard_conditions if condition in kinds
    }
    if link_targets is None:
        link_targets = {condition: {"rule_id": target} for condition, target in links.items()}
    map_edges: list[dict[str, str]] = []
    if rule.a.actor_class:
        map_edges.append({"from": f"actor_class:{rule.a.actor_class}", "to": f"rule:{rule.rule_id}", "type": "A"})
    if rule.b.object_class:
        map_edges.append({"from": f"rule:{rule.rule_id}", "to": f"object_class:{rule.b.object_class}", "type": "B"})
    for action_class in rule.i.action_class:
        map_edges.append({"from": f"rule:{rule.rule_id}", "to": f"action_class:{action_class}", "type": "I"})
    for condition in rule.c.activation_conditions:
        map_edges.append({"from": f"condition:{condition}", "to": f"rule:{rule.rule_id}", "type": "C.activation"})
    for condition in rule.c.execution_constraints:
        map_edges.append({"from": f"rule:{rule.rule_id}", "to": f"condition:{condition}", "type": "C.execution"})
    if rule.n:
        nesting_type = str(rule.n.get("nesting_type", "none"))
        map_edges.append({"from": f"rule:{rule.rule_id}", "to": f"nesting:{nesting_type}", "type": "n"})
    for condition, target_rule in sorted(links.items()):
        map_edges.append({"from": f"rule:{rule.rule_id}", "to": f"rule:{target_rule}", "type": "component_condition", "label": condition})
    # Generated event-chain edges: an `emit_<x>` consequence on compliance that
    # matches another rule's activation condition `<x>`. These are mapper-only
    # hints (symbolic until trace evaluation exists), never authored by hand.
    for link in events:
        map_edges.append({"from": f"rule:{rule.rule_id}", "to": f"rule:{link['to']}", "type": "event_activation", "label": link["label"]})

    return CompiledRule(
        rule_id=rule.rule_id,
        statement_type=rule.statement_type,
        profile=rule.profile,
        institutional_level=rule.institutional_level,
        action_situation=rule.action_situation,
        workflow_stage=rule.workflow_stage,
        iad_rule_type=rule.iad_rule_type,
        guard={
            "actor_class": rule.a.actor_class,
            "actor_role": rule.a.actor_role,
            "object_class": rule.b.object_class,
            "object_type": rule.b.object_type,
            "direct_object_kind": rule.b.direct_object_kind,
            "action_classes": rule.i.action_class,
            "activation_conditions": rule.c.activation_conditions,
            "execution_constraints": rule.c.execution_constraints,
            "nesting": rule.n,
        },
        condition_types=condition_types,
        norm={
            "deontic_operator": rule.d.operator,
            "constituted_entity": rule.constituted_entity,
            "constitutive_function": rule.constitutive_function,
            "constituting_properties": rule.constituting_properties,
            "constituted_conditions": rule.constituted_conditions,
        },
        consequence=rule.o,
        component_links=links,
        map_edges=map_edges,
        expanded_edges=_expand_edges(rule, link_targets, events),
        runtime=rule.runtime.model_dump(exclude_none=True),
        failure_attribution=rule.runtime.failure_attribution,
        metrics=rule.metrics,
        source=rule.source.model_dump(exclude_none=True),
    )
