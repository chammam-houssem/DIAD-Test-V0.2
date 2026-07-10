from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import yaml


def load_rules(rules_root: str | Path) -> List[Dict[str, Any]]:
    rules_root = Path(rules_root)
    rules = []
    for path in sorted(rules_root.glob("**/*.yaml")):
        data = yaml.safe_load(path.read_text()) or {}
        if isinstance(data, dict):
            data["_path"] = str(path)
            rules.append(data)
    return rules


def summarize_rule(rule: Dict[str, Any]) -> Dict[str, Any]:
    b = rule.get("B") or {}
    direct = b.get("direct_object") or {}
    indirect = b.get("indirect_object") or {}
    return {
        "rule_id": rule.get("rule_id"),
        "statement_type": rule.get("statement_type"),
        "institutional_level": rule.get("institutional_level"),
        "action_situation": rule.get("action_situation"),
        "iad_rule_type": rule.get("iad_rule_type"),
        "runtime_evaluation_type": (rule.get("runtime") or {}).get("evaluation_type"),
        "A_actor_class": (rule.get("A") or {}).get("actor_class"),
        "B_object_type": b.get("object_type"),
        "B_direct_object_kind": direct.get("object_kind"),
        "B_direct_object_class": direct.get("object_class"),
        "B_indirect_actor_class": indirect.get("actor_class"),
        "B_indirect_actor_role": indirect.get("actor_role"),
        "I_action_class": (rule.get("I") or {}).get("action_class"),
    }


def count_by(rules: List[Dict[str, Any]], key: str) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for rule in rules:
        value = rule.get(key)
        if isinstance(value, list):
            for item in value:
                counts[item] = counts.get(item, 0) + 1
        elif value is not None:
            counts[str(value)] = counts.get(str(value), 0) + 1
    return counts


def inspect_rules(rules_directory: str | Path) -> Dict[str, Any]:
    rules = load_rules(Path(rules_directory))
    summaries = [summarize_rule(rule) for rule in rules]
    return {
        "rule_count": len(rules),
        "rules": summaries,
        "counts": {
            "statement_type": count_by(rules, "statement_type"),
            "institutional_level": count_by(rules, "institutional_level"),
            "runtime_evaluation_type": count_by(
                [rule.get("runtime") or {} for rule in rules], "evaluation_type"
            ),
        },
    }


def format_summary(summary: Dict[str, Any]) -> str:
    lines: List[str] = []
    lines.append("rule_id: " + str(summary.get("rule_id", "<missing>")))
    lines.append("  statement_type: " + str(summary.get("statement_type", "<missing>")))
    lines.append("  institutional_level: " + str(summary.get("institutional_level", "<missing>")))
    lines.append("  action_situation: " + str(summary.get("action_situation", "<missing>")))
    lines.append("  iad_rule_type: " + str(summary.get("iad_rule_type", "<missing>")))
    lines.append("  runtime_evaluation_type: " + str(summary.get("runtime_evaluation_type", "<missing>")))
    lines.append("  A.actor_class: " + str(summary.get("A_actor_class", "<missing>")))
    lines.append("  B.object_type: " + str(summary.get("B_object_type", "<missing>")))
    lines.append("  B.direct_object.object_kind: " + str(summary.get("B_direct_object_kind", "<missing>")))
    lines.append("  B.direct_object.object_class: " + str(summary.get("B_direct_object_class", "<missing>")))
    lines.append("  B.indirect_object.actor_class: " + str(summary.get("B_indirect_actor_class", "<missing>")))
    lines.append("  B.indirect_object.actor_role: " + str(summary.get("B_indirect_actor_role", "<missing>")))
    lines.append("  I.action_class: " + str(summary.get("I_action_class", "<missing>")))
    return "\n".join(lines)
