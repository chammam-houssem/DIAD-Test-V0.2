"""Step 3: CIS registry — manifests load, validate, and answer lookups."""

import shutil
from pathlib import Path

import pytest
import yaml

from nabdico.compiler import compile_sandbox
from nabdico.runtime.cis import (
    CisError,
    CisRegistry,
    cis_binding,
    registered_bindings,
    validate_cis,
)

ROOT = Path(__file__).resolve().parents[1]
SANDBOX = ROOT / "diad-sandbox"

EXPECTED_MODULES = {
    "action_provenance_v0",
    "authorized_tool_access_v0",
    "mandate_scope_validity_v0",
    "session_scope_validity_v0",
    "human_review_required_v0",
    "scoped_session_v0",
    "valid_delegation_v0",
    "valid_identity_v0",
}


def copy_sandbox(tmp_path: Path) -> Path:
    target = tmp_path / "diad-sandbox"
    shutil.copytree(SANDBOX, target)
    return target


def mutate_module(sandbox: Path, name: str, mutator) -> None:
    path = sandbox / "cis" / "modules" / name
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    mutator(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


@pytest.fixture(scope="module")
def compiled_rules():
    return compile_sandbox(SANDBOX)


def test_shipped_manifests_load_and_validate(compiled_rules):
    registry = CisRegistry.load(SANDBOX)
    assert set(registry.modules) == EXPECTED_MODULES
    assert set(registry.workflows) == {
        "session_denial_response_v0",
        "unauthorized_access_response_v0",
    }
    assert validate_cis(SANDBOX, compiled_rules) == []


def test_registry_lookups_answer_the_orchestrator_question():
    registry = CisRegistry.load(SANDBOX)
    assert registry.modules_for_fact("scoped_session_exists") == ["scoped_session_v0"]
    assert registry.modules_for_rule("CONST-SESSION-001") == ["scoped_session_v0"]
    assert registry.modules_for_rule("PBE-01") == ["scoped_session_v0"]
    assert registry.modules_for_event_type("identity_review_completed") == ["valid_identity_v0"]
    assert registry.modules_for_metric("scoped_session_failure_rate") == ["scoped_session_v0"]

    module = registry.get_module("scoped_session_v0")
    assert module.internal_rules == ["CONST-SESSION-001"]
    assert module.used_by.rules == ["PBE-01", "PBE-02", "PBE-08"]

    with pytest.raises(CisError, match="unknown cis module"):
        registry.get_module("nonexistent_v0")


@pytest.mark.parametrize(
    ("target", "mutation", "expected"),
    [
        (
            "scoped_session_v0.yaml",
            lambda data: data["public_interface"].update({"facts": ["totally_unknown_fact"]}),
            "public fact: 'totally_unknown_fact' is not a registered condition label",
        ),
        (
            "scoped_session_v0.yaml",
            lambda data: data["public_interface"].update(
                {"facts": ["session_creation_requested"]}
            ),
            "has kind 'event', expected 'fact'",
        ),
        (
            "scoped_session_v0.yaml",
            lambda data: data.update({"internal_rules": ["CONST-GHOST-001"]}),
            "internal rule 'CONST-GHOST-001' is not in the compiled corpus",
        ),
        (
            "scoped_session_v0.yaml",
            lambda data: data["dependencies"].update({"modules": ["undeclared_module_v0"]}),
            "dependency module 'undeclared_module_v0' is not declared",
        ),
        (
            "scoped_session_v0.yaml",
            lambda data: data["used_by"].update({"rules": ["PBE-99"]}),
            "used_by rule 'PBE-99' is not in the compiled corpus",
        ),
        (
            "scoped_session_v0.yaml",
            lambda data: data["code_bindings"].update(
                {"fact_resolvers": ["nabdico.runtime.no_such_module.resolve"]}
            ),
            "code binding cannot import",
        ),
        (
            "scoped_session_v0.yaml",
            lambda data: data.update({"metrics": []}),
            "needs at least one metric",
        ),
    ],
)
def test_invalid_manifests_fail_loudly(tmp_path, compiled_rules, target, mutation, expected):
    sandbox = copy_sandbox(tmp_path)
    mutate_module(sandbox, target, mutation)
    errors = validate_cis(sandbox, compiled_rules)
    assert any(expected in error for error in errors), errors


def test_design_only_module_skips_binding_and_metric_requirements(tmp_path, compiled_rules):
    sandbox = copy_sandbox(tmp_path)
    mutate_module(
        sandbox,
        "scoped_session_v0.yaml",
        lambda data: data.update(
            {
                "status": "design_only",
                "metrics": [],
                "code_bindings": {"fact_resolvers": ["nabdico.runtime.no_such_module.resolve"]},
            }
        ),
    )
    assert validate_cis(sandbox, compiled_rules) == []


def test_duplicate_module_ids_are_rejected(tmp_path, compiled_rules):
    sandbox = copy_sandbox(tmp_path)
    source = sandbox / "cis" / "modules" / "scoped_session_v0.yaml"
    (sandbox / "cis" / "modules" / "zz_copy.yaml").write_text(
        source.read_text(encoding="utf-8"), encoding="utf-8"
    )
    errors = validate_cis(sandbox, compiled_rules)
    assert any("duplicate cis module id 'scoped_session_v0'" in error for error in errors)


def test_workflow_with_unregistered_action_is_rejected(tmp_path, compiled_rules):
    sandbox = copy_sandbox(tmp_path)
    path = sandbox / "cis" / "workflows" / "session_denial_response_v0.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data["actions"].append("summon_committee")
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    errors = validate_cis(sandbox, compiled_rules)
    assert any(
        "action 'summon_committee' is not in the consequence_classes vocabulary" in error
        for error in errors
    )


def test_rule_referencing_unknown_cis_workflow_is_rejected(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    rule_path = next((sandbox / "rules").glob("**/PBE-07.yaml"))
    data = yaml.safe_load(rule_path.read_text(encoding="utf-8"))
    data["O"]["on_violation"].update(
        {"consequence_scope": "cis", "workflow": "no_such_workflow_v0"}
    )
    rule_path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    errors = validate_cis(sandbox, compile_sandbox(sandbox))
    assert any(
        "references cis workflow 'no_such_workflow_v0' which has no manifest" in error
        for error in errors
    )


def test_sandbox_without_cis_directory_is_valid(tmp_path, compiled_rules):
    sandbox = copy_sandbox(tmp_path)
    shutil.rmtree(sandbox / "cis")
    assert validate_cis(sandbox, compiled_rules) == []


def test_cis_binding_decorator_records_implementation_evidence():
    @cis_binding(
        module_id="scoped_session_v0",
        role="fact_resolver",
        outputs=["scoped_session_exists"],
    )
    def resolve_scoped_session_exists(state, event):
        return True

    bindings = registered_bindings("scoped_session_v0")
    record = next(
        binding
        for binding in bindings
        if binding.import_path.endswith("resolve_scoped_session_exists")
    )
    assert record.role == "fact_resolver"
    assert record.outputs == ["scoped_session_exists"]
    assert resolve_scoped_session_exists.__cis_binding__ is record
