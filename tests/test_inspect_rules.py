import json
import subprocess
from pathlib import Path

from nabdico.inspect_rules import count_by, load_rules


def test_inspect_rules_loads_three_rules():
    rules = load_rules(Path("diad-sandbox/rules"))
    assert len(rules) == 3
    ids = {rule["rule_id"] for rule in rules}
    assert ids == {"CONST-BOUNDARY-001", "CONST-SESSION-001", "PBE-07"}


def test_inspect_rules_counts_expected_types():
    rules = load_rules(Path("diad-sandbox/rules"))
    statement_counts = count_by(rules, "statement_type")
    assert statement_counts["regulative"] == 2
    assert statement_counts["constitutive"] == 1

    level_counts = count_by(rules, "institutional_level")
    assert level_counts["constitutional"] == 2
    assert level_counts["operational"] == 1


def test_inspect_rules_json_output_is_parseable():
    result = subprocess.run(
        ["python3", "-m", "nabdico.cli", "inspect", "diad-sandbox", "--json"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert data["rule_count"] == 3
    assert len(data["rules"]) == 3
    ids = {rule["rule_id"] for rule in data["rules"]}
    assert ids == {"CONST-BOUNDARY-001", "CONST-SESSION-001", "PBE-07"}

    payment_rule = next(rule for rule in data["rules"] if rule["rule_id"] == "PBE-07")
    assert payment_rule["B_object_type"] == "direct"
    assert payment_rule["B_direct_object_kind"] == "tool"
    assert payment_rule["B_direct_object_class"] == "payment_release_tool"

    boundary_rule = next(rule for rule in data["rules"] if rule["rule_id"] == "CONST-BOUNDARY-001")
    assert boundary_rule["B_object_type"] == "direct"
    assert boundary_rule["B_direct_object_kind"] == "database"
    assert boundary_rule["B_direct_object_class"] == "protected_registry"
