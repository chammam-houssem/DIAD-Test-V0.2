# DIAD Repository User Guide

This guide is for policy and institutional researchers. It explains what the repository can do today, the order in which to use it, and where its current boundaries are.

## What this repository is

DIAD treats an institution as rules, typed events, and state transitions that can be inspected and evaluated deterministically. nABDICO is the structured rule representation and compiler profile. The repository currently supports this practical loop:

```text
define terms -> author rules -> validate -> compile -> inspect a graph
-> replay a stored event trace -> read institutional verdicts and state divergence
```

You do not need a real LLM agent to test this institutional layer.

## The major parts

| Part | What it does | Authoritative location | Status |
| --- | --- | --- | --- |
| Operating model | Defines nABDICO grammar, authoring procedure, and open decisions | `agent.md` | Authoritative |
| Vocabulary | Defines allowed roles, actors, actions, objects, conditions, and consequences | `diad-sandbox/vocab/` | Authoritative and global |
| Rules | Encodes institutional statements as YAML | `diad-sandbox/rules/<scenario>/` | Current scenario corpus |
| Scenarios | Controls named research/test rule sets | `diad-sandbox/scenarios/` | Typed and validated before scoped operations |
| Compiler | Checks and lowers YAML into stable JSON | `nabdico/` | Working |
| CIS | Declares reusable institutional facts and workflows | `diad-sandbox/cis/`, `nabdico/runtime/cis.py` | Registry works; no separate execution engine |
| Graph | Describes rule/component dependencies | `nabdico/ir/graph.py` | Working |
| Traces | Stores deterministic typed events and headers | `diad-sandbox/events/traces/` | Public-benefits fixtures only |
| Evaluator | Matches events to rules and emits verdicts | `nabdico/runtime/evaluator.py` | Working passive evaluator |
| State | Separates technical effects from institutional force | `nabdico/runtime/state.py` | Working prospective model |
| Mapper | Displays rules and dependencies in a browser | `map/` | Working read-only Vite app |
| Tests | Protects compiler/runtime contracts | `tests/` | 122 pass |
| Historical rules | Preserves three pre-reorganization copies | `examples/legacy/root_rules/` | Outside all compiler scans |

## The order to use the repository

1. Start from a policy or institutional statement with provenance.
2. Decide which terms already exist in `diad-sandbox/vocab/`.
3. Propose and review missing terms before placing them in rules.
4. Copy a root template from `templates/`; do not invent the YAML shape from memory.
5. Put each rule under one scenario folder.
6. Run a scenario check, then the whole repository strict check.
7. Compile the scenario and inspect its graph.
8. Use a stored typed trace to evaluate runtime behavior.
9. Use the mapper for structural inspection; do not confuse it with trace evaluation.

## What vocabulary does

Vocabulary is foundational, not optional metadata. It prevents spelling drift and provides stable identities for rule compilation, graph nodes, registry entries, event fields, and evaluator condition dispatch. A missing term should fail loudly.

The current repository uses one global vocabulary for all domains. This works for three small fixtures but will not scale cleanly to many policy domains. The architecture audit recommends core, domain, scenario-local, and CIS-imported vocabulary layers. That redesign has not been implemented.

## What scenarios mean today

There are three declared scenarios:

- `public_benefits_v0`: 11-rule compiler and runtime regression fixture.
- `simple_identity_activation_v0`: 7-rule CIS/compiler/mapper demonstration.
- `document_disclosure_v0`: 6-rule compiler/mapper demonstration.

Important: `--scenario` resolves and validates `scenario.yaml`, then loads its
declared `rule_set`. Full CIS/vocabulary dependency imports are intentionally
deferred to the later experimental-manifest redesign.

Three legacy copies are archived under `examples/legacy/root_rules/`. They are
outside the sandbox and cannot enter validation, compilation, graphs, CIS, or
mapper data. Whole-sandbox compilation returns exactly 24 unique rules.

## What deterministic evaluation gives you

The evaluator can return:

- governing and near-miss rules;
- valid, invalid, not-evaluable, or residual-unclassified event status;
- failed nABDICO dimensions and conditions;
- unresolved conditions;
- CIS module references for relevant failures;
- three reviewed public-benefits obligation checks;
- observed state;
- canonical state;
- divergence records and state hashes;
- generic invalid/not-evaluable summary rates.

It does not yet execute active-enforcement or shadow architectures, calculate every named rule metric, evaluate general temporal `n`, or support real-agent/OTel/MCP/A2A ingestion.

The stored `happy_path.jsonl` and repaired seed directly produce eight valid
events, no invalid/not-evaluable/residual events, no divergences, and satisfied
obligations. A dedicated temporary empty seed preserves unresolved-condition tests.

## The map

The map is a read-only React/Vite frontend. It has three structural views and a test-structure selector. It is not a runtime trace map, and it has no backend API.

The committed map snapshot and live manifest-owned compiler both contain the
same 24 unique scenario rules. Regeneration is safe and retains all three views.

To view the committed map now:

```powershell
Set-Location map
npm run dev -- --host 127.0.0.1 --port 5173
```

Open `http://127.0.0.1:5173/`. This was verified during the audit.

## Current boundaries

1. Scenario manifests validate identity, rule-set ownership, and agent roles;
   future experiment imports and research-design fields remain open work.
2. Architecture YAML files do not yet affect evaluator behavior.
3. Vocabulary remains global rather than imported per scenario or CIS module.
4. Mapper data is structural and generated from the canonical 24-rule union;
   it does not visualize runtime traces.

## What not to do

- Do not run `python scripts/scaffold.py diad-sandbox` on the populated sandbox.
- Do not weaken vocabulary validation to hide missing terms.
- Do not regenerate compiled-rule or graph goldens without explaining an
  intentional semantic change.
- Do not present `simple_identity_activation_v0` or `document_disclosure_v0` as completed experiments.
- Do not interpret the architecture label in an evaluation report as proof that an architecture was executed.
- Do not move archived root rules back under `diad-sandbox/rules/`.

## Safe mental model

Use these distinctions:

- Repository integrity check: validate every rule, registry, link, and CIS manifest.
- Scenario compile: produce one selected rule set's IR.
- Scenario graph: produce one selected rule set's dependency JSON.
- Scenario evaluation: replay one header-bound trace against one rule folder.
- Mapper: inspect structural dependencies from generated/committed JSON.
- Experiment: a future package with hypotheses, population, architecture treatment, traces, metrics, and comparison design. The current fixtures are not yet that package.

For exact commands, see `docs/TERMINAL_COMMANDS.md`. For scenario semantics, see `docs/SCENARIO_OPERATIONS_GUIDE.md`. For evidence and line citations, see `docs/REPOSITORY_ARCHITECTURE_AUDIT.md`.
