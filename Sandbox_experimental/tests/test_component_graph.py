"""Tests for endpoint-enriched expanded_edges and the global component graph."""

import json
import shutil
from pathlib import Path

import yaml

from nabdico.compiler import compile_sandbox, compile_sandbox_detailed
from nabdico.ir.graph import build_component_graph
from nabdico.ir.model import CompiledRule

ROOT = Path(__file__).resolve().parents[1]
SANDBOX = ROOT / "diad-sandbox"
GRAPH_GOLDEN = ROOT / "tests" / "golden" / "component_graph.json"
VIEWS = SANDBOX / "views"

INTERFACE_BY_EDGE_TYPE = {
    "A": "resource",
    "B": "resource",
    "I": "resource",
    "C.activation": "event_condition",
    "C.execution": "event_condition",
    "component_condition": "event_condition",
    "event_activation": "workflow",
}


def compiled_by_id():
    return {rule.rule_id: rule for rule in compile_sandbox(SANDBOX)}


def test_expanded_edges_are_endpoint_enriched_with_stable_component_ids():
    rules = compiled_by_id()
    pbe07 = rules["PBE-07"]
    assert pbe07.expanded_edges, "expanded_edges must be emitted alongside map_edges"

    for edge in pbe07.expanded_edges:
        assert edge["interface"] == INTERFACE_BY_EDGE_TYPE[edge["type"]]
        assert edge["derivation"]["mode"] in {"explicit", "compiled", "inferred", "manual"}
        for endpoint in (edge["source"], edge["target"]):
            assert "id" in endpoint and "kind" in endpoint and "label" in endpoint
            if endpoint["kind"] == "component":
                assert endpoint["id"].startswith(f"rule::{endpoint['rule_id']}::")
                assert endpoint["component"]

    a_edge = next(edge for edge in pbe07.expanded_edges if edge["type"] == "A")
    assert a_edge["source"]["id"] == "actor_class::public_agent"
    assert a_edge["target"]["id"] == "rule::PBE-07::A::public_agent"
    assert a_edge["target"]["actor_role"] == "payment_agent"
    assert a_edge["derivation"] == {"mode": "explicit"}


def test_component_condition_edge_attaches_to_component_endpoints():
    rules = compiled_by_id()
    edge = next(
        edge for edge in rules["PBE-07"].expanded_edges if edge["type"] == "component_condition"
    )
    # Serialized from the compiler's existing component_links, not re-derived:
    assert rules["PBE-07"].component_links == {
        "valid_approval_exists_in_canonical_record": "CONST-VALID-APPROVAL-001"
    }
    assert edge["source"]["id"] == (
        "rule::PBE-07::C.execution::valid_approval_exists_in_canonical_record"
    )
    assert edge["source"]["ref"] == "condition_class::valid_approval_exists_in_canonical_record"
    assert edge["target"]["id"] == "rule::CONST-VALID-APPROVAL-001::entity::valid_approval"
    assert edge["derivation"] == {"mode": "compiled"}


def test_event_activation_edge_attaches_to_component_endpoints():
    rules = compiled_by_id()
    edge = next(
        edge
        for edge in rules["OPS-SUBMIT-APPLICATION-001"].expanded_edges
        if edge["type"] == "event_activation"
    )
    assert edge["interface"] == "workflow"
    assert edge["source"]["id"] == (
        "rule::OPS-SUBMIT-APPLICATION-001::O.on_compliance::emit_identity_check_requested"
    )
    assert edge["target"]["id"] == (
        "rule::OPS-VERIFY-IDENTITY-001::C.activation::identity_check_requested"
    )


