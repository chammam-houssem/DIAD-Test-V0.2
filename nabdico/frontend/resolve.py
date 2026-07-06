"""Name resolution against controlled vocabularies."""

from pathlib import Path

import yaml

from nabdico.exceptions import RuleResolutionError, VocabularyError
from nabdico.frontend.model import RuleAst

# Vocabulary group name -> runtime condition kind. The kinds drive evaluator
# dispatch: events match the triggering TypedEvent, facts resolve from
# canonical state, predicates run a registered resolver over (event, state).
CONDITION_KIND_BY_GROUP = {"facts": "fact", "predicates": "predicate", "events": "event"}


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


def load_condition_kinds(sandbox_root: Path) -> dict[str, str]:
    """Map every condition label to its kind (fact | predicate | event).

    Returns an empty map for a legacy flat (ungrouped) vocabulary. A label may
    belong to exactly one group — the runtime dispatches on the kind, so an
    ambiguous label would make guard evaluation ambiguous.
    """
    path = sandbox_root / "vocab" / "condition_classes.yaml"
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    groups = data.get("condition_classes")
    if not isinstance(groups, dict):
        return {}
    kinds: dict[str, str] = {}
    for group, labels in groups.items():
        kind = CONDITION_KIND_BY_GROUP.get(group)
        if kind is None:
            raise VocabularyError(
                f"condition_classes group '{group}' is not one of "
                f"{sorted(CONDITION_KIND_BY_GROUP)}"
            )
        for label in labels or []:
            existing = kinds.get(label)
            if existing is not None and existing != kind:
                raise VocabularyError(
                    f"condition label '{label}' appears in both the {existing}s and "
                    f"{kind}s vocabulary groups; a label must have exactly one kind"
                )
            kinds[str(label)] = kind
    return kinds


def _require_known(errors: list[str], label: str, value: str | None, allowed: set[str]) -> None:
    if value and allowed and value not in allowed:
        errors.append(f"{label} '{value}' is not in the controlled vocabulary")


def _require_all_known(errors: list[str], label: str, values: list[str], allowed: set[str]) -> None:
    if not allowed:
        return
    for value in values:
        if value not in allowed:
            errors.append(f"{label} '{value}' is not in the controlled vocabulary")


_CONSEQUENCE_BLOCKS = ("on_violation", "on_compliance", "on_nonfulfillment")
_EMIT_PREFIX = "emit_"


def _validate_consequence_actions(
    errors: list[str],
    rule: RuleAst,
    consequence_registry: set[str],
    condition_registry: set[str],
) -> None:
    """Enforce 'vocabulary is law' on O: actions bind to consequence_classes.

    An `emit_<x>` action is a workflow emission, not a consequence class; it is
    valid only when `<x>` is a registered condition label, so a typo can never
    silently drop an event_activation edge.
    """
    for block_name in _CONSEQUENCE_BLOCKS:
        block = (rule.o or {}).get(block_name) or {}
        if not isinstance(block, dict):
            continue
        for action in block.get("actions") or []:
            if not isinstance(action, str):
                errors.append(f"O.{block_name} actions must be strings, got {action!r}")
                continue
            if action.startswith(_EMIT_PREFIX):
                produced = action[len(_EMIT_PREFIX) :]
                if condition_registry and produced not in condition_registry:
                    errors.append(
                        f"O.{block_name} action '{action}' emits '{produced}' which is not "
                        "in the condition_classes vocabulary"
                    )
            elif consequence_registry and action not in consequence_registry:
                errors.append(
                    f"O.{block_name} action '{action}' is not in the consequence_classes vocabulary"
                )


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
    _validate_consequence_actions(
        errors,
        rule,
        vocab.get("consequence_classes", set()),
        vocab.get("condition_classes", set()),
    )

    if errors:
        joined = "; ".join(errors)
        raise RuleResolutionError(f"{rule.rule_id}: {joined}")
    return rule
