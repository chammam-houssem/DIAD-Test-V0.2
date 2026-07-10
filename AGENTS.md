# Repository Guidelines

## Project Structure & Module Organization

This repository contains the nABDICO orchestrator skill package, the `nabdico/`
compiler, the `diad-sandbox/` rule corpus, and the `map/` mapper. Read
`agent.md` first for the operating model, grammar, rule format, examples, and
open design decisions.

- `templates/` — root-level YAML templates (`rule_regulative.yaml`,
  `rule_constitutive.yaml`, `event_schema.yaml`, `architecture_profile.yaml`).
- `scripts/scaffold.py [target]` — generates a working `diad-sandbox/` (profile,
  vocab, rules, registries, scenarios, architectures, events, evaluation).
- `scripts/validate_rules.py <sandbox>` — compatibility wrapper over
  `nabdico check`.
- `nabdico/` — the compiler package: `frontend/` (load/resolve/typecheck),
  `ir/` (lowering, component graph), `events/` (typed event contract),
  `runtime/` (CIS registry, canonical/observed state, and the Phase 3 passive
  `evaluator`), `compiler.py`, `cli.py`.
- `diad-sandbox/rules/<scenario>/{constitutional,operational}/` — the rule
  corpus, split per scenario (`public_benefits_v0`,
  `simple_identity_activation_v0`, `document_disclosure_v0`). One rule per
  file; `diad-sandbox/scenarios/<id>/scenario.yaml` names each scenario's
  `rule_set`.
- `map/` — the Vite/React mapper (three read-only React Flow viewers plus an
  in-app test-structure selector over `map/src/data/views.json`).
- `tests/` — pytest suite with golden compiled-output files.

## Build, Test, and Development Commands

- `python scripts/scaffold.py diad-sandbox`: create a local sandbox with the
  standard nABDICO directory structure and example files.
- `python -m nabdico.cli check diad-sandbox`: validate all rule YAML files
  (vocabulary membership, provenance, runtime evaluability). Add
  `--scenario <id>` to check one scenario's rule set only.
- `python -m nabdico.cli compile diad-sandbox`: compile the corpus to stable
  IR JSON (`--scenario <id>` scopes to one scenario).
- `python -m nabdico.cli graph diad-sandbox`: emit the global component graph
  JSON (component/event links, link gaps).
- `python -m nabdico.cli evaluate diad-sandbox <trace.jsonl>`: run the Phase 3
  passive evaluator over a typed trace and emit the stable
  `evaluation-report/v0.1` JSON (verdicts, obligations, observed/canonical
  state, divergences, `cis_refs`).
- `python scripts/validate_rules.py diad-sandbox`: legacy wrapper equivalent
  to `nabdico check`.
- `python -m pytest -q`: run the full test suite (compiler, IR/graph,
  scenario scoping, runtime state, evaluator, golden-output diffs).
- `cd map && npm install && npm run regen-data && npm run dev`: regenerate the
  mapper's compiled data (full library — `rules.json`, `graph.json`,
  `views.json`) and start the dev server.

Install `PyYAML`/`pydantic` if validation fails with an import error:
`pip install -e .` from the repo root (see `pyproject.toml`).

## Coding Style & Naming Conventions

Use Python 3 with 4-space indentation, clear function names, and `pathlib.Path`
for filesystem work. Keep scripts runnable from the repository root and avoid
hidden global state beyond constants. YAML keys should stay snake_case, stable,
and aligned with `agent.md` terminology. Rule filenames are descriptive and
grouped by scenario then institutional level, e.g.
`diad-sandbox/rules/public_benefits_v0/operational/PBE-07.yaml`.

## Testing Guidelines

`pytest` is the primary regression check (107 tests as of this writing,
including golden-output diffs, per-scenario compile tests, runtime state, and
evaluator tests). After changing
`nabdico/` core or moving rule files, run `python -m pytest -q` and confirm
`git diff tests/golden/*.json` is empty unless the change is intentionally
semantic. For script changes, also run
`python -m py_compile scripts/scaffold.py scripts/validate_rules.py`. When
adding rule examples, include enough typed event or runtime metadata for
`runtime.evaluation_type` to pass validation.

## Commit & Pull Request Guidelines

Use concise imperative commit messages such as `Add validation for hybrid
rules` or `Clarify rule provenance template`. Pull requests should describe
the change, list validation commands run (`pytest`, `nabdico check`/`compile`,
`npm run regen-data`), and note any intentional changes to the nABDICO
grammar, vocabulary, or open decisions from `agent.md`. Include before/after
snippets when modifying generated YAML structure. Record non-trivial
core/rule/vocab changes in `NABDICO_CHANGES_LOG.md`.

## Agent-Specific Instructions

Respect the open-decision register in `agent.md`; do not silently settle
unresolved grammar or runtime semantics. Prefer copying and updating templates
over retyping large YAML blocks. Keep generated sandbox artifacts separate
from source templates unless the requested change explicitly updates both.
