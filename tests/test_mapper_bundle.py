"""Contract tests for the compiler-owned mapper-bundle/v0.2 export."""

import json
from pathlib import Path

import pytest

from nabdico.mapper_bundle import build_mapper_bundle, write_mapper_bundle


SANDBOX = Path(__file__).resolve().parents[1] / "diad-sandbox"


def test_mapper_bundle_is_complete_and_provenanced():
    bundle = build_mapper_bundle(SANDBOX)

    assert bundle["manifest"]["schema_version"] == "mapper-bundle/v0.2"
    assert bundle["manifest"]["strict_check"] == {"ok": True, "warnings": []}
    assert bundle["manifest"]["rule_counts"]["full_library"] == 30
    assert {rule["rule_id"] for rule in bundle["policy"]["rules"]} == {
        rule_id for scenario in bundle["scenarios"] for rule_id in scenario["rule_ids"]
    }
    assert all(node["data"]["provenance"]["source"] == "compiled_ir" for node in bundle["institutional_graph"]["nodes"])
    assert all(edge["derivation"] for edge in bundle["institutional_graph"]["edges"])
    assert all(module["binding_evidence"]["provenance"]["source"] == "cis_manifest" for module in bundle["cis"]["modules"])


def test_mapper_bundle_check_detects_stale_or_tampered_export(tmp_path):
    output = tmp_path / "mapper-bundle" / "v0.2"
    target = write_mapper_bundle(SANDBOX, output)
    assert write_mapper_bundle(SANDBOX, output, check=True) == target

    data = json.loads(target.read_text(encoding="utf-8"))
    data["manifest"]["bundle_checksum"] = "tampered"
    target.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="stale or invalid"):
        write_mapper_bundle(SANDBOX, output, check=True)
