"""Tests for scenario-scoped rule sets and compiler scoping."""

from pathlib import Path

import pytest

from nabdico.compiler import compile_sandbox, compile_sandbox_detailed, check_sandbox
from nabdico.exceptions import RuleLoadError

ROOT = Path(__file__).resolve().parents[1]
SANDBOX = ROOT / "diad-sandbox"


def test_document_disclosure_scenario_compiles_exactly_its_six_rules():
    rules = compile_sandbox(SANDBOX, scenario="document_disclosure_v0")
    assert {rule.rule_id for rule in rules} == {
        "CONST-CLEARANCE-001",
        "CONST-REDACTION-001",
        "DOC-APPROVE-001",
        "DOC-INTAKE-001",
        "DOC-PUBLISH-001",
        "DOC-REDACT-001",
    }


def test_simple_identity_activation_scenario_compiles_exactly_its_cis_foundation_rules():
    rules = compile_sandbox(SANDBOX, scenario="simple_identity_activation_v0")
    assert {rule.rule_id for rule in rules} == {
        "CONST-ACTIVE-APPLICATION-001",
        "CONST-DELEGATION-001",
        "CONST-IDENTITY-CLAIM-001",
        "OPS-ACTIVATE-APPLICATION-001",
        "OPS-APPROVE-ASSISTANCE-001",
        "OPS-SUBMIT-APPLICATION-001",
        "OPS-VERIFY-IDENTITY-001",
    }


def test_public_benefits_scenario_compiles_exactly_its_eleven_rules():
    rules = compile_sandbox(SANDBOX, scenario="public_benefits_v0")
    rule_ids = {rule.rule_id for rule in rules}
    assert len(rule_ids) == 11
    assert rule_ids == {
        "CONST-BOUNDARY-001",
        "CONST-SESSION-001",
        "CONST-VALID-APPROVAL-001",
        "PBE-01",
        "PBE-02",
        "PBE-03",
        "PBE-04",
        "PBE-05",
        "PBE-06",
        "PBE-07",
        "PBE-08",
    }


def test_unknown_scenario_raises_clear_error():
    with pytest.raises(RuleLoadError, match="unknown scenario 'nonexistent_scenario'"):
        compile_sandbox(SANDBOX, scenario="nonexistent_scenario")

    with pytest.raises(RuleLoadError, match="unknown scenario 'nonexistent_scenario'"):
        check_sandbox(SANDBOX, scenario="nonexistent_scenario")


def test_scoped_compile_produces_no_cross_scenario_edges():
    compilation = compile_sandbox_detailed(SANDBOX, scenario="document_disclosure_v0")
    scenario_rule_ids = {rule.rule_id for rule in compilation.rules}
    for rule in compilation.rules:
        for edge in rule.expanded_edges:
            for endpoint in (edge["source"], edge["target"]):
                rule_id = endpoint.get("rule_id")
                if rule_id:
                    assert rule_id in scenario_rule_ids, (
                        f"{rule.rule_id} has an edge referencing {rule_id}, "
                        "which is outside the scoped scenario"
                    )


def test_whole_sandbox_compile_default_behavior_is_unchanged():
    rules = compile_sandbox(SANDBOX)
    assert len(rules) == 24
