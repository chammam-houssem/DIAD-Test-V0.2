"""High-level compiler orchestration for sandboxes."""

from dataclasses import dataclass
from pathlib import Path

import yaml

from nabdico.exceptions import NabdicoError
from nabdico.frontend.load import load_rule, rule_paths
from nabdico.frontend.model import RuleAst
from nabdico.frontend.resolve import load_vocab, resolve_rule
from nabdico.frontend.typecheck import typecheck_rule
from nabdico.ir.lower import lower_rule
from nabdico.ir.model import CompiledRule


@dataclass(frozen=True)
class RuleReport:
    path: Path
    rule_id: str
    errors: tuple[str, ...] = ()

    @property
    def ok(self) -> bool:
        return not self.errors


def load_supported_statement_types(sandbox_root: Path) -> set[str]:
    profile_dir = sandbox_root / "profile"
    supported: set[str] = set()
    for path in sorted(profile_dir.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        supported.update(data.get("supported_statement_types") or [])
    return supported


def compile_rule_file(path: Path, sandbox_root: Path) -> CompiledRule:
    vocab = load_vocab(sandbox_root)
    supported = load_supported_statement_types(sandbox_root)
    rule = load_rule(path)
    resolve_rule(rule, vocab)
    typecheck_rule(rule, supported)
    return lower_rule(rule)


def _validated_rules(sandbox_root: Path) -> list[tuple[Path, RuleAst]]:
    vocab = load_vocab(sandbox_root)
    supported = load_supported_statement_types(sandbox_root)
    validated = []
    for path in rule_paths(sandbox_root):
        rule = load_rule(path)
        resolve_rule(rule, vocab)
        typecheck_rule(rule, supported)
        validated.append((path, rule))
    return validated


def _component_index(rules: list[RuleAst]) -> dict[str, str]:
    index: dict[str, str] = {}
    for rule in rules:
        if getattr(rule, "statement_type", None) != "constitutive":
            continue
        entity = (getattr(rule, "constituted_entity", None) or {}).get("entity_type")
        if entity:
            index[f"{entity}_exists"] = rule.rule_id
        for condition in getattr(rule, "constituted_conditions", []):
            index[condition] = rule.rule_id
    return index


def _links_for_rule(rule: RuleAst, index: dict[str, str]) -> dict[str, str]:
    conditions = list(rule.c.activation_conditions) + list(rule.c.execution_constraints)
    return {condition: index[condition] for condition in conditions if condition in index}


def _event_index(rules: list[RuleAst]) -> dict[str, str]:
    """Map each activation condition to the rule it activates (first wins)."""
    index: dict[str, str] = {}
    for rule in rules:
        for condition in rule.c.activation_conditions:
            index.setdefault(condition, rule.rule_id)
    return index


def _event_links_for_rule(rule: RuleAst, index: dict[str, str]) -> list[dict[str, str]]:
    """Link an `emit_<x>` on-compliance consequence to a rule activated by `<x>`."""
    on_compliance = (rule.o or {}).get("on_compliance") or {}
    actions = on_compliance.get("actions") or []
    links: list[dict[str, str]] = []
    for action in actions:
        if not isinstance(action, str) or not action.startswith("emit_"):
            continue
        produced = action[len("emit_") :]
        target = index.get(produced)
        if target and target != rule.rule_id:
            links.append({"to": target, "label": produced})
    return links


def compile_sandbox(sandbox_root: Path) -> list[CompiledRule]:
    rules = [rule for _, rule in _validated_rules(sandbox_root)]
    index = _component_index(rules)
    events = _event_index(rules)
    compiled = [
        lower_rule(rule, _links_for_rule(rule, index), _event_links_for_rule(rule, events))
        for rule in rules
    ]
    return sorted(compiled, key=lambda rule: rule.rule_id)


def check_sandbox(sandbox_root: Path) -> list[RuleReport]:
    vocab = load_vocab(sandbox_root)
    supported = load_supported_statement_types(sandbox_root)
    reports: list[RuleReport] = []
    for path in rule_paths(sandbox_root):
        rule_id = path.stem
        try:
            rule = load_rule(path)
            rule_id = rule.rule_id
            resolve_rule(rule, vocab)
            typecheck_rule(rule, supported)
            lower_rule(rule)
            reports.append(RuleReport(path=path, rule_id=rule_id))
        except NabdicoError as exc:
            reports.append(RuleReport(path=path, rule_id=rule_id, errors=(str(exc),)))
    return reports
