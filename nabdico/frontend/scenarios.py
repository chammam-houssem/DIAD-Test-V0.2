"""Typed scenario manifests and manifest-controlled rule discovery."""

from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from nabdico.exceptions import RuleLoadError
from nabdico.frontend.resolve import load_vocab


class ScenarioManifest(BaseModel):
    """The minimal scenario contract; later experiment fields remain allowed."""

    model_config = ConfigDict(extra="allow")

    scenario_id: str = Field(min_length=1)
    description: str = Field(min_length=1)
    public_agents: list[str]
    external_agents: list[str]
    rule_set: str = Field(min_length=1)


def _manifest_path(sandbox_root: Path, scenario_id: str) -> Path:
    return sandbox_root / "scenarios" / scenario_id / "scenario.yaml"


def _safe_directory_name(value: str) -> bool:
    return bool(value) and value not in {".", ".."} and Path(value).name == value and not any(
        separator in value for separator in ("/", "\\")
    )


def load_scenario_manifest(sandbox_root: Path, scenario_id: str) -> ScenarioManifest:
    """Load and validate one named manifest, including its rule-set binding."""
    path = _manifest_path(sandbox_root, scenario_id)
    if not path.is_file():
        available = sorted(
            candidate.parent.name
            for candidate in (sandbox_root / "scenarios").glob("*/scenario.yaml")
        )
        suffix = f"; available scenarios: {', '.join(available)}" if available else ""
        raise RuleLoadError(f"unknown scenario '{scenario_id}': manifest does not exist{suffix}")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise RuleLoadError(f"{path}: invalid YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise RuleLoadError(f"{path}: expected a YAML mapping at document root")
    try:
        manifest = ScenarioManifest.model_validate(data)
    except ValidationError as exc:
        details = "; ".join(
            f"{'.'.join(str(part) for part in error['loc'])}: {error['msg']}"
            for error in exc.errors()
        )
        raise RuleLoadError(f"{path}: {details}") from exc
    if manifest.scenario_id != scenario_id:
        raise RuleLoadError(
            f"{path}: scenario_id '{manifest.scenario_id}' does not match requested "
            f"scenario '{scenario_id}'"
        )
    if not _safe_directory_name(manifest.rule_set):
        raise RuleLoadError(
            f"{path}: rule_set '{manifest.rule_set}' must be a safe relative directory name"
        )
    rule_dir = sandbox_root / "rules" / manifest.rule_set
    if not rule_dir.is_dir():
        raise RuleLoadError(f"{path}: rule_set directory does not exist: {rule_dir}")
    if not any(rule_dir.glob("**/*.yaml")):
        raise RuleLoadError(f"{path}: rule_set '{manifest.rule_set}' contains no rule YAML files")

    actor_roles = load_vocab(sandbox_root).get("actor_roles", set())
    for role in manifest.public_agents + manifest.external_agents:
        if role not in actor_roles:
            raise RuleLoadError(
                f"{path}: declared agent role '{role}' is not in the controlled vocabulary"
            )
    return manifest


def list_scenario_manifests(sandbox_root: Path) -> list[ScenarioManifest]:
    scenarios_dir = sandbox_root / "scenarios"
    candidates = sorted(path.parent.name for path in scenarios_dir.glob("*/scenario.yaml"))
    return [load_scenario_manifest(sandbox_root, scenario_id) for scenario_id in candidates]


def declared_scenario_ids(sandbox_root: Path) -> set[str]:
    return {manifest.scenario_id for manifest in list_scenario_manifests(sandbox_root)}


def scenario_rule_paths(sandbox_root: Path, scenario: str | None = None) -> list[Path]:
    """Resolve scoped rules or the deduplicated union of all declared rule sets."""
    if scenario is not None:
        manifest = load_scenario_manifest(sandbox_root, scenario)
        return sorted((sandbox_root / "rules" / manifest.rule_set).glob("**/*.yaml"))

    manifests = list_scenario_manifests(sandbox_root)
    declared_sets = {manifest.rule_set for manifest in manifests}
    rules_dir = sandbox_root / "rules"
    physical_dirs = {path.name for path in rules_dir.iterdir() if path.is_dir()}
    unowned_dirs = sorted(physical_dirs - declared_sets)
    unowned_files = sorted(path.name for path in rules_dir.glob("*.yaml"))
    if unowned_dirs or unowned_files:
        details = []
        if unowned_dirs:
            details.append(f"directories: {', '.join(unowned_dirs)}")
        if unowned_files:
            details.append(f"files: {', '.join(unowned_files)}")
        raise RuleLoadError(f"unowned top-level rule content ({'; '.join(details)})")

    paths: dict[Path, Path] = {}
    for manifest in manifests:
        for path in (rules_dir / manifest.rule_set).glob("**/*.yaml"):
            paths[path.resolve()] = path
    return sorted(paths.values())
