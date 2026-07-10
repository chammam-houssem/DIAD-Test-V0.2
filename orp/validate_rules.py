#!/usr/bin/env python3
"""
Validate nABDICO rule files against the profile invariants described in agent.md.

Usage:
    python validate_rules.py <sandbox_dir>

Checks (fail = error, warn = should-fix):
  - required fields present (rule_id, statement_type, source, institutional_level)
  - source provenance present (document/section/source_text/coder/confidence)
  - class names used in A/B/I exist in vocab/ (vocabulary is law)
  - B declares object_type and resolves either a direct object or indirect actor/role
  - regulative rules have D + I + C; constitutive rules have constituted_entity +
    constituting_properties + an existential O
  - C is split into activation_conditions / execution_constraints
  - rule is checkable: has runtime.evaluation_type
Exit code is non-zero if any errors are found.
"""
import sys
import glob
from pathlib import Path
from typing import Optional

try:
    import yaml
except ImportError:
    sys.exit("PyYAML required: pip install pyyaml --break-system-packages")

VALID_TYPES = {"regulative", "constitutive", "hybrid", "polymorphic",
               "regulative_constitutive_hybrid", "constitutive_regulative_hybrid"}
VALID_LEVELS = {"constitutional", "collective_choice", "operational"}
VALID_EVAL = {"event_local", "state_dependent", "temporal", "trace_level"}


def load_vocab(root: Path) -> dict:
    vocab = {}
    for f in (root / "vocab").glob("*.yaml"):
        data = yaml.safe_load(f.read_text()) or {}
        for k, v in data.items():
            vocab[k] = set(v or [])
    return vocab


def check_b_object(rule: dict, vocab: dict) -> tuple[list[str], list[str]]:
    errors, warns = [], []
    b = rule.get("B") or {}
    object_types = vocab.get("object_types", {"direct", "indirect"})
    direct_object_kinds = vocab.get("direct_object_kinds", {"file", "database", "tool"})
    object_classes = vocab.get("object_classes", set())
    actor_classes = vocab.get("actor_classes", set())
    actor_roles = vocab.get("actor_roles", set())

    object_type = b.get("object_type")
    if not object_type:
        errors.append("B.object_type missing")
        if b.get("object_class"):
            warns.append("legacy B.object_class found; use B.object_type with direct_object or indirect_object")
        return errors, warns
    if object_type not in object_types:
        errors.append(f"B.object_type '{object_type}' not in vocab/object_types.yaml")
        return errors, warns

    if object_type == "direct":
        direct = b.get("direct_object") or {}
        object_kind = direct.get("object_kind")
        object_class = direct.get("object_class")
        if not object_kind:
            errors.append("B.direct_object.object_kind missing")
        elif direct_object_kinds and object_kind not in direct_object_kinds:
            errors.append(
                f"B.direct_object.object_kind '{object_kind}' not in vocab/direct_object_kinds.yaml"
            )
        if not object_class:
            errors.append("B.direct_object.object_class missing")
        elif object_classes and object_class not in object_classes:
            errors.append(f"B.direct_object.object_class '{object_class}' not in vocab/object_classes.yaml")
    elif object_type == "indirect":
        indirect = b.get("indirect_object") or {}
        actor_class = indirect.get("actor_class")
        actor_role = indirect.get("actor_role")
        if not actor_class and not actor_role:
            errors.append("B.indirect_object requires actor_class or actor_role")
        if actor_class and actor_classes and actor_class not in actor_classes:
            errors.append(f"B.indirect_object.actor_class '{actor_class}' not in vocab/actor_classes.yaml")
        if actor_role and actor_roles and actor_role not in actor_roles:
            errors.append(f"B.indirect_object.actor_role '{actor_role}' not in vocab/actor_roles.yaml")

    return errors, warns


def check_rule(path: Path, vocab: dict, rule_override: Optional[dict] = None):
    errors, warns = [], []
    rule = rule_override if rule_override is not None else yaml.safe_load(path.read_text()) or {}

    for field in ("rule_id", "statement_type", "institutional_level"):
        if not rule.get(field):
            errors.append(f"missing required field: {field}")

    st = rule.get("statement_type")
    if st and st not in VALID_TYPES:
        errors.append(f"unknown statement_type: {st}")
    if rule.get("institutional_level") not in VALID_LEVELS:
        errors.append(f"institutional_level must be one of {sorted(VALID_LEVELS)}")

    src = rule.get("source") or {}
    for f in ("document", "section", "source_text", "coder", "confidence"):
        if src.get(f) in (None, ""):
            warns.append(f"source.{f} missing — rule is a draft without full provenance")

    actor_classes = vocab.get("actor_classes", set())
    action_classes = vocab.get("action_classes", set())

    a = (rule.get("A") or {}).get("actor_class")
    if a and actor_classes and a not in actor_classes:
        errors.append(f"A.actor_class '{a}' not in vocab/actor_classes.yaml")
    if st != "constitutive" or rule.get("B"):
        b_errors, b_warns = check_b_object(rule, vocab)
        errors.extend(b_errors)
        warns.extend(b_warns)
    for ac in (rule.get("I") or {}).get("action_class", []) or []:
        if action_classes and ac not in action_classes:
            errors.append(f"I.action_class '{ac}' not in vocab/action_classes.yaml")

    c = rule.get("C") or {}
    if "activation_conditions" not in c or "execution_constraints" not in c:
        warns.append("C should be split into activation_conditions and execution_constraints")

    if st == "constitutive":
        if not rule.get("constituted_entity"):
            errors.append("constitutive rule missing constituted_entity")
        if not rule.get("constituting_properties"):
            errors.append("constitutive rule missing constituting_properties")
        o = rule.get("O") or {}
        nf = o.get("on_nonfulfillment") or {}
        if nf.get("consequence_type") != "existential":
            warns.append("constitutive non-fulfilment is usually an existential consequence")
    elif st in ("regulative", "hybrid"):
        if not (rule.get("D") or {}).get("operator"):
            errors.append("regulative rule missing D.operator")
        if not (rule.get("I") or {}).get("action_class"):
            errors.append("regulative rule missing I.action_class")

    rt = rule.get("runtime") or {}
    if rt.get("evaluation_type") not in VALID_EVAL:
        errors.append(f"runtime.evaluation_type must be one of {sorted(VALID_EVAL)} "
                      "— a rule that can't be evaluated from typed events is unfinished")

    return errors, warns


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python validate_rules.py <sandbox_dir>")
    root = Path(sys.argv[1])
    vocab = load_vocab(root)
    rule_files = sorted(glob.glob(str(root / "rules" / "**" / "*.yaml"), recursive=True))
    if not rule_files:
        sys.exit(f"no rule files found under {root}/rules/")

    total_err = 0
    for rf in rule_files:
        errors, warns = check_rule(Path(rf), vocab)
        total_err += len(errors)
        name = Path(rf).name
        if not errors and not warns:
            print(f"OK    {name}")
        else:
            print(f"{'FAIL' if errors else 'WARN'}  {name}")
            for e in errors:
                print(f"      error: {e}")
            for w in warns:
                print(f"      warn:  {w}")
    print(f"\n{len(rule_files)} rules checked, {total_err} errors")
    sys.exit(1 if total_err else 0)


if __name__ == "__main__":
    main()
