# Phase 2 Status

## What now works

- `python3 scripts/validate_rules.py diad-sandbox` still passes and validates the
  three seeded rules.
- `python3 -m nabdico.cli inspect diad-sandbox` loads all rules and prints a
  static summary.
- `python3 -m nabdico.cli inspect diad-sandbox --json` emits parseable JSON.
- `python3 -m pytest` runs and exercises rule validation and inspection tests.
- `make validate-rules` and `make test` are configured to invoke Python-based
  validation and pytest.

## What is still not implemented

- No event replay evaluator exists yet.
- No behavioral event execution semantics are present.
- No Docker, Postgres, OPA, FastAPI, live agents, or CI were added.
- Registries and seed state remain mostly stubbed.
- There are no real event traces or replay semantics yet.

## Notes

- The current tests validate rule structure and rule inspection only.
- The CLI and package are inspection/static-summary tools, not an evaluator.

## Next safe step for Phase 3

Add typed event fixtures plus a minimal replay evaluator interface that can
read rules, ingest event fixtures, and produce deterministic verdict summaries
without changing the current rule validation or inspection layer.
