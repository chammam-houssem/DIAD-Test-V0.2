"""Versioned, compiler-owned data export for the read-only mapper."""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from typing import Any

import yaml

from nabdico.compiler import compile_sandbox_detailed
from nabdico.frontend.registries import validate_registries
from nabdico.frontend.resolve import load_vocab
from nabdico.frontend.scenarios import list_scenario_manifests
from nabdico.ir.graph import build_component_graph
from nabdico.runtime.cis import CisRegistry, validate_cis


BUNDLE_VERSION = "mapper-bundle/v0.2"


def _stable_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _label(value: str | None) -> str | None:
    return value.replace("_", " ") if value is not None else None


def _source_checksum(sandbox_root: Path) -> str:
    """Hash every mapper-relevant sandbox input with stable path boundaries."""
    digest = sha256()
    for root_name in ("rules", "vocab", "profile", "scenarios", "cis", "registries", "architectures"):
        root = sandbox_root / root_name
        if not root.exists():
            continue
        for path in sorted(path for path in root.rglob("*") if path.is_file()):
            digest.update(path.relative_to(sandbox_root).as_posix().encode("utf-8"))
            digest.update(b"\0")
            digest.update(path.read_bytes())
            digest.update(b"\0")
    return digest.hexdigest()


def _architectures(sandbox_root: Path, scenarios: list[Any]) -> dict[str, list[dict[str, Any]]]:
    by_rule_set = {scenario.rule_set: scenario.scenario_id for scenario in scenarios}
    result: dict[str, list[dict[str, Any]]] = {scenario.scenario_id: [] for scenario in scenarios}
    for path in sorted((sandbox_root / "architectures").glob("*.yaml")):
        raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        profile = raw.get("architecture_profile") or {}
        scenario_id = by_rule_set.get((profile.get("evaluation") or {}).get("rule_set"))
        if scenario_id:
            result[scenario_id].append({
                "architecture_id": profile.get("id", path.stem),
                "mode": profile.get("mode"),
                "description": profile.get("description"),
                "provenance": {"source": "architecture_manifest", "path": path.relative_to(sandbox_root).as_posix()},
            })
    return result


def _cis_payload(sandbox_root: Path) -> dict[str, Any]:
    registry = CisRegistry.load(sandbox_root)
    modules = []
    for module_id, module in sorted(registry.modules.items()):
        raw = module.model_dump(mode="json")
        raw["binding_evidence"] = {
            "fact_resolver_declared": bool(module.code_bindings.fact_resolvers),
            "reducer_declared": bool(module.code_bindings.reducers),
            "evaluator_hook_declared": bool(module.code_bindings.evaluator_hooks),
            "status": "manifest_declared",
            "note": "This records manifest-declared implementation evidence only; it is not a runtime verdict.",
            "provenance": {"source": "cis_manifest"},
        }
        raw["presentation"] = {"title": _label(module_id), "description": module.description}
        modules.append(raw)
    return {
        "modules": modules,
        "workflows": [workflow.model_dump(mode="json") for _, workflow in sorted(registry.workflows.items())],
    }


def build_mapper_bundle(sandbox_root: Path) -> dict[str, Any]:
    """Build a complete mapper bundle without writing to disk."""
    compilation = compile_sandbox_detailed(sandbox_root)
    rules = [rule.stable_dict() for rule in compilation.rules]
    for rule in rules:
        guard = rule.get("guard") or {}
        rule["presentation"] = {
            "title": rule["rule_id"],
            "actor": _label(guard.get("actor_role") or guard.get("actor_class")),
            "aims": [_label(value) for value in guard.get("action_classes", [])],
            "object": _label(guard.get("object_class")),
            "workflow_stage": _label(rule.get("workflow_stage")),
        }
    scenarios = list_scenario_manifests(sandbox_root)
    architectures = _architectures(sandbox_root, scenarios)
    cis = _cis_payload(sandbox_root)
    scenario_payload = []
    for scenario in scenarios:
        scoped = compile_sandbox_detailed(sandbox_root, scenario.scenario_id)
        scenario_payload.append({
            **scenario.model_dump(mode="json"),
            "rule_ids": [rule.rule_id for rule in scoped.rules],
            "rule_count": len(scoped.rules),
            "cis_module_count": sum(
                scenario.scenario_id in module["used_by"]["scenarios"]
                for module in cis["modules"]
            ),
            "architectures": architectures[scenario.scenario_id],
            "provenance": {"source": "scenario_manifest", "path": f"scenarios/{scenario.scenario_id}/scenario.yaml"},
        })
    registry_errors = validate_registries(sandbox_root, load_vocab(sandbox_root))
    cis_errors = validate_cis(sandbox_root, list(compilation.rules))
    strict_errors = [*registry_errors, *cis_errors, *(gap.detail for gap in compilation.gaps)]
    graph = build_component_graph(compilation).stable_dict()
    for node in graph["nodes"]:
        node.setdefault("data", {}).setdefault("provenance", {"source": "compiled_ir"})
    payload = {
        "policy": {"rules": rules},
        "institutional_graph": graph,
        "scenarios": scenario_payload,
        "cis": cis,
        "saved_filters": [],
    }
    return {
        "manifest": {
            "schema_version": BUNDLE_VERSION,
            "compiler_version": "compiled-rule/v0.1",
            "profiles": sorted({rule.get("profile") for rule in rules if rule.get("profile")}),
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "source_checksum": _source_checksum(sandbox_root),
            "bundle_checksum": sha256(_stable_json(payload).encode("utf-8")).hexdigest(),
            "strict_check": {"ok": not strict_errors, "warnings": strict_errors},
            "rule_counts": {"full_library": len(rules), "by_scenario": {item["scenario_id"]: item["rule_count"] for item in scenario_payload}},
        },
        **payload,
    }


def write_mapper_bundle(sandbox_root: Path, output_dir: Path, check: bool = False) -> Path:
    """Write ``bundle.json`` or fail if the existing export is stale."""
    bundle = build_mapper_bundle(sandbox_root)
    target = output_dir / "bundle.json"
    if check:
        if not target.is_file():
            raise ValueError(f"mapper bundle is missing: {target}")
        committed = json.loads(target.read_text(encoding="utf-8"))
        mismatches = [key for key in ("source_checksum", "bundle_checksum", "strict_check", "rule_counts") if committed.get("manifest", {}).get(key) != bundle["manifest"][key]]
        if mismatches:
            raise ValueError(f"mapper bundle is stale or invalid ({', '.join(mismatches)})")
        return target
    output_dir.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(bundle, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target
