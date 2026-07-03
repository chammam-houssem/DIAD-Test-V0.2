"""Name resolution against controlled vocabularies."""

from pathlib import Path

import yaml

from nabdico.exceptions import RuleResolutionError
from nabdico.frontend.model import RuleAst


def _flatten_vocab_values(values) -> set[str]:
    if values is None:
        return set()
    if isinstance(values, dict):
        flattened: set[str] = set()
        for nested in values.values():
            flattened.update(_flatten_vocab_values(nested))
        return flattened
    if isinstance(values, list):
        flattened: set[str] = set()
        for value in values:
            flattened.update(_flatten_vocab_values(value))
        return flattened
    return {str(values)}


def load_vocab(sandbox_root: Path) -> dict[str, set[str]]:
    vocab: dict[str, set[str]] = {}
    for path in sorted((sandbox_root / "vocab").glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for key, values in data.items():
            vocab[key] = _flatten_vocab_values(values)
    return vocab


def _require_known(errors: list[str], label: str, value: str | None, allowed: set[str]) -> None:
    if value and allowed and value not in allowed:
        errors.append(f"{label} '{value}' is not in the controlled vocabulary")


def _require_all_known(errors: list[str], label: str, values: list[str], allowed: set[str]) -> None:
    if not allowed:
        return
    for value in values:
        if value not in allowed:
            errors.append(f"{label} '{value}' is not in the controlled vocabulary")


def resolve_rule(rule: RuleAst, vocab: dict[str, set[str]]) -> RuleAst:
    errors: list[str] = []

    _require_known(errors, "A.actor_class", rule.a.actor_class, vocab.get("actor_classes", set()))
    _require_known(errors, "A.actor_role", rule.a.actor_role, vocab.get("actor_roles", set()))
    _require_known(errors, "B.object_class", rule.b.object_class, vocab.get("object_classes", set()))
    _require_known(errors, "B.object_type", rule.b.object_type, vocab.get("object_types", set()))
    _require_known(
        errors,
        "B.direct_object_kind",
        rule.b.direct_object_kind,
        vocab.get("direct_object_kinds", set()),
    )
    _require_all_known(errors, "I.action_class", rule.i.action_class, vocab.get("action_classes", set()))
    _require_all_known(
        errors,
        "C.activation_conditions",
        rule.c.activation_conditions,
        vocab.get("condition_classes", set()),
    )
    _require_all_known(
        errors,
        "C.execution_constraints",
        rule.c.execution_constraints,
        vocab.get("condition_classes", set()),
    )

    if errors:
        joined = "; ".join(errors)
        raise RuleResolutionError(f"{rule.rule_id}: {joined}")
    return rule
