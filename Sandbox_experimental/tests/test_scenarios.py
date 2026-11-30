"""Tests for scenario-scoped rule sets and compiler scoping."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from nabdico.compiler import compile_sandbox, compile_sandbox_detailed, check_sandbox
from nabdico.exceptions import RuleLoadError
from nabdico.frontend.scenarios import list_scenario_manifests

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[2]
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
    assert len(rules) == 30


def _sandbox_copy(tmp_path: Path) -> Path:
    target = tmp_path / "sandbox"
    shutil.copytree(SANDBOX, target)
    return target


def _rewrite_manifest(sandbox: Path, manifest_id: str, **changes) -> None:
    path = sandbox / "scenarios" / manifest_id / "scenario.yaml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    data.update(changes)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def test_cli_lists_only_validated_manifest_scenarios():
    run = subprocess.run(
        [sys.executable, "-m", "nabdico.cli", "scenarios", "list", str(SANDBOX)],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert run.returncode == 0, run.stderr
    assert run.stdout.splitlines() == [
        "delegated_case_operation_v0",
        "document_disclosure_v0",
        "public_benefits_v0",
        "simple_identity_activation_v0",
    ]


@pytest.mark.parametrize("legacy_name", ["constitutional", "operational"])
def test_archived_root_names_are_not_selectable_scenarios(legacy_name):
    with pytest.raises(RuleLoadError, match="manifest does not exist"):
        compile_sandbox(SANDBOX, scenario=legacy_name)


def test_selected_scenario_requires_a_matching_manifest_id(tmp_path):
    sandbox = _sandbox_copy(tmp_path)
    _rewrite_manifest(sandbox, "public_benefits_v0", scenario_id="different_id")
    with pytest.raises(RuleLoadError, match="does not match requested scenario"):
        compile_sandbox(sandbox, scenario="public_benefits_v0")


def test_selected_scenario_requires_manifest_file_and_required_fields(tmp_path):
    sandbox = _sandbox_copy(tmp_path)
    manifest = sandbox / "scenarios" / "public_benefits_v0" / "scenario.yaml"
    manifest.unlink()
    with pytest.raises(RuleLoadError, match="manifest does not exist"):
        compile_sandbox(sandbox, scenario="public_benefits_v0")

    manifest.write_text(
        yaml.safe_dump(
            {
                "scenario_id": "public_benefits_v0",
                "public_agents": [],
                "external_agents": [],
                "rule_set": "public_benefits_v0",
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(RuleLoadError, match="description: Field required"):
        compile_sandbox(sandbox, scenario="public_benefits_v0")


@pytest.mark.parametrize("rule_set", ["../public_benefits_v0", "nested/path"])
def test_manifest_rejects_unsafe_rule_set_names(tmp_path, rule_set):
    sandbox = _sandbox_copy(tmp_path)
    _rewrite_manifest(sandbox, "public_benefits_v0", rule_set=rule_set)
    with pytest.raises(RuleLoadError, match="safe relative directory name"):
        compile_sandbox(sandbox, scenario="public_benefits_v0")


def test_manifest_rejects_missing_and_empty_rule_sets(tmp_path):
    sandbox = _sandbox_copy(tmp_path)
    _rewrite_manifest(sandbox, "public_benefits_v0", rule_set="missing_rules")
    with pytest.raises(RuleLoadError, match="does not exist"):
        compile_sandbox(sandbox, scenario="public_benefits_v0")
    (sandbox / "rules" / "missing_rules").mkdir()
    with pytest.raises(RuleLoadError, match="contains no rule YAML files"):
        compile_sandbox(sandbox, scenario="public_benefits_v0")


def test_manifest_rejects_unknown_agent_roles(tmp_path):
    sandbox = _sandbox_copy(tmp_path)
    _rewrite_manifest(sandbox, "public_benefits_v0", public_agents=["unknown_role"])
    with pytest.raises(RuleLoadError, match="not in the controlled vocabulary"):
        list_scenario_manifests(sandbox)


def test_whole_compile_rejects_unowned_rule_directories(tmp_path):
    sandbox = _sandbox_copy(tmp_path)
    extra = sandbox / "rules" / "unowned" / "operational"
    extra.mkdir(parents=True)
    shutil.copy2(
        sandbox / "rules" / "public_benefits_v0" / "operational" / "PBE-01.yaml",
        extra / "PBE-01.yaml",
    )
    with pytest.raises(RuleLoadError, match="unowned top-level rule content"):
        compile_sandbox(sandbox)


def test_manifests_may_share_one_physical_rule_set_without_duplication(tmp_path):
    sandbox = _sandbox_copy(tmp_path)
    source = sandbox / "scenarios" / "public_benefits_v0" / "scenario.yaml"
    shared = sandbox / "scenarios" / "shared_public_benefits_v0"
    shared.mkdir()
    data = yaml.safe_load(source.read_text(encoding="utf-8"))
    data["scenario_id"] = "shared_public_benefits_v0"
    (shared / "scenario.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    assert len(compile_sandbox(sandbox)) == 30


def test_duplicate_rule_ids_across_distinct_files_fail(tmp_path):
    sandbox = _sandbox_copy(tmp_path)
    source = sandbox / "rules" / "public_benefits_v0" / "operational" / "PBE-01.yaml"
    shutil.copy2(source, source.with_name("duplicate.yaml"))
    with pytest.raises(RuleLoadError, match="duplicate rule_id 'PBE-01'"):
        compile_sandbox(sandbox)
