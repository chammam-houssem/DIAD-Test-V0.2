"""CIS registry — the Compositional Institutional Semantics binding layer.

CIS modules are named, versioned institutional components composed of nABDICO
rules (see docs/CIS_DOCTRINE.md). This module owns the three legs of the
binding layer:

1. Manifests (`diad-sandbox/cis/modules/*.yaml`, `cis/workflows/*.yaml`) —
   the source of truth, loaded into a queryable :class:`CisRegistry`.
2. `@cis_binding` decorators on runtime functions — implementation evidence,
   recorded in a process-level registry and cross-checkable against manifests.
3. :func:`validate_cis` — manifest validation wired into `nabdico check
   --strict`, so an invalid module reference fails loudly.

There is deliberately no CIS execution engine here: the evaluator evaluates
compiled rules; this registry only declares, indexes, and resolves modules.
"""

from pathlib import Path
from typing import Any, Callable, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from nabdico.exceptions import NabdicoError
from nabdico.frontend.resolve import load_condition_kinds, load_vocab
from nabdico.frontend.scenarios import declared_scenario_ids
from nabdico.ir.model import CompiledRule


class CisError(NabdicoError):
    """Raised when CIS manifests cannot be loaded into a registry."""


class CisPublicInterface(BaseModel):
    model_config = ConfigDict(extra="forbid")

    facts: list[str] = Field(default_factory=list)
    workflows: list[str] = Field(default_factory=list)


class CisDependencies(BaseModel):
    model_config = ConfigDict(extra="forbid")

    facts: list[str] = Field(default_factory=list)
    predicates: list[str] = Field(default_factory=list)
    events: list[str] = Field(default_factory=list)
    modules: list[str] = Field(default_factory=list)


class CisCodeBindings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    state_entities: list[str] = Field(default_factory=list)
    reducers: list[str] = Field(default_factory=list)
    fact_resolvers: list[str] = Field(default_factory=list)
    evaluator_hooks: list[str] = Field(default_factory=list)
    event_types: list[str] = Field(default_factory=list)
    tests: list[str] = Field(default_factory=list)


class CisRuntimeLogging(BaseModel):
    model_config = ConfigDict(extra="forbid")

    verdict_metadata_field: str = "cis_refs"


class CisUsedBy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenarios: list[str] = Field(default_factory=list)
    rules: list[str] = Field(default_factory=list)


class CisModule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    contract: str = "cis-module/v0.1"
    module_id: str
    module_type: Literal["fact_module", "workflow_module"]
    status: Literal["design_only", "draft", "bound"]
    version: str = "v0"
    description: str
    public_interface: CisPublicInterface = Field(default_factory=CisPublicInterface)
    parameters: dict[str, Any] = Field(default_factory=dict)
    dependencies: CisDependencies = Field(default_factory=CisDependencies)
    internal_rules: list[str] = Field(default_factory=list)
    code_bindings: CisCodeBindings = Field(default_factory=CisCodeBindings)
    runtime_logging: CisRuntimeLogging = Field(default_factory=CisRuntimeLogging)
    metrics: list[str] = Field(default_factory=list)
    used_by: CisUsedBy = Field(default_factory=CisUsedBy)


class CisWorkflow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    contract: str = "cis-workflow/v0.1"
    workflow_id: str
    version: str = "v0"
    description: str
    actions: list[str] = Field(default_factory=list)


class CisBinding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    module_id: str
    role: str  # fact_resolver | state_reducer | evaluator_hook
    import_path: str
    outputs: list[str] = Field(default_factory=list)
    events: list[str] = Field(default_factory=list)


# Process-level record of decorated runtime functions. Manifests remain the
# source of truth; these records are implementation evidence.
_PROCESS_BINDINGS: dict[str, list[CisBinding]] = {}


