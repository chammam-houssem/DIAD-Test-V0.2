import json
import shutil
import subprocess
from pathlib import Path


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


def test_validate_rules_fails_missing_required_field(tmp_path):
    sandbox = tmp_path / "diad-sandbox"
    vocab_src = Path("diad-sandbox/vocab")
    shutil.copytree(vocab_src, sandbox / "vocab")
    rule_dir = sandbox / "rules" / "constitutional"
    rule_dir.mkdir(parents=True)
    invalid_rule = rule_dir / "invalid-rule.yaml"
    invalid_rule.write_text(
        """rule_id: INVALID-001
profile: nABDICO-runtime-v0.1
institutional_level: operational
A: { actor_class: public_agent }
B:
  object_type: direct
  direct_object:
    object_kind: tool
    object_class: payment_release_tool
D: { operator: may }
I: { action_class: [release] }
C:
  activation_conditions: [payment_release_requested]
  execution_constraints: [valid_approval_exists_in_canonical_record]
runtime:
  evaluation_type: state_dependent
"""
    )

    result = subprocess.run(
        ["python3", "validate_rules.py", str(sandbox)],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
    assert "missing required field: statement_type" in result.stdout
