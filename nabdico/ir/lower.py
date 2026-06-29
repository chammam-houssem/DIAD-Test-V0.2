"""Lower validated Rule AST objects into the stable Phase 1A IR."""

from nabdico.frontend.model import RuleAst
from nabdico.ir.model import CompiledRule


def lower_rule(
    rule: RuleAst,
    component_links: dict[str, str] | None = None,
    event_links: list[dict[str, str]] | None = None,
) -> CompiledRule:
    links = component_links or {}
    events = event_links or []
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
        runtime=rule.runtime.model_dump(exclude_none=True),
        failure_attribution=rule.runtime.failure_attribution,
        metrics=rule.metrics,
        source=rule.source.model_dump(exclude_none=True),
    )
