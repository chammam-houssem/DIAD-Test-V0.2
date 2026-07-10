"""YAML to Rule AST loading."""

from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from nabdico.exceptions import RuleLoadError
from nabdico.frontend.model import RuleAst
from nabdico.frontend.scenarios import scenario_rule_paths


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
    return scenario_rule_paths(sandbox_root, scenario)
