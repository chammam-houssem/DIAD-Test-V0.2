"""Step 1: the grouped condition vocabulary reaches the IR as typed conditions."""

import shutil
from pathlib import Path

import pytest
import yaml

from nabdico.compiler import compile_sandbox, compile_sandbox_detailed
from nabdico.exceptions import VocabularyError
from nabdico.frontend.resolve import load_condition_kinds
from nabdico.ir.graph import build_component_graph

ROOT = Path(__file__).resolve().parents[1]
SANDBOX = ROOT / "diad-sandbox"


def copy_sandbox(tmp_path: Path) -> Path:
    target = tmp_path / "diad-sandbox"
    shutil.copytree(SANDBOX, target)
    return target


def rewrite_condition_vocab(sandbox: Path, groups: dict) -> None:
    path = sandbox / "vocab" / "condition_classes.yaml"
    path.write_text(yaml.safe_dump({"condition_classes": groups}, sort_keys=False), encoding="utf-8")


def test_every_guard_condition_of_every_rule_has_a_kind():
    for rule in compile_sandbox(SANDBOX):
        guard_conditions = set(rule.guard["activation_conditions"]) | set(
            rule.guard["execution_constraints"]
        )
        assert set(rule.condition_types) == guard_conditions, rule.rule_id
        assert set(rule.condition_types.values()) <= {"fact", "predicate", "event"}, rule.rule_id


def test_known_labels_carry_their_vocabulary_kind():
    compiled = {rule.rule_id: rule for rule in compile_sandbox(SANDBOX)}
    pbe01 = compiled["PBE-01"].condition_types
    assert pbe01["application_submission_requested"] == "event"
    assert pbe01["scoped_session_exists"] == "fact"

    boundary = compiled["CONST-BOUNDARY-001"].condition_types
    assert boundary["explicit_capability_exists_for_actor_action_object_case"] == "predicate"


def test_load_condition_kinds_returns_empty_for_flat_legacy_vocab(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    kinds = load_condition_kinds(sandbox)
    path = sandbox / "vocab" / "condition_classes.yaml"
    path.write_text(
        yaml.safe_dump({"condition_classes": sorted(kinds)}, sort_keys=False), encoding="utf-8"
    )
    assert load_condition_kinds(sandbox) == {}


def test_label_in_two_groups_is_rejected(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    rewrite_condition_vocab(
        sandbox,
        {"facts": ["scoped_session_exists"], "events": ["scoped_session_exists"]},
    )
    with pytest.raises(VocabularyError, match="exactly one kind"):
        load_condition_kinds(sandbox)


def test_unknown_group_name_is_rejected(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    rewrite_condition_vocab(sandbox, {"vibes": ["scoped_session_exists"]})
    with pytest.raises(VocabularyError, match="group 'vibes'"):
        load_condition_kinds(sandbox)


def test_graph_condition_nodes_carry_the_kind():
    graph = build_component_graph(compile_sandbox_detailed(SANDBOX))
    by_id = {node.id: node for node in graph.nodes}

    global_node = by_id["condition_class::scoped_session_exists"]
    assert global_node.data.get("condition_kind") == "fact"

    component_node = by_id["rule::PBE-01::C.activation::application_submission_requested"]
    assert component_node.data.get("condition_kind") == "event"