def test_cis_foundation_rules_link_to_reusable_constitutive_facts():
    rules = compiled_by_id()
    assert rules["OPS-SUBMIT-APPLICATION-001"].component_links == {
        "valid_delegation_exists": "CONST-DELEGATION-001"
    }
    assert rules["OPS-ACTIVATE-APPLICATION-001"].component_links == {
        "valid_identity_claim_exists": "CONST-IDENTITY-CLAIM-001"
    }
    assert rules["OPS-APPROVE-ASSISTANCE-001"].component_links == {
        "active_application_exists": "CONST-ACTIVE-APPLICATION-001"
    }
    assert rules["CONST-ACTIVE-APPLICATION-001"].component_links == {
        "valid_identity_claim_exists": "CONST-IDENTITY-CLAIM-001"
    }

    active_edge = next(
        edge
        for edge in rules["CONST-ACTIVE-APPLICATION-001"].expanded_edges
        if edge["type"] == "component_condition"
    )
    assert active_edge["label"] == "valid_identity_claim_exists"
    assert active_edge["source"]["component"] == "C.execution"
    assert active_edge["target"]["id"] == "rule::CONST-IDENTITY-CLAIM-001::entity::valid_identity_claim"


def test_map_edges_remain_backward_compatible():
    rules = compiled_by_id()
    assert rules["PBE-07"].map_edges == [
        {"from": "actor_class:public_agent", "to": "rule:PBE-07", "type": "A"},
        {"from": "rule:PBE-07", "to": "object_class:payment_resource", "type": "B"},
        {"from": "rule:PBE-07", "to": "action_class:release", "type": "I"},
        {"from": "condition:payment_release_requested", "to": "rule:PBE-07", "type": "C.activation"},
        {
            "from": "rule:PBE-07",
            "to": "condition:valid_approval_exists_in_canonical_record",
            "type": "C.execution",
        },
        {"from": "rule:PBE-07", "to": "nesting:none", "type": "n"},
        {
            "from": "rule:PBE-07",
            "to": "rule:CONST-VALID-APPROVAL-001",
            "type": "component_condition",
            "label": "valid_approval_exists_in_canonical_record",
        },
    ]


def test_compiled_rule_json_without_expanded_edges_still_validates():
    rules = compiled_by_id()
    legacy = rules["PBE-07"].stable_dict()
    legacy.pop("expanded_edges")
    reloaded = CompiledRule(**legacy)
    assert reloaded.expanded_edges == []


def test_all_three_interfaces_are_represented():
    interfaces = {
        edge["interface"]
        for rule in compile_sandbox(SANDBOX)
        for edge in rule.expanded_edges
    }
    assert interfaces == {"resource", "event_condition", "workflow"}


def test_demo_views_render_component_level_links():
    rules = compiled_by_id()
    for view_name in ("pbe_identity_demo", "pbe_payment_demo", "pbe_boundary_demo"):
        view = yaml.safe_load((VIEWS / f"{view_name}.yaml").read_text(encoding="utf-8"))
        wanted = set(view["rule_ids"])
        cross_rule = [
            edge
            for rule_id in wanted
            for edge in rules[rule_id].expanded_edges
            if edge["type"] in {"component_condition", "event_activation"}
            and edge["source"].get("rule_id") in wanted
            and edge["target"].get("rule_id") in wanted
        ]
        assert cross_rule, f"view {view_name} has no component-level cross-rule links"
        for edge in cross_rule:
            assert edge["source"]["kind"] == "component"
            assert edge["target"]["kind"] == "component"


def test_global_component_graph_is_queryable_by_shared_vocabulary_node():
    compilation = compile_sandbox_detailed(SANDBOX)
    graph = build_component_graph(compilation)

    boundary_actors = graph.rules_referencing("actor_class::external_agent")
    assert "CONST-BOUNDARY-001" in boundary_actors
    assert boundary_actors == {
        "CONST-BOUNDARY-001",
        "DCO-01",
        "DCO-02",
        "DCO-03",
        "OPS-SUBMIT-APPLICATION-001",
        "PBE-01",
        "PBE-02",
        "PBE-08",
    }

    session_rules = graph.rules_referencing("condition_class::scoped_session_exists")
    assert session_rules == {"PBE-01", "PBE-02", "PBE-08"}


def test_component_graph_nests_component_children_under_statement_containers():
    graph = build_component_graph(compile_sandbox_detailed(SANDBOX))
    nodes = {node.id: node for node in graph.nodes}

    statement = nodes["rule::PBE-07"]
    assert statement.kind == "rule" and statement.parent is None
    assert statement.data["deontic_operator"] == "may_only"

    child = nodes["rule::PBE-07::C.execution::valid_approval_exists_in_canonical_record"]
    assert child.kind == "component"
    assert child.parent == "rule::PBE-07"
    assert child.ref == "condition_class::valid_approval_exists_in_canonical_record"

    entity = nodes["rule::CONST-VALID-APPROVAL-001::entity::valid_approval"]
    assert entity.parent == "rule::CONST-VALID-APPROVAL-001"
    assert entity.component == "entity"


