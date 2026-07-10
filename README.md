# nABDICO Orchestrator — skill package

The operating manual for the AI that runs the DIAD Sandbox using nABDICO. The
orchestrator authors institutional rules, encodes them, compiles them, and
renders them in the mapper. It is **not** a test agent.

## Current state

- **`agent.md`** is the skill/manual (grammar, procedure, rule format, open
  decisions) — read it first.
- **`nabdico/`** is the working compiler **and Phase 3 passive evaluator**:
  YAML → AST → resolve → typecheck → IR → (typed trace → observed/canonical
  state → verdicts), with a CLI (`nabdico check|compile|graph|evaluate`) and
  122 passing tests (`pytest`).
- **`diad-sandbox/`** is the data: a 24-rule corpus split into
  **scenario-scoped rule sets** under `diad-sandbox/rules/<scenario>/` (see
  below), controlled vocabularies, registries, and view manifests.
- **`map/`** is a Vite/React app with three read-only React Flow viewers over
  the compiled rules, plus an in-app **test structure selector** (Full Rule
  Library + one entry per view manifest) — see [`map/README.md`](map/README.md).

## Contents

- **`agent.md`** — the skill. Read this first. Covers the component grammar,
  the sentence → nABDICO transformation procedure, statement-type classification,
  the rule file format, worked examples, folder structure, event/evaluator wiring,
  coding reliability, and the open-decision register.
- **`templates/`** — copy-don't-retype YAML skeletons:
  - `rule_regulative.yaml`, `rule_constitutive.yaml`
  - `event_schema.yaml`, `architecture_profile.yaml`
- **`scripts/`**
  - `scaffold.py [target] [--force]` — generate a working `diad-sandbox/` repo
    with the MVP vocabulary, profile, example rules, and three architecture
    profiles. Non-empty targets are refused unless `--force` is explicit.
- **`nabdico/`** — the compiler package (frontend load/resolve/typecheck, IR
  lowering + component graph, events contract, `runtime/` CIS registry +
  observed/canonical state + the Phase 3 passive evaluator, CLI).
- **`diad-sandbox/`** — the rule corpus, vocab, registries, scenarios, and
  view manifests. See `diad-sandbox/README.md`.
- **`map/`** — the read-only mapper (React + React Flow). See `map/README.md`
  and [`docs/MAPPER_VIEWS.md`](docs/MAPPER_VIEWS.md).
- **`tests/`** — pytest suite + golden compiled-output files.
- **`docs/`** — working docs: mapper views, the INA-mapper comparison and
  extraction notes, and dated repo audits.

## Scenario-scoped rule sets

`diad-sandbox/rules/` is split by scenario, each with its own
constitutional/operational subfolders:

```text
diad-sandbox/rules/
  public_benefits_v0/              (11 rules: 3 constitutional + 8 PBE)
  simple_identity_activation_v0/   (7 rules: 3 constitutional + 4 operational)
  document_disclosure_v0/          (6 rules: 2 constitutional + 4 operational)
```

Each scenario has a validated `diad-sandbox/scenarios/<id>/scenario.yaml`
manifest. The manifest controls its rule set and declared agent roles. Whole
operations use the deduplicated union of declared rule sets and reject unowned
rule directories; scoped operations resolve the manifest before loading rules.
Use `python -m nabdico.cli scenarios list diad-sandbox` to list valid IDs.

## Quick start

```bash
python scripts/scaffold.py diad-sandbox-new
python -m pytest -q
python -m nabdico.cli scenarios list diad-sandbox
python -m nabdico.cli check diad-sandbox --strict
python -m nabdico.cli check diad-sandbox --scenario document_disclosure_v0
python -m nabdico.cli compile diad-sandbox
python -m nabdico.cli graph diad-sandbox
python -m nabdico.cli evaluate diad-sandbox diad-sandbox/events/traces/public_benefits_v0/happy_path.jsonl

cd map && npm install && npm run regen-data && npm run dev
```

## Grounding

Built from the *nABDICO Guide Draft v0.1* and the *Reading the call deeply* deck.
nABDICO is an IG-compatible runtime/evaluation profile (ABDICO + nADICO + IG 2.0),
not a replacement grammar. Several design choices are intentionally open — see
§10 of `agent.md`; respect them, don't silently resolve them.
