"""High-level compiler orchestration for sandboxes."""

from dataclasses import dataclass
from pathlib import Path

import yaml

from nabdico.exceptions import NabdicoError, RuleLoadError
from nabdico.frontend.load import load_rule, rule_paths
from nabdico.frontend.model import RuleAst
from nabdico.frontend.resolve import load_condition_kinds, load_vocab, resolve_rule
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


@dataclass(frozen=True)
class LinkGap:
    """A condition-value match that could not be resolved through the registry.

    Surfaced instead of wiring an edge — the linking analogue of the
    evaluator's unclassified-action signal.
    """

    kind: str
    label: str
    rule_id: str
    detail: str


@dataclass(frozen=True)
class SandboxCompilation:
    rules: tuple["CompiledRule", ...]
    gaps: tuple[LinkGap, ...]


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
    return lower_rule(rule, condition_kinds=load_condition_kinds(sandbox_root))


def _validated_rules(
    sandbox_root: Path, scenario: str | None = None
) -> list[tuple[Path, RuleAst]]:
    vocab = load_vocab(sandbox_root)
    supported = load_supported_statement_types(sandbox_root)
    validated = []
    seen_ids: dict[str, Path] = {}
    for path in rule_paths(sandbox_root, scenario):
        rule = load_rule(path)
        previous = seen_ids.get(rule.rule_id)
        if previous is not None and previous.resolve() != path.resolve():
            raise RuleLoadError(
                f"duplicate rule_id '{rule.rule_id}' in distinct files: {previous} and {path}"
            )
        seen_ids[rule.rule_id] = path
        resolve_rule(rule, vocab)
        typecheck_rule(rule, supported)
        validated.append((path, rule))
    return validated


def _component_index(
    rules: list[RuleAst],
    condition_registry: set[str],
) -> tuple[dict[str, dict[str, str | None]], list[LinkGap]]:
    """Map condition labels to the constitutive rule that defines them.

    A label only enters the index when it resolves through the condition
    registry (vocab/condition_classes) — label-equality alone never wires an
    edge. Unregistered labels are surfaced as LinkGaps instead.
    """
    index: dict[str, dict[str, str | None]] = {}
    gaps: list[LinkGap] = []
    for rule in rules:
        if getattr(rule, "statement_type", None) != "constitutive":
            continue
        entity = (getattr(rule, "constituted_entity", None) or {}).get("entity_type")
        labels: list[str] = []
        if entity:
            labels.append(f"{entity}_exists")
        labels.extend(getattr(rule, "constituted_conditions", []))
        for label in labels:
            if condition_registry and label not in condition_registry:
                gaps.append(
                    LinkGap(
                        kind="condition_not_in_registry",
                        label=label,
                        rule_id=rule.rule_id,
                        detail=(
                            f"constitutive rule {rule.rule_id} exposes '{label}' but it is not a "
                            "condition_classes registry entry; no component_condition edge is wired"
                        ),
                    )
                )
                continue
            index[label] = {"rule_id": rule.rule_id, "entity_type": entity}
    return index, gaps


def _links_for_rule(rule: RuleAst, index: dict[str, dict[str, str | None]]) -> dict[str, dict[str, str | None]]:
    conditions = list(rule.c.activation_conditions) + list(rule.c.execution_constraints)
    return {condition: index[condition] for condition in conditions if condition in index}


def _event_index(rules: list[RuleAst]) -> dict[str, list[str]]:
    """Map each activation condition to every rule it activates (many-to-many)."""
    index: dict[str, list[str]] = {}
    for rule in rules:
        for condition in rule.c.activation_conditions:
            targets = index.setdefault(condition, [])
            if rule.rule_id not in targets:
                targets.append(rule.rule_id)
    return index


def _event_links_for_rule(
    rule: RuleAst,
    index: dict[str, list[str]],
    condition_registry: set[str],
    gaps: list[LinkGap],
) -> list[dict[str, str]]:
    """Link an `emit_<x>` on-compliance consequence to every rule activated by `<x>`."""
    on_compliance = (rule.o or {}).get("on_compliance") or {}
    actions = on_compliance.get("actions") or []
    links: list[dict[str, str]] = []
    for action in actions:
        if not isinstance(action, str) or not action.startswith("emit_"):
            continue
        produced = action[len("emit_") :]
        targets = sorted(target for target in index.get(produced, []) if target != rule.rule_id)
        if not targets:
            continue
        if condition_registry and produced not in condition_registry:
            gaps.append(
                LinkGap(
                    kind="condition_not_in_registry",
                    label=produced,
                    rule_id=rule.rule_id,
                    detail=(
                        f"rule {rule.rule_id} emits '{produced}' matching an activation condition of "
                        f"{', '.join(targets)}, but the label is not a condition_classes registry "
                        "entry; no event_activation edge is wired"
                    ),
                )
            )
            continue
        links.extend({"to": target, "label": produced} for target in targets)
    return links


def compile_sandbox_detailed(
    sandbox_root: Path, scenario: str | None = None
) -> SandboxCompilation:
    vocab = load_vocab(sandbox_root)
    condition_registry = vocab.get("condition_classes", set())
    condition_kinds = load_condition_kinds(sandbox_root)
    rules = [rule for _, rule in _validated_rules(sandbox_root, scenario)]
    index, gaps = _component_index(rules, condition_registry)
    events = _event_index(rules)
    compiled = []
    for rule in rules:
        link_targets = _links_for_rule(rule, index)
        event_links = _event_links_for_rule(rule, events, condition_registry, gaps)
        component_links = {condition: str(target["rule_id"]) for condition, target in link_targets.items()}
        compiled.append(
            lower_rule(
                rule,
                component_links,
                event_links,
                link_targets=link_targets,
                condition_kinds=condition_kinds,
            )
        )
    compiled.sort(key=lambda rule: rule.rule_id)
    return SandboxCompilation(
        rules=tuple(compiled),
        gaps=tuple(sorted(gaps, key=lambda gap: (gap.rule_id, gap.label))),
    )


def compile_sandbox(sandbox_root: Path, scenario: str | None = None) -> list[CompiledRule]:
    return list(compile_sandbox_detailed(sandbox_root, scenario).rules)


def check_sandbox(sandbox_root: Path, scenario: str | None = None) -> list[RuleReport]:
    vocab = load_vocab(sandbox_root)
    supported = load_supported_statement_types(sandbox_root)
    reports: list[RuleReport] = []
    seen_ids: dict[str, Path] = {}
    for path in rule_paths(sandbox_root, scenario):
        rule_id = path.stem
        try:
            rule = load_rule(path)
            rule_id = rule.rule_id
            previous = seen_ids.get(rule.rule_id)
            if previous is not None and previous.resolve() != path.resolve():
                raise RuleLoadError(
                    f"duplicate rule_id '{rule.rule_id}' in distinct files: {previous} and {path}"
                )
            seen_ids[rule.rule_id] = path
            resolve_rule(rule, vocab)
            typecheck_rule(rule, supported)
            lower_rule(rule)
            reports.append(RuleReport(path=path, rule_id=rule_id))
        except NabdicoError as exc:
            reports.append(RuleReport(path=path, rule_id=rule_id, errors=(str(exc),)))
    return reports
