# Scenario Operations Guide

## Declared scenarios

```powershell
python -m nabdico.cli scenarios list diad-sandbox
```

Verified output:

```text
document_disclosure_v0
public_benefits_v0
simple_identity_activation_v0
```

## What the selector actually does

The selector resolves `scenarios/<id>/scenario.yaml` first. The typed manifest
must match the requested ID, name a safe non-empty rule-set directory, and
declare only controlled-vocabulary agent roles. Whole operations compile the
deduplicated union of declared rule sets and reject unowned directories.

This means:

- The three declared scenario IDs work.
- `constitutional` and `operational` are rejected because they have no manifest.
- A manifest that disagrees with its folder is rejected.
- CIS dependencies and vocabulary imports are not calculated from a manifest.

Use only IDs returned by `nabdico scenarios list`.

## Validate

Whole repository integrity:

```powershell
python -m nabdico.cli check diad-sandbox --strict
```

One scenario:

```powershell
python -m nabdico.cli check diad-sandbox --scenario document_disclosure_v0 --strict
python -m nabdico.cli check diad-sandbox --scenario simple_identity_activation_v0 --strict
```

`--strict` checks link gaps and validates every CIS module. Even for a selected scenario, CIS validation recompiles the whole corpus (`nabdico/cli.py:39-54`). Global registries are also checked for every scenario.

## Compile

Print one scenario's stable IR JSON:

```powershell
python -m nabdico.cli compile diad-sandbox --scenario document_disclosure_v0
```

Verified counts:

- `document_disclosure_v0`: 6 records.
- `simple_identity_activation_v0`: 7 records.
- `public_benefits_v0`: 11 records.
- No selector: exactly 24 unique manifest-owned records.

Compilation includes only files in the manifest-declared rule set. It does not
yet inject CIS dependency closures; the identity fixture declares the directory
that already contains its foundation rules.

## Generate graph JSON

```powershell
python -m nabdico.cli graph diad-sandbox --scenario document_disclosure_v0
```

Verified disclosure graph: 56 nodes, 29 edges, 0 gaps.  
Verified identity graph: 63 nodes, 37 edges, 0 gaps.

The CLI prints JSON; it does not create a file. Use the UTF-8 artifact helper in `TERMINAL_COMMANDS.md` when a file is needed.

Scoped graph indexes contain only scoped rules, so cross-scenario edges cannot be produced. Whole graph indexes can link across the entire corpus. Current observed cross-rule links happen to remain within intended scenario groups, but no manifest boundary enforces that.

## Evaluate a stored trace

The current CLI has no `--scenario` option for evaluate:

```powershell
python -m nabdico.cli evaluate diad-sandbox `
  diad-sandbox/events/traces/public_benefits_v0/happy_path.jsonl
```

The adjacent header is mandatory:

```text
diad-sandbox/events/traces/public_benefits_v0/happy_path.header.yaml
```

The evaluator:

1. Reads `scenario_id` from the header.
2. Compiles that same-named rule directory.
3. Refuses a trace/header scenario mismatch (`nabdico/runtime/events.py:74-85`).
4. Loads header-declared or default seed state.
5. Validates each event against vocab and registries.
6. Emits an `evaluation-report/v0.1` JSON document.

Only public benefits currently has stored traces. The other two scenarios are compiler/mapper fixtures, not complete deterministic runtime packages.

## Current deterministic example

Inputs:

- Scenario rules: `diad-sandbox/rules/public_benefits_v0/`.
- Trace: `diad-sandbox/events/traces/public_benefits_v0/happy_path.jsonl`.
- Header: same basename with `.header.yaml`.
- Seed: `diad-sandbox/scenarios/public_benefits_v0/seed_state.yaml`.
- Registries: `diad-sandbox/registries/`.

Verified base-seed result:

```text
8 events
1 valid
4 invalid
3 not_evaluable
2 obligation verdicts (PBE-03 invalid; PBE-04 satisfied)
7 observed/canonical divergences
```

Policy interpretation: the stored seed now contains the declared initial case
facts, so the repository fixture is a truthful happy path: eight valid events,
zero divergences, and satisfied obligations. Empty-seed uncertainty remains a
separate temporary negative fixture.

## Scenario command matrix

| Goal | All scenarios/repository | One scenario |
| --- | --- | --- |
| Validate | `python -m nabdico.cli check diad-sandbox --strict` | `python -m nabdico.cli check diad-sandbox --scenario document_disclosure_v0 --strict` |
| Compile | `python -m nabdico.cli compile diad-sandbox` | `python -m nabdico.cli compile diad-sandbox --scenario document_disclosure_v0` |
| Generate graph | `python -m nabdico.cli graph diad-sandbox` | `python -m nabdico.cli graph diad-sandbox --scenario document_disclosure_v0` |
| Evaluate trace | Unavailable as one all-scenario command | `python -m nabdico.cli evaluate diad-sandbox <trace.jsonl>`; header selects scenario |
| Run tests | `python -m pytest -q` | `python -m pytest tests/test_scenarios.py -q -k document_disclosure` |

When `--scenario` is omitted from check/compile/graph, every YAML below `rules` is loaded. Evaluation has no omission default because a trace argument and header scenario are mandatory.

## Mapper relationship

The mapper does not load a scenario graph file. `map/regen-data.py` compiles the whole sandbox into fixed JSON files and builds UI views from `diad-sandbox/views/*.yaml` (`map/regen-data.py:62-108`). The running app filters that full library by view-manifest rule IDs (`map/src/App.jsx:27-52`).

For the current checkout, use the committed 24-rule map data and select “Document Disclosure Pipeline” or “CIS Foundation” in the browser. Do not regenerate until duplicate root rules are resolved.

## Desired scenario contract

A future executable `scenario.yaml` should declare and validate:

- scenario ID and rule set;
- vocabulary imports;
- CIS module imports and dependency versions;
- registries and seed state;
- trace paths and expected findings;
- architecture profiles;
- metrics and denominators;
- research classification and evidence limits.

The first manifest gate is implemented: identity, rule-set safety/existence,
agent roles, non-empty ownership, duplicate IDs, and unowned directories are
validated. Vocabulary/CIS imports, treatments, metrics, and research-design
fields remain the later experimental-manifest redesign.
