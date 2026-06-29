# Repository Guidelines

## Project Structure & Module Organization

This repository contains the nABDICO orchestrator skill package and companion Python utilities. Read `agent.md` first for the operating model, grammar, rule format, examples, and open design decisions. The root YAML files (`rule_regulative.yaml`, `rule_constitutive.yaml`, `event_schema.yaml`, `architecture_profile.yaml`) are templates and reference profiles. `scaffold.py` generates a working DIAD Sandbox, including `profile/`, `vocab/`, `rules/`, `registries/`, `scenarios/`, `architectures/`, `events/`, and `evaluation/`. `validate_rules.py` validates generated sandbox rule files against vocabulary and runtime invariants.

## Build, Test, and Development Commands

- `python scaffold.py diad-sandbox`: create a local sandbox with the standard nABDICO directory structure and example files.
- `python validate_rules.py diad-sandbox`: check rule YAML files under `diad-sandbox/rules/` for required fields, vocabulary membership, provenance, and runtime evaluability.
- `python -m py_compile scaffold.py validate_rules.py`: perform a quick syntax check before submitting Python changes.

Install `PyYAML` if validation fails with an import error: `pip install pyyaml`.

## Coding Style & Naming Conventions

Use Python 3 with 4-space indentation, clear function names, and `pathlib.Path` for filesystem work. Keep scripts runnable from the repository root and avoid hidden global state beyond constants. YAML keys should stay snake_case, stable, and aligned with `agent.md` terminology. Rule filenames should be descriptive and grouped by institutional level in generated sandboxes, for example `rules/operational/identity_verification.yaml`.

## Testing Guidelines

There is no formal test suite yet. Treat validation as the primary regression check: scaffold a fresh sandbox, then run `validate_rules.py` against it. For script changes, also run `python -m py_compile scaffold.py validate_rules.py`. When adding rule examples, include enough typed event or runtime metadata for `runtime.evaluation_type` to pass validation.

## Commit & Pull Request Guidelines

No Git history is available in this checkout, so use concise imperative commit messages such as `Add validation for hybrid rules` or `Clarify rule provenance template`. Pull requests should describe the change, list validation commands run, and note any intentional changes to the nABDICO grammar, vocabulary, or open decisions from `agent.md`. Include before/after snippets when modifying generated YAML structure.

## Agent-Specific Instructions

Respect the open-decision register in `agent.md`; do not silently settle unresolved grammar or runtime semantics. Prefer copying and updating templates over retyping large YAML blocks. Keep generated sandbox artifacts separate from source templates unless the requested change explicitly updates both.
