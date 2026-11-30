"""Step 0 compiler debt-gate tests: O validation, many-to-many event links,
registry validation, and `nabdico check --strict`."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from nabdico.compiler import check_sandbox, compile_sandbox
from nabdico.frontend.registries import validate_registries
from nabdico.frontend.resolve import load_vocab

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[2]
SANDBOX = ROOT / "diad-sandbox"


def copy_sandbox(tmp_path: Path) -> Path:
    target = tmp_path / "diad-sandbox"
    shutil.copytree(SANDBOX, target)
    return target


def mutate_rule(sandbox: Path, rule_name: str, mutator) -> None:
    path = next((sandbox / "rules").glob(f"**/{rule_name}"))
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    mutator(data)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def check_errors(sandbox: Path) -> str:
    reports = check_sandbox(sandbox)
    return "\n".join(error for report in reports for error in report.errors)


def test_unregistered_consequence_action_is_rejected(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    mutate_rule(
        sandbox,
        "PBE-07.yaml",
        lambda data: data["O"]["on_violation"].update({"actions": ["blockk", "log"]}),
    )
    assert (
        "O.on_violation action 'blockk' is not in the consequence_classes vocabulary"
        in check_errors(sandbox)
    )


def test_emit_of_unregistered_condition_label_is_rejected(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    mutate_rule(
        sandbox,
        "OPS-VERIFY-IDENTITY-001.yaml",
        lambda data: data["O"]["on_compliance"].update({"actions": ["emit_identity_review_comppleted"]}),
    )
    assert (
        "O.on_compliance action 'emit_identity_review_comppleted' emits "
        "'identity_review_comppleted' which is not in the condition_classes vocabulary"
        in check_errors(sandbox)
    )


@pytest.mark.parametrize(
    ("mutation", "expected"),
    [
        (
            lambda data: data["O"]["on_violation"].update({"consequence_scope": "galactic"}),
            "O.on_violation.consequence_scope 'galactic' must be one of",
        ),
        (
            lambda data: data["O"]["on_violation"].update({"consequence_scope": "cis"}),
            "O.on_violation with consequence_scope 'cis' requires a workflow reference",
        ),
        (
            lambda data: data["O"]["on_violation"].update(
                {"consequence_scope": "local", "workflow": "some_workflow_v0"}
            ),
            "O.on_violation.workflow requires consequence_scope 'scenario' or 'cis'",
        ),
    ],
)
def test_consequence_scope_shape_is_validated(tmp_path, mutation, expected):
    sandbox = copy_sandbox(tmp_path)
    mutate_rule(sandbox, "PBE-07.yaml", mutation)
    assert expected in check_errors(sandbox)


def test_consequence_scope_cis_with_workflow_is_accepted(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    mutate_rule(
        sandbox,
        "PBE-07.yaml",
        lambda data: data["O"]["on_violation"].update(
            {"consequence_scope": "cis", "workflow": "unauthorized_access_response_v0"}
        ),
    )
    reports = check_sandbox(sandbox)
    assert all(report.ok for report in reports)


def test_emit_links_every_rule_sharing_the_activation_condition():
    """identity_review_completed activates two rules; the emitting rule must link to both.

    This is the Day14 first-wins bug: file sort order used to pick
    CONST-IDENTITY-CLAIM-001 and silently drop OPS-ACTIVATE-APPLICATION-001.
    """
    compiled = {rule.rule_id: rule.stable_dict() for rule in compile_sandbox(SANDBOX)}
    event_edges = [
        edge
        for edge in compiled["OPS-VERIFY-IDENTITY-001"]["map_edges"]
        if edge["type"] == "event_activation" and edge.get("label") == "identity_review_completed"
    ]
    targets = {edge["to"] for edge in event_edges}
    assert targets == {"rule:CONST-IDENTITY-CLAIM-001", "rule:OPS-ACTIVATE-APPLICATION-001"}


def test_registry_entry_with_unknown_class_is_rejected(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    registry_path = sandbox / "registries" / "actor_registry.yaml"
    data = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    data["actors"][0]["actor_class"] = "unlisted_actor_class"
    registry_path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    errors = validate_registries(sandbox, load_vocab(sandbox))
    assert any(
        "actor_class 'unlisted_actor_class' is not in the controlled vocabulary" in error
        for error in errors
    )


def test_capability_referencing_unknown_actor_is_rejected(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    registry_path = sandbox / "registries" / "capability_registry.yaml"
    data = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    data["capabilities"][0]["actor_id"] = "ghost_actor_999"
    registry_path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    errors = validate_registries(sandbox, load_vocab(sandbox))
    assert any("actor_id 'ghost_actor_999' is not in the actor registry" in error for error in errors)


def test_current_registries_are_clean():
    assert validate_registries(SANDBOX, load_vocab(SANDBOX)) == []


def test_cli_check_strict_passes_on_clean_sandbox():
    result = subprocess.run(
        [sys.executable, "-m", "nabdico.cli", "check", str(SANDBOX), "--strict"],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "0 failures, 0 link gaps" in result.stdout


def test_cli_check_strict_fails_on_link_gaps(tmp_path):
    sandbox = copy_sandbox(tmp_path)
    # An unregistered constituted condition passes per-rule checks but leaves a
    # dangling cross-rule link, which only --strict surfaces as a failure.
    mutate_rule(
        sandbox,
        "CONST-SESSION-001.yaml",
        lambda data: data.update(
            {"constituted_conditions": (data.get("constituted_conditions") or []) + ["unregistered_condition_label"]}
        ),
    )
    strict = subprocess.run(
        [sys.executable, "-m", "nabdico.cli", "check", str(sandbox), "--strict"],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert strict.returncode == 1, strict.stdout + strict.stderr
    assert "GAP   CONST-SESSION-001" in strict.stdout
    assert "1 link gaps" in strict.stdout

    lenient = subprocess.run(
        [sys.executable, "-m", "nabdico.cli", "check", str(sandbox)],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )
    assert lenient.returncode == 0, lenient.stdout + lenient.stderr
