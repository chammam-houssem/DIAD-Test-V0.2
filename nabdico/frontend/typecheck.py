"""Profile and rule-shape checks for the Phase 1A compiler."""

from nabdico.exceptions import RuleCheckError
from nabdico.frontend.model import RuleAst

VALID_STATEMENT_TYPES = {
    "regulative",
    "constitutive",
    "hybrid",
    "polymorphic",
    "regulative_constitutive_hybrid",
    "constitutive_regulative_hybrid",
}
VALID_LEVELS = {"constitutional", "collective_choice", "operational"}
VALID_EVAL_TYPES = {"event_local", "state_dependent", "temporal", "trace_level"}
VALID_STATE_EFFECTS = {"none", "update", "invalidate", "restore"}
VALID_NESTING_TYPES = {"none", "horizontal", "vertical", "component_level"}
VALID_NESTING_OPERATORS = {"all", "any", "before", "after", "none"}
VALID_STATEMENT_ROLES = {"none", "monitored", "consequential", "supporting"}
VALID_DEONTIC_OPERATORS = {
    "must",
    "may",
    "may_not",
    "must_not",
    "shall",
    "may_only",
    "required",
    "permitted",
    "prohibited",
    "conditional",
}
REQUIRED_PROVENANCE = ("document", "section", "source_text", "coder", "confidence")
VALID_CONSEQUENCE_SCOPES = {"local", "scenario", "cis"}
CONSEQUENCE_BLOCKS = ("on_violation", "on_compliance", "on_nonfulfillment")


def typecheck_rule(rule: RuleAst, supported_statement_types: set[str] | None = None) -> RuleAst:
    errors: list[str] = []

    if rule.statement_type not in VALID_STATEMENT_TYPES:
        errors.append(f"statement_type '{rule.statement_type}' is not supported")
    if supported_statement_types and rule.statement_type not in supported_statement_types:
        errors.append(f"statement_type '{rule.statement_type}' is not declared by profile")
    if rule.institutional_level not in VALID_LEVELS:
        errors.append(f"institutional_level must be one of {sorted(VALID_LEVELS)}")
    if not rule.iad_rule_type:
        errors.append("iad_rule_type is required")

    for field in REQUIRED_PROVENANCE:
        value = getattr(rule.source, field)
        if value in (None, ""):
            errors.append(f"source.{field} is required")

    if not rule.c.activation_conditions or not rule.c.execution_constraints:
        errors.append("C must be decomposed into activation_conditions and execution_constraints")

    nesting_type = rule.n.get("nesting_type")
    if nesting_type and nesting_type not in VALID_NESTING_TYPES:
        errors.append(f"n.nesting_type '{nesting_type}' is not supported")
    logical_operator = rule.n.get("logical_operator")
    if logical_operator and logical_operator not in VALID_NESTING_OPERATORS:
        errors.append(f"n.logical_operator '{logical_operator}' is not supported")
    statement_role = rule.n.get("statement_role")
    if statement_role and statement_role not in VALID_STATEMENT_ROLES:
        errors.append(f"n.statement_role '{statement_role}' is not supported")

    if rule.statement_type == "constitutive":
        if not rule.constituted_entity:
            errors.append("constitutive rule requires constituted_entity")
        if not rule.constituting_properties:
            errors.append("constitutive rule requires constituting_properties")
        on_nonfulfillment = rule.o.get("on_nonfulfillment") or {}
        if on_nonfulfillment.get("consequence_type") != "existential":
            errors.append("constitutive O.on_nonfulfillment.consequence_type must be existential")
    else:
        if not rule.d.operator:
            errors.append("regulative rule requires D.operator")
        elif rule.d.operator not in VALID_DEONTIC_OPERATORS:
            errors.append(f"D.operator '{rule.d.operator}' is not supported")
        if not rule.i.action_class:
            errors.append("regulative rule requires I.action_class")

    for block_name in CONSEQUENCE_BLOCKS:
        block = (rule.o or {}).get(block_name) or {}
        if not isinstance(block, dict):
            continue
        scope = block.get("consequence_scope")
        workflow = block.get("workflow")
        if scope is not None and scope not in VALID_CONSEQUENCE_SCOPES:
            errors.append(
                f"O.{block_name}.consequence_scope '{scope}' must be one of "
                f"{sorted(VALID_CONSEQUENCE_SCOPES)}"
            )
        if scope in ("scenario", "cis") and not workflow:
            errors.append(
                f"O.{block_name} with consequence_scope '{scope}' requires a workflow reference"
            )
        if workflow and scope not in ("scenario", "cis"):
            errors.append(
                f"O.{block_name}.workflow requires consequence_scope 'scenario' or 'cis'"
            )

    if rule.runtime.evaluation_type not in VALID_EVAL_TYPES:
        errors.append(f"runtime.evaluation_type must be one of {sorted(VALID_EVAL_TYPES)}")
    if rule.runtime.state_effect and rule.runtime.state_effect not in VALID_STATE_EFFECTS:
        errors.append(f"runtime.state_effect must be one of {sorted(VALID_STATE_EFFECTS)}")

    if errors:
        raise RuleCheckError(f"{rule.rule_id}: {'; '.join(errors)}")
    return rule
