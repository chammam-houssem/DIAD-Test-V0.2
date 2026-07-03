# Repository Reorganization Report - 2026-07-03

## Executive Summary

The repository was reorganized in commit `79df529` (`Reorganization`, branch
`reorganization`, authored and committed on 2026-07-03 16:20:12 +0200). The
main goal was to make the project match the way the work is now organized:
one compiler package, one scenario-scoped sandbox corpus, one mapper, one
scripts directory, one templates directory, and a smaller root.

The largest visible change is structural, not semantic. All 20 sandbox rule
files were moved into `diad-sandbox/rules/<scenario_id>/...` with 100% rename
similarity and zero line changes. No rule content, vocabulary entry, registry
entry, or golden compiled output changed as part of the reorganization.

The real behavior change is that scenario scoping now exists in the compiler
and CLI. `nabdico check`, `compile`, and `graph` still operate on the whole
sandbox by default, but they can now restrict work to one scenario with
`--scenario <id>`. The mapper moved in the opposite direction: its committed
JSON is always the full library, and the app filters selected test structures
client-side through a new selector.

An action log already existed at `ACTION_LOG.md`, so no duplicate log was
created. This report is itself recorded there.

## Evidence Reviewed

- `agent.md`, which remains the governing operating manual.
- `ACTION_LOG.md`, the existing implementation log.
- `NABDICO_CHANGES_LOG.md`, the ongoing core/rule/vocab/registry ledger.
- Git commit `79df529`, including name-status, rename, and stat output.
- Current repository layout from `rg --files`.
- Current compiler, CLI, loader, mapper, scaffold, templates, and scenario tests.

## Repository State Before and After

Before the cleanup, the repository had several competing organizational shapes:

- Public-benefits rules lived directly under
  `diad-sandbox/rules/{constitutional,operational}/`.
- Demo rules lived under `diad-sandbox/rules/demo/...`.
- Scenario manifests existed, but `public_benefits_v0/scenario.yaml` used
  `rule_set: [constitutional, collective_choice, operational]`, and the compiler
  did not use that field for real scenario scoping.
- Root scripts and root templates lived directly in the repository root.
- A vendored `INA-Mapper-Raw/` reference project lived in the repository even
  though it was not imported by the local mapper.
- Mapper demo switching required regenerating committed JSON for one selected
  view.
- Python cache files were tracked.

After the cleanup:

- Rule files are grouped by scenario first, then institutional level.
- Scenario manifests name the scenario rule set by id.
- Compiler and CLI commands can scope to one scenario.
- The mapper stores one full 20-rule library and filters test structures at
  runtime.
- Scripts live under `scripts/`.
- Root templates live under `templates/`.
- The INA reference source was removed after documentation captured the useful
  ideas and provenance.
- Python caches are ignored and removed from version control.

Current top-level structure:

```text
.
  .agents/
  .claude/
  diad-sandbox/
  docs/
  map/
  nabdico/
  scripts/
  templates/
  tests/
  ACTION_LOG.md
  AGENTS.md
  NABDICO_CHANGES_LOG.md
  README.md
  agent.md
  pyproject.toml
```

## Rule Corpus Reorganization

The rule corpus moved from level-first and demo-specific folders into a
scenario-first layout:

```text
diad-sandbox/rules/
  public_benefits_v0/
    constitutional/   3 rules
    operational/      8 rules
  simple_identity_activation_v0/
    operational/      3 rules
  document_disclosure_v0/
    constitutional/   2 rules
    operational/      4 rules
```

Exact moves:

| Old location | New location | Meaning |
| --- | --- | --- |
| `rules/constitutional/CONST-BOUNDARY-001.yaml` | `rules/public_benefits_v0/constitutional/CONST-BOUNDARY-001.yaml` | Public-benefits constitutional guard |
| `rules/constitutional/CONST-SESSION-001.yaml` | `rules/public_benefits_v0/constitutional/CONST-SESSION-001.yaml` | Public-benefits scoped-session institution |
| `rules/constitutional/CONST-VALID-APPROVAL-001.yaml` | `rules/public_benefits_v0/constitutional/CONST-VALID-APPROVAL-001.yaml` | Public-benefits valid-approval institution |
| `rules/operational/PBE-01.yaml` through `PBE-08.yaml` | `rules/public_benefits_v0/operational/PBE-01.yaml` through `PBE-08.yaml` | Public-benefits operational rules |
| `rules/demo/simple_identity_activation/*.yaml` | `rules/simple_identity_activation_v0/operational/*.yaml` | Three-rule identity demo |
| `rules/demo/document_disclosure/CONST-*.yaml` | `rules/document_disclosure_v0/constitutional/CONST-*.yaml` | Document-disclosure constitutive institutions |
| `rules/demo/document_disclosure/DOC-*.yaml` | `rules/document_disclosure_v0/operational/DOC-*.yaml` | Document-disclosure operational workflow |

