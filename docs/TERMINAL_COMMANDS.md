# Terminal Commands for Windows PowerShell in Cursor

All commands assume the repository root is:

```text
C:\Users\oussema\Documents\GitHub\DAy 8
```

Use `python`, not `python3`.

## Start and confirm the environment

```powershell
Get-Location
git status
python --version
python -m pip --version
python -m pytest --version
python -m nabdico.cli -h
```

These commands do not modify repository source. Success means the location is the repository root, Git reports the expected working tree, Python is 3.11 or newer, and the CLI lists `scenarios`, `check`, `compile`, `graph`, and `evaluate`.

If Python dependencies are missing:

```powershell
python -m pip install -e ".[test]"
```

This changes the active Python environment by installing the project and test dependencies. It does not change rule semantics.

## Workflow A: check repository health

```powershell
python -m nabdico.cli check diad-sandbox --strict
```

- Purpose: validate every discovered rule, global registries, link gaps, and CIS manifests.
- Changes files: no.
- Output: terminal report only.
- Current success: `24 rules checked, 0 failures, 0 link gaps`.
- The 24 files are the deduplicated union of rule sets owned by validated manifests.
- Common failure: an unowned rule directory or duplicate `rule_id` now fails explicitly.

## Workflow B: list available declared scenarios

```powershell
python -m nabdico.cli scenarios list diad-sandbox
```

- Purpose: list validated scenario manifests.
- Changes files: no.
- Output: three names: document disclosure, public benefits, and simple identity activation.
- Legacy names `constitutional` and `operational` are rejected as scenarios.

## Workflow C: validate one scenario

```powershell
python -m nabdico.cli check diad-sandbox `
  --scenario document_disclosure_v0 `
  --strict
```

- Purpose: validate the selected rule folder and link graph.
- Changes files: no.
- Current success: 6 rules, 0 failures, 0 link gaps.
- The selector is a manifest ID; its `rule_set` controls physical rule loading.
- Scope caveat: global registries and all CIS manifests are still validated.

Identity example:

```powershell
python -m nabdico.cli check diad-sandbox `
  --scenario simple_identity_activation_v0 `
  --strict
```

## Workflow D: compile one scenario to a deterministic artifact

The CLI has no `--output` option. On Windows PowerShell 5.1, avoid `>` because it writes UTF-16. Use this UTF-8/no-BOM pattern:

```powershell
New-Item -ItemType Directory -Force `
  .\build\document_disclosure_v0 | Out-Null

$compiledJson = python -m nabdico.cli compile diad-sandbox `
  --scenario document_disclosure_v0
if ($LASTEXITCODE -ne 0) { throw 'Scenario compilation failed.' }

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$compiledPath = Join-Path (Get-Location) `
  'build\document_disclosure_v0\compiled_rules.json'
[System.IO.File]::WriteAllText(
  $compiledPath,
  (($compiledJson -join "`n") + "`n"),
  $utf8NoBom
)
```

- Purpose: compile 6 disclosure rules into stable IR JSON.
- Changes files: creates `build\document_disclosure_v0\compiled_rules.json`.
- Success: valid JSON containing 6 records.
- Common failure: unknown vocabulary, invalid manifest, or missing declared rule set.

For simple identity, substitute `simple_identity_activation_v0` in the selector and output path. It produces 7 records.

## Workflow E: generate one scenario graph

```powershell
New-Item -ItemType Directory -Force `
  .\build\document_disclosure_v0 | Out-Null

$graphJson = python -m nabdico.cli graph diad-sandbox `
  --scenario document_disclosure_v0
if ($LASTEXITCODE -ne 0) { throw 'Scenario graph generation failed.' }

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$graphPath = Join-Path (Get-Location) `
  'build\document_disclosure_v0\graph.json'
[System.IO.File]::WriteAllText(
  $graphPath,
  (($graphJson -join "`n") + "`n"),
  $utf8NoBom
)
```

- Purpose: create a `component-graph/v0.1` JSON artifact.
- Changes files: creates `build\document_disclosure_v0\graph.json`.
- Current success: 56 nodes, 29 edges, 0 gaps.
- Common failure: a compile error occurs before graph construction.
- Limitation: the current mapper cannot directly open this arbitrary graph file.

## Workflow F: open the map locally

Use the committed 24-rule mapper snapshot for now:

```powershell
Set-Location .\map
npm run dev -- --host 127.0.0.1 --port 5173
```

Open:

```text
http://127.0.0.1:5173/
```

