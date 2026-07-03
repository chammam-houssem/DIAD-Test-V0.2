"""YAML to Rule AST loading."""

from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from nabdico.exceptions import RuleLoadError
from nabdico.frontend.model import RuleAst


def read_yaml(path: Path) -> dict[str, Any]:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        location = f"{path}:{mark.line + 1}:{mark.column + 1}" if mark else str(path)
        raise RuleLoadError(f"{location}: invalid YAML: {exc}") from exc
    if not isinstance(data, dict):
        raise RuleLoadError(f"{path}: expected a YAML mapping at document root")
    return data


def load_rule(path: Path) -> RuleAst:
    data = read_yaml(path)
    try:
        return RuleAst.model_validate(data)
    except ValidationError as exc:
        details = "; ".join(
            f"{'.'.join(str(part) for part in err['loc'])}: {err['msg']}"
            for err in exc.errors()
        )
        raise RuleLoadError(f"{path}: {details}") from exc


def rule_paths(sandbox_root: Path, scenario: str | None = None) -> list[Path]:
    rules_dir = sandbox_root / "rules"
    if scenario is None:
        return sorted(rules_dir.glob("**/*.yaml"))
    scenario_dir = rules_dir / scenario
    if not scenario_dir.is_dir():
        available = sorted(p.name for p in rules_dir.iterdir() if p.is_dir())
        raise RuleLoadError(
            f"unknown scenario '{scenario}'; available scenarios: {', '.join(available)}"
        )
    return sorted(scenario_dir.glob("**/*.yaml"))