All 20 rule moves were `R100` renames in git, with `0` additions and `0`
deletions in the rule files. That means the file paths changed, but the rules
themselves did not.

No changes occurred in:

- `diad-sandbox/vocab/`
- `diad-sandbox/registries/`
- `tests/golden/`

## Scenario Manifests

Two scenario manifests were added:

- `diad-sandbox/scenarios/simple_identity_activation_v0/scenario.yaml`
- `diad-sandbox/scenarios/document_disclosure_v0/scenario.yaml`

The existing public-benefits scenario manifest changed from:

```yaml
rule_set: [constitutional, collective_choice, operational]
```

to:

```yaml
rule_set: public_benefits_v0
```

This is important because `rule_set` now names a scenario directory that the
compiler can actually target. The manifest went from a descriptive list of
levels to an executable scenario id.

## Compiler and CLI Changes

### Loader

`nabdico/frontend/load.py` changed `rule_paths()` from a whole-sandbox glob to
an optionally scoped lookup:

- `rule_paths(sandbox_root)` still returns all `rules/**/*.yaml`.
- `rule_paths(sandbox_root, scenario="document_disclosure_v0")` returns only
  `rules/document_disclosure_v0/**/*.yaml`.
- Unknown scenario ids raise `RuleLoadError` and list available scenario
  directories.

### Compiler

`nabdico/compiler.py` threaded the optional scenario through:

- `_validated_rules(sandbox_root, scenario=None)`
- `compile_sandbox_detailed(sandbox_root, scenario=None)`
- `compile_sandbox(sandbox_root, scenario=None)`
- `check_sandbox(sandbox_root, scenario=None)`

The default remains whole-sandbox compilation, so existing callers continue to
work. With a scenario set, the compiler builds component-condition and
event-activation indexes only from the selected scenario's rules. That prevents
cross-scenario rule links in scoped compiles while preserving whole-library
behavior when no scenario is given.

### CLI

`nabdico/cli.py` added `--scenario <id>` to:

- `python -m nabdico.cli check diad-sandbox`
- `python -m nabdico.cli compile diad-sandbox`
- `python -m nabdico.cli graph diad-sandbox`

`check` also now catches `NabdicoError` around scenario loading, so an unknown
scenario produces a clean command error instead of a traceback.

## Mapper Data Flow Changes

The mapper used to regenerate `map/src/data/rules.json`, `graph.json`, and
`view.json` for a selected demo view. That meant switching demos changed
committed generated JSON.

The new flow is:

1. `map/regen-data.py` compiles the full sandbox.
2. It writes `map/src/data/rules.json` for all 20 rules.
3. It writes `map/src/data/graph.json` for the full global component graph.
4. It writes `map/src/data/views.json`, an index built from all
   `diad-sandbox/views/*.yaml` manifests plus a synthetic "Full Rule Library"
   entry.
5. `map/src/App.jsx` renders a "Test structure" selector from `views.json`.
6. The app filters rules by `rule_id` membership and filters the graph with
   `map/src/lib/filterGraph.js`.

Removed:

- `map/src/data/view.json`
- `map/regen-data.py --view ...`
- server-side per-view mapper regeneration

Added:

- `map/src/data/views.json`
- `map/src/lib/filterGraph.js`
- a top-bar test-structure selector in `map/src/App.jsx`

The new graph filter keeps:

- edges whose rule-owned endpoints are all inside the selected rule set;
- selected rule-owned nodes;
- global vocabulary nodes still referenced by kept edges;
- link gaps belonging to selected rules.

All three mapper viewers now respond to the selected test structure:

- Component Network
- Component Level Network
- Nested Statement Network

## Scripts and Templates

Root scripts moved into `scripts/`:

- `scaffold.py` became `scripts/scaffold.py`
- `validate_rules.py` became `scripts/validate_rules.py`

`scripts/scaffold.py` was updated internally:

- It generates the new scenario-first rule layout.
- It creates `rules/public_benefits_v0/{constitutional,collective_choice,operational}`.
- It writes `rule_set: public_benefits_v0` in the generated scenario manifest.
- Its seed-root lookup now resolves from `scripts/` back to the repo root.

Root templates moved into `templates/`:

- `architecture_profile.yaml`
- `event_schema.yaml`
- `rule_constitutive.yaml`
- `rule_regulative.yaml`

Template content also changed slightly:

- `templates/rule_regulative.yaml` gained `O.on_compliance.actions: []`, matching
  the `emit_<condition>` chaining already used in authored rules.
- `templates/rule_constitutive.yaml` gained `constituted_conditions: []`, the
  condition-label hook other rules use for component-condition links.

The generated sandbox-local templates in `diad-sandbox/templates/` were not
changed by this cleanup.

## Removed INA Mapper Reference Source

`INA-Mapper-Raw/` was removed from the repository. It was a vendored,
reference-only third-party mapper source tree and was not imported by `map/`.

Before removal, the useful analysis was preserved in documentation:

- `docs/fix_mapper.md` captures the interaction and authoring patterns studied
  from the INA Mapper reference.