- Purpose: start the existing Vite frontend.
- Changes files: no source changes; Vite may create local cache data.
- Success: terminal prints `ready` and the browser shows `DIAD Rule Map`.
- Common failure: missing Node dependencies. Run `npm install` once inside `map`.
- Node required: yes for the dev server.
- Two terminals: one terminal remains occupied by Vite; use a second for compiler/evaluator commands.

Stop the server with `Ctrl+C`.

`npm run regen-data` is safe: the manifest-owned whole corpus has 24 unique rules.

Optional verified production build:

```powershell
Set-Location .\map
npm run build
```

This writes a static bundle to `map\dist\index.html` and `map\dist\assets\`. The audit build succeeded. The `dist` directory is Git-ignored.

## Workflow G: evaluate a stored trace without agents

From the repository root:

```powershell
python -m nabdico.cli evaluate diad-sandbox `
  diad-sandbox/events/traces/public_benefits_v0/happy_path.jsonl
```

- Purpose: replay a deterministic trace through the passive evaluator.
- Changes files: no; report is printed to stdout.
- Input sidecar: `happy_path.header.yaml` must be beside the JSONL file.
- Output: `evaluation-report/v0.1` JSON with events, rule verdicts, obligations, state, divergences, hashes, and summary rates.
- Current verified result: 8 valid events; 0 invalid, 0 not-evaluable, 0 residual, 0 divergences, and all obligations satisfied.
- Common failure: missing header, unknown registry ID, or vocabulary mismatch.

To save the report as UTF-8:

```powershell
New-Item -ItemType Directory -Force .\build\runs | Out-Null

$reportJson = python -m nabdico.cli evaluate diad-sandbox `
  diad-sandbox/events/traces/public_benefits_v0/happy_path.jsonl
if ($LASTEXITCODE -ne 0) { throw 'Trace evaluation failed.' }

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$reportPath = Join-Path (Get-Location) 'build\runs\pbe-happy-001.json'
[System.IO.File]::WriteAllText(
  $reportPath,
  (($reportJson -join "`n") + "`n"),
  $utf8NoBom
)
```

## Workflow H: run focused subsystem tests

Currently green focused suites:

```powershell
python -m pytest tests/test_compiler_gates.py -q
python -m pytest tests/test_cis_registry.py -q
python -m pytest tests/test_component_graph.py -q
python -m pytest tests/test_condition_types.py -q
python -m pytest tests/test_evaluator.py -q
python -m pytest tests/test_state.py -q
python -m pytest tests/test_events.py -q
```

- Purpose: development regression checks for one subsystem.
- Changes files: no source changes; pytest may create ignored cache/temp files.
- Success: the selected suite reports all passing.
- Common failure: scaffold-overwritten vocabulary causes many cascading setup errors.

Scenario tests:

```powershell
python -m pytest tests/test_scenarios.py -q
```

Current expected result is all passing, including manifest validation and legacy-name rejection.

## Workflow I: run the full development test suite

```powershell
python -m pytest -q
```

- Purpose: regression-test compiler, graph, CIS, events, state, evaluator, compatibility commands, and goldens.
- Changes files: no source changes.
- Current result: 122 pass, 0 fail.
- This is not a DIAD experiment. It is a software maintenance check.

## Workflow J: scaffold a new sandbox safely

Never scaffold over the populated `diad-sandbox`. Use a new target:

```powershell
python scripts/scaffold.py diad-sandbox-new
python -m nabdico.cli check diad-sandbox-new --strict
```

- Purpose: create a minimal public-benefits authoring sandbox.
- Changes files: creates the named target. A non-empty target is refused unless
  `--force` is passed explicitly.
- Verified fresh result: 12 directories, 32 seed files, 11 valid rules, 0 link gaps.
- It does not create the full current multi-scenario/CIS/trace repository.
- Common failure: using an existing target without choosing a new path or `--force`.

Before using a new scaffold as a real scenario package, add/review:

- provenance and vocabulary;
- scenario manifest and rule folder;
- registries and seed state;
- CIS dependencies;
- typed trace/header fixtures;
- strict check and focused tests.

## Five commands to use most often now

```powershell
python -m nabdico.cli check diad-sandbox --strict
python -m nabdico.cli check diad-sandbox --scenario public_benefits_v0 --strict
python -m nabdico.cli compile diad-sandbox --scenario public_benefits_v0
python -m nabdico.cli graph diad-sandbox --scenario public_benefits_v0
python -m nabdico.cli evaluate diad-sandbox diad-sandbox/events/traces/public_benefits_v0/happy_path.jsonl
```