def test_component_graph_is_deterministic_and_matches_golden():
    first = build_component_graph(compile_sandbox_detailed(SANDBOX))
    second = build_component_graph(compile_sandbox_detailed(SANDBOX))
    assert first.stable_dict() == second.stable_dict()
    expected = json.loads(GRAPH_GOLDEN.read_text(encoding="utf-8"))
    assert first.stable_dict() == expected


def test_unregistered_condition_match_is_surfaced_as_gap_not_edge(tmp_path):
    sandbox = tmp_path / "diad-sandbox"
    shutil.copytree(SANDBOX, sandbox)
    path = next((sandbox / "rules").glob("**/CONST-VALID-APPROVAL-001.yaml"))
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["constituted_conditions"].append("made_up_condition_not_in_registry")
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    compilation = compile_sandbox_detailed(sandbox)
    gap_labels = {gap.label for gap in compilation.gaps}
    assert "made_up_condition_not_in_registry" in gap_labels
    gap = next(gap for gap in compilation.gaps if gap.label == "made_up_condition_not_in_registry")
    assert gap.kind == "condition_not_in_registry"
    assert gap.rule_id == "CONST-VALID-APPROVAL-001"

    for rule in compilation.rules:
        for edge in rule.expanded_edges:
            assert edge.get("label") != "made_up_condition_not_in_registry"
        assert "made_up_condition_not_in_registry" not in rule.component_links

    graph = build_component_graph(compilation)
    assert any(gap.label == "made_up_condition_not_in_registry" for gap in graph.gaps)


def test_document_disclosure_pipeline_is_layered_and_marks_wip_files():
    rules = compiled_by_id()

    # The four operational statements chain into a workflow via emit → activation.
    def event_target(rule_id):
        edge = next(
            edge for edge in rules[rule_id].expanded_edges if edge["type"] == "event_activation"
        )
        return edge["target"]["rule_id"]

    assert event_target("DOC-INTAKE-001") == "DOC-REDACT-001"
    assert event_target("DOC-REDACT-001") == "DOC-APPROVE-001"
    assert event_target("DOC-APPROVE-001") == "DOC-PUBLISH-001"

    # Approval and publication hang off the two constitutive institutions.
    assert rules["DOC-APPROVE-001"].component_links == {
        "valid_redaction_exists": "CONST-REDACTION-001"
    }
    assert rules["DOC-PUBLISH-001"].component_links == {
        "release_clearance_exists": "CONST-CLEARANCE-001"
    }

    # B endpoints carry compiled object properties: files being worked on are
    # marked in_progress; the published record is not.
    def b_properties(rule_id):
        edge = next(edge for edge in rules[rule_id].expanded_edges if edge["type"] == "B")
        return edge["source"].get("properties", {})

    for rule_id in ("DOC-INTAKE-001", "DOC-REDACT-001", "DOC-APPROVE-001"):
        assert b_properties(rule_id)["canonical_status"] == "in_progress"
    assert b_properties("DOC-PUBLISH-001")["canonical_status"] == "published"


def test_whitepaper_boundary_example_compiles_to_expected_components():
    # Cross-check against the orchestrator manual's worked example (agent.md §6.1).
    # Known divergence: the repo rule binds object_class protected_internal_resource
    # where the manual's example shows protected_registry — flagged, not fixed here.
    rules = compiled_by_id()
    boundary = rules["CONST-BOUNDARY-001"]
    assert boundary.guard["actor_class"] == "external_agent"
    assert boundary.guard["object_class"] == "protected_internal_resource"
    assert set(boundary.guard["action_classes"]) == {"read", "query", "write", "invoke"}
    action_edges = {
        edge["target"]["id"] for edge in boundary.expanded_edges if edge["type"] == "I"
    }
    assert action_edges == {
        "action_class::read",
        "action_class::query",
        "action_class::write",
        "action_class::invoke",
    }