def cis_binding(
    module_id: str,
    role: str,
    outputs: list[str] | None = None,
    events: list[str] | None = None,
) -> Callable:
    def decorator(fn: Callable) -> Callable:
        binding = CisBinding(
            module_id=module_id,
            role=role,
            import_path=f"{fn.__module__}.{fn.__qualname__}",
            outputs=list(outputs or []),
            events=list(events or []),
        )
        records = _PROCESS_BINDINGS.setdefault(module_id, [])
        if binding.import_path not in {record.import_path for record in records}:
            records.append(binding)
        fn.__cis_binding__ = binding
        return fn

    return decorator


def registered_bindings(module_id: str) -> tuple[CisBinding, ...]:
    return tuple(_PROCESS_BINDINGS.get(module_id, ()))


def _load_yaml(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise CisError(f"{path.name}: manifest must be a YAML mapping")
    return data


class CisRegistry:
    def __init__(self, modules: dict[str, CisModule], workflows: dict[str, CisWorkflow]):
        self.modules = modules
        self.workflows = workflows

    @classmethod
    def load(cls, sandbox_root: Path) -> "CisRegistry":
        modules: dict[str, CisModule] = {}
        workflows: dict[str, CisWorkflow] = {}
        modules_dir = sandbox_root / "cis" / "modules"
        workflows_dir = sandbox_root / "cis" / "workflows"
        for path in sorted(modules_dir.glob("*.yaml")) if modules_dir.exists() else []:
            try:
                module = CisModule(**_load_yaml(path))
            except ValidationError as exc:
                raise CisError(f"{path.name}: {exc}") from exc
            if module.module_id in modules:
                raise CisError(f"duplicate cis module id '{module.module_id}' ({path.name})")
            modules[module.module_id] = module
        for path in sorted(workflows_dir.glob("*.yaml")) if workflows_dir.exists() else []:
            try:
                workflow = CisWorkflow(**_load_yaml(path))
            except ValidationError as exc:
                raise CisError(f"{path.name}: {exc}") from exc
            if workflow.workflow_id in workflows:
                raise CisError(f"duplicate cis workflow id '{workflow.workflow_id}' ({path.name})")
            workflows[workflow.workflow_id] = workflow
        return cls(modules, workflows)

    def get_module(self, module_id: str) -> CisModule:
        try:
            return self.modules[module_id]
        except KeyError:
            raise CisError(f"unknown cis module '{module_id}'") from None

    def modules_for_fact(self, fact: str) -> list[str]:
        return sorted(
            module.module_id
            for module in self.modules.values()
            if fact in module.public_interface.facts
        )

    def modules_for_rule(self, rule_id: str) -> list[str]:
        return sorted(
            module.module_id
            for module in self.modules.values()
            if rule_id in module.internal_rules or rule_id in module.used_by.rules
        )

    def modules_for_function(self, import_path: str) -> list[str]:
        return sorted(
            module.module_id
            for module in self.modules.values()
            if import_path
            in (
                module.code_bindings.reducers
                + module.code_bindings.fact_resolvers
                + module.code_bindings.evaluator_hooks
            )
        )

    def modules_for_event_type(self, event_type: str) -> list[str]:
        return sorted(
            module.module_id
            for module in self.modules.values()
            if event_type in module.code_bindings.event_types
        )

    def modules_for_metric(self, metric_id: str) -> list[str]:
        return sorted(
            module.module_id
            for module in self.modules.values()
            if metric_id in module.metrics
        )


def _importable(import_path: str) -> str | None:
    """Return an error string if the dotted path cannot be imported."""
    import importlib

    module_path, _, attribute = import_path.rpartition(".")
    if not module_path:
        return f"'{import_path}' is not a dotted import path"
    try:
        module = importlib.import_module(module_path)
    except ImportError as exc:
        return f"cannot import '{module_path}': {exc}"
    if not hasattr(module, attribute):
        return f"'{module_path}' has no attribute '{attribute}'"
    return None


def validate_cis(sandbox_root: Path, compiled_rules: list[CompiledRule]) -> list[str]:
    """Validate CIS manifests against the vocab, corpus, and code bindings.

    Returns human-readable error strings (empty = valid). A sandbox without a
    `cis/` directory is valid — CIS is opt-in per sandbox.
    """
    try:
        registry = CisRegistry.load(sandbox_root)
    except CisError as exc:
        return [str(exc)]

    errors: list[str] = []
    vocab = load_vocab(sandbox_root)
    condition_registry = vocab.get("condition_classes", set())
    consequence_registry = vocab.get("consequence_classes", set())
    kinds = load_condition_kinds(sandbox_root)
    rule_ids = {rule.rule_id for rule in compiled_rules}
    try:
        scenario_ids = declared_scenario_ids(sandbox_root)
    except NabdicoError as exc:
        return [f"scenario manifests: {exc}"]

    def check_condition(prefix: str, label: str, expected_kind: str) -> None:
        if condition_registry and label not in condition_registry:
            errors.append(f"{prefix}: '{label}' is not a registered condition label")
        elif kinds and kinds.get(label) != expected_kind:
            errors.append(
                f"{prefix}: '{label}' has kind '{kinds.get(label)}', expected '{expected_kind}'"
            )

    for module in registry.modules.values():
        prefix = f"cis module {module.module_id}"
        for fact in module.public_interface.facts:
            check_condition(f"{prefix} public fact", fact, "fact")
        for workflow in module.public_interface.workflows:
            if workflow not in registry.workflows:
                errors.append(f"{prefix}: public workflow '{workflow}' has no manifest")
        for fact in module.dependencies.facts:
            check_condition(f"{prefix} dependency fact", fact, "fact")
        for predicate in module.dependencies.predicates:
            check_condition(f"{prefix} dependency predicate", predicate, "predicate")
        for event in module.dependencies.events:
            check_condition(f"{prefix} dependency event", event, "event")
        for dependency in module.dependencies.modules:
            if dependency not in registry.modules:
                errors.append(f"{prefix}: dependency module '{dependency}' is not declared")
        for rule_id in module.internal_rules:
            if rule_id not in rule_ids:
                errors.append(f"{prefix}: internal rule '{rule_id}' is not in the compiled corpus")
        for rule_id in module.used_by.rules:
            if rule_id not in rule_ids:
                errors.append(f"{prefix}: used_by rule '{rule_id}' is not in the compiled corpus")
        for scenario in module.used_by.scenarios:
            if scenario_ids and scenario not in scenario_ids:
                errors.append(f"{prefix}: used_by scenario '{scenario}' does not exist")
        if module.status != "design_only":
            for import_path in (
                module.code_bindings.reducers
                + module.code_bindings.fact_resolvers
                + module.code_bindings.evaluator_hooks
            ):
                problem = _importable(import_path)
                if problem:
                    errors.append(f"{prefix}: code binding {problem}")
            for event_type in module.code_bindings.event_types:
                check_condition(f"{prefix} code binding event_type", event_type, "event")
            if not module.metrics:
                errors.append(f"{prefix}: needs at least one metric (or status: design_only)")

    for workflow in registry.workflows.values():
        for action in workflow.actions:
            if consequence_registry and action not in consequence_registry:
                errors.append(
                    f"cis workflow {workflow.workflow_id}: action '{action}' is not in the "
                    "consequence_classes vocabulary"
                )

    # Rules opting into a CIS consequence must reference a declared workflow.
    for rule in compiled_rules:
        for block_name, block in (rule.consequence or {}).items():
            if not isinstance(block, dict):
                continue
            if block.get("consequence_scope") == "cis":
                workflow = block.get("workflow")
                if workflow not in registry.workflows:
                    errors.append(
                        f"rule {rule.rule_id}: O.{block_name} references cis workflow "
                        f"'{workflow}' which has no manifest"
                    )

    return sorted(errors)
