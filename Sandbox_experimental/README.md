# Sandbox Experimental

Consolidated archive of the earlier DIAD / nABDICO experimental sandbox components, separated from the minimal demo workflow while keeping them runnable against the shared root `nabdico/` package.

## Contents

- `map/` — Read-only Vite / React Flow rule mapper (3 viewers + client-side view selector).
- `diad-sandbox/` — Full multi-scenario experimental rule corpus (4 scenarios, 30 rules, 8 CIS module manifests, architecture profiles, views, traces).
- `scripts/` — `scaffold.py` sandbox generator.
- `templates/` — Authoring YAML rule, event, and architecture templates.
- `examples/` — Archived legacy pre-reorganization root rules (`examples/legacy/root_rules/`).
- `tests/` — Full pytest regression suite (122 tests) and golden compiled outputs for the experimental corpus.

## Running from the repository root

```bash
# Run the experimental regression suite
python -m pytest -q

# Check / compile / graph / evaluate against the experimental sandbox
python -m nabdico.cli check Sandbox_experimental/diad-sandbox --strict
python -m nabdico.cli scenarios list Sandbox_experimental/diad-sandbox
python -m nabdico.cli compile Sandbox_experimental/diad-sandbox
python -m nabdico.cli evaluate Sandbox_experimental/diad-sandbox Sandbox_experimental/diad-sandbox/events/traces/public_benefits_v0/happy_path.jsonl

# Regenerate mapper data and start the React Flow mapper
cd Sandbox_experimental/map && npm install && npm run regen-data && npm run dev
```