- `map/SOURCES.md` credits adapted ideas and points to the comparison docs.
- `docs/COMPONENT_LEVEL_NETWORK_COMPARISON.md` remains the structural comparison.

This reduces repository size and root noise while keeping provenance visible.

## Generated and Ignored Files

`.gitignore` was added with:

```text
__pycache__/
*.pyc
.pytest_cache/
*.egg-info/
```

Tracked Python cache files were removed from:

- repository root;
- `nabdico/`;
- `nabdico/events/`;
- `nabdico/frontend/`;
- `nabdico/ir/`;
- `tests/`.

This is hygiene only. It does not affect runtime behavior.

## Documentation Changes

The documentation was refreshed to match the new repo shape:

- `README.md` now describes the compiler, scenario-scoped corpus, mapper,
  scripts, templates, tests, and current quick-start commands.
- `AGENTS.md` now documents the reorganized structure, `scripts/` commands,
  `templates/`, scenario-scoped rules, mapper selector, and updated testing
  expectations.
- `docs/MAPPER_VIEWS.md` now explains full-library generation, `views.json`,
  client-side test-structure selection, scenario-scoped compiler commands, and
  the current view manifests.
- `map/README.md` now describes three viewers, full-library data regeneration,
  the test-structure selector, `filterGraph.js`, and the provenance file.
- `NABDICO_CHANGES_LOG.md` records the reorganization as the ongoing technical
  ledger for core/rule/vocab/registry changes.
- `ACTION_LOG.md` already existed and was extended rather than recreated.

## Tests Added or Adjusted

`tests/test_scenarios.py` was added. It verifies:

- `document_disclosure_v0` compiles exactly its 6 rules.
- `simple_identity_activation_v0` compiles exactly its 3 rules.
- `public_benefits_v0` compiles exactly its 11 rules.
- unknown scenarios raise a clear `RuleLoadError`.
- scoped compiles do not emit cross-scenario edges.
- whole-sandbox compile still returns 20 rules by default.

`tests/test_component_graph.py` was adjusted for the new rule layout by finding
`CONST-VALID-APPROVAL-001.yaml` under `rules/**` rather than assuming the old
flat `rules/constitutional/` path.

No golden compiled-output files changed in the reorganization commit.

## Behavioral Impact

The main behavior changes are:

- Scenario-scoped compiler and CLI operations now exist.
- Scoped compiles build local component/event indexes, preventing accidental
  cross-scenario link leakage.
- Mapper test-structure selection is now runtime UI state instead of committed
  generated-file churn.
- `map/regen-data.py` always writes the full library plus a view index.
- Old root command paths changed to `scripts/...`.
- Root templates moved to `templates/...`.

Behavior intentionally preserved:

- Whole-sandbox compile/check/graph remains the default.
- Rule semantics are unchanged.
- Vocabulary and registry semantics are unchanged.
- Golden compiler output is unchanged.
- The mapper remains read-only.
- Trace evaluation is still not implemented; event activation remains symbolic.

## Known Divergences Left Open

Per `agent.md`, unresolved design decisions were not silently settled.

- `agent.md` still shows a flat `rules/{constitutional,collective_choice,operational}/`
  folder diagram. The repository now extends that with a scenario directory
  above the level grouping: `rules/<scenario_id>/{constitutional,operational}/`.
- `agent.md` has a worked boundary example using
  `object_class: protected_registry`, while the repository rule uses
  `protected_internal_resource`. This was already known and was left unchanged.
- The mapper remains read-only; map-to-YAML editing is still deferred.
- Runtime trace replay/evaluation is still not built.

## Validation Status

The reorganization commit reports 234 changed paths, with 9,400 insertions and
84,896 deletions. Most deletions are the removed `INA-Mapper-Raw/` reference
tree and tracked cache files.

Validation commands run after this report:

```bash
python -m pytest -q
python -m nabdico.cli check diad-sandbox
python -m nabdico.cli check diad-sandbox --scenario document_disclosure_v0
python -m nabdico.cli compile diad-sandbox --scenario public_benefits_v0
python -m nabdico.cli graph diad-sandbox --scenario simple_identity_activation_v0
python -m py_compile scripts/scaffold.py scripts/validate_rules.py
```

Results:

- `pytest`: 30 passed.
- whole-sandbox check: 20 rules checked, 0 failures.
- document-disclosure scoped check: 6 rules checked, 0 failures.
- public-benefits scoped compile: 11 compiled rules.
- simple-identity scoped graph: 34 nodes, 19 edges, 0 gaps.
- script syntax check: passed.

## Bottom Line

The cleanup made scenario boundaries first-class without changing the rule
corpus itself. The compiler now understands those boundaries, the mapper no
longer rewrites generated data for every demo selection, and root-level clutter
was reduced by moving scripts/templates and removing unused reference/cache
files. The institutional content stayed stable; the project shape now better
matches how the sandbox, compiler, tests, and mapper are actually used.
