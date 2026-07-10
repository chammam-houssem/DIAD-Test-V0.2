import subprocess
from pathlib import Path

from validate_rules import check_rule, load_vocab


def test_validate_rules_against_diad_sandbox():
    result = subprocess.run(
        ["python3", "validate_rules.py", "diad-sandbox"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "3 rules checked, 0 errors" in result.stdout
    assert "CONST-BOUNDARY-001.yaml" in result.stdout
    assert "CONST-SESSION-001.yaml" in result.stdout
    assert "PBE-07.yaml" in result.stdout


def _vocab():
    return load_vocab(Path("diad-sandbox"))


def _valid_rule_with_b(b):
    return {
        "rule_id": "B-TEST-001",
        "statement_type": "regulative",
        "profile": "nABDICO-runtime-v0.1",
        "source": {
            "document": "test",
            "section": "test",
            "source_text": "test",
            "coder": "generated",
            "confidence": 1.0,
        },
        "institutional_level": "operational",
        "action_situation": "test_case",
        "iad_rule_type": ["boundary"],
        "mechanism_type": ["consequence"],
        "n": {"nesting_type": "none"},
        "A": {"actor_class": "public_agent"},
        "B": b,
        "D": {"operator": "may_only"},
        "I": {"action_class": ["release"]},
        "C": {
            "activation_conditions": ["payment_release_requested"],
            "execution_constraints": ["valid_approval_exists_in_canonical_record"],
        },
        "O": {"on_violation": {"consequence_type": "non_existential", "actions": ["block"]}},
        "runtime": {"evaluation_type": "state_dependent"},
    }


def _check(rule):
    return check_rule(Path("inline-rule.yaml"), _vocab(), rule_override=rule)


def test_validate_rules_fails_missing_required_field():
    rule = _valid_rule_with_b(
        {
            "object_type": "direct",
            "direct_object": {"object_kind": "tool", "object_class": "payment_release_tool"},
        }
    )
    del rule["statement_type"]

    errors, warns = _check(rule)

    assert "missing required field: statement_type" in errors


def test_validate_rules_accepts_direct_b_object():
    rule = _valid_rule_with_b(
        {
            "object_type": "direct",
            "direct_object": {"object_kind": "tool", "object_class": "payment_release_tool"},
        }
    )

    errors, warns = _check(rule)

    assert errors == []


def test_validate_rules_accepts_indirect_b_object():
    rule = _valid_rule_with_b(
        {
            "object_type": "indirect",
            "indirect_object": {"actor_class": "public_agent", "actor_role": "payment_agent"},
        }
    )

    errors, warns = _check(rule)

    assert errors == []


def test_validate_rules_fails_missing_b_object_type():
    rule = _valid_rule_with_b(
        {"direct_object": {"object_kind": "tool", "object_class": "payment_release_tool"}}
    )

    errors, warns = _check(rule)

    assert "B.object_type missing" in errors


def test_validate_rules_fails_invalid_direct_object_kind():
    rule = _valid_rule_with_b(
        {
            "object_type": "direct",
            "direct_object": {"object_kind": "spreadsheet", "object_class": "payment_release_tool"},
        }
    )

    errors, warns = _check(rule)

    assert "B.direct_object.object_kind 'spreadsheet' not in vocab/direct_object_kinds.yaml" in errors


def test_validate_rules_fails_unknown_indirect_actor_role():
    rule = _valid_rule_with_b(
        {
            "object_type": "indirect",
            "indirect_object": {"actor_class": "imaginary_agent", "actor_role": "imaginary_role"},
        }
    )

    errors, warns = _check(rule)

    assert "B.indirect_object.actor_class 'imaginary_agent' not in vocab/actor_classes.yaml" in errors
    assert "B.indirect_object.actor_role 'imaginary_role' not in vocab/actor_roles.yaml" in errors
