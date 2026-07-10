# Repository Architecture Audit

> **Implementation addendum — 2026-07-10:** This report's detailed findings
> below preserve the pre-cleanup evidence. The cleanup is now complete: the
> three duplicate roots are archived outside `diad-sandbox`, obsolete prototype
> and compatibility surfaces are removed, typed manifests control all scenario
> rule discovery, and whole operations compile exactly 24 unique owned rules.
> Strict checking reports 0 failures/0 gaps, the stored PBE happy path is 8 valid
> events with no divergences, and 122 tests pass. `PO-OPEN-11` is resolved.

Audit date: 2026-07-10  
Repository: DIAD / nABDICO  
Method: source inspection, Git-history inspection, command execution, isolated scaffold reproduction, deterministic trace replay, Vite build, and localhost browser verification.

## Executive findings

The repository has a real compiler, component graph, CIS manifest registry, typed-event loader, passive evaluator, and two-tier state reducer. These are not mock interfaces. Scenario-scoped `check`, `compile`, and `graph` work, and `evaluate` deterministically selects a rule folder from the trace header. The mapper is a working read-only React/Vite application.

The current checkout nevertheless contains two different repository eras at once:

- The canonical scenario folders contain 24 unique rules: 11 public-benefits, 7 identity/application, and 6 document-disclosure rules.
- Three pre-reorganization root-level rule files were reintroduced by commit `0852906` and duplicate `CONST-BOUNDARY-001`, `CONST-SESSION-001`, and `PBE-07`. Whole-sandbox compilation therefore emits 27 records but only 24 unique IDs.
- The graph collapses those duplicates by ID and has 24 rule nodes, so compile and graph disagree about corpus cardinality (`nabdico/ir/graph.py:102-143`).
- The scenario selector is a directory selector, not a manifest selector. `scenario.yaml` is not read by the compiler (`nabdico/frontend/load.py:37-47`).
- Running `python scripts/scaffold.py diad-sandbox` over the populated sandbox overwrites selected vocabulary files with older embedded seeds (`scripts/scaffold.py:70-78`, `scripts/scaffold.py:321-353`). This explains the user's 65-pass/35-fail/12-error run.

The clean current working tree validated 27 files with zero rule failures and zero link gaps. The focused suites established 103 passes and 9 current failures. Those nine are legacy-layout and compatibility debt, not controlled-vocabulary or scenario compiler failures. `PO-OPEN-11` still records exactly this state (`docs/DIAD_PROOF_OBLIGATIONS_AND_SCENARIO_REQUIREMENTS_REGISTER_v0.1.md:453`).

## Verified environment and command baseline

| Check | Verified result |
| --- | --- |
| `python --version` | Python 3.13.5 |
| `python -m pytest --version` | pytest 9.1.1 |
| PowerShell | Windows PowerShell 5.1.19041.6456 |
| Node / npm | Node 22.18.0 / npm 10.9.3 |
| `python -m nabdico.cli -h` | `check`, `compile`, `graph`, `evaluate` only |
| `python -m nabdico.cli check diad-sandbox` | 27 checked, 0 failures |
| `python -m nabdico.cli check diad-sandbox --strict` | 27 checked, 0 failures, 0 link gaps |
| Full current pytest | 112 collected; 103 pass, 9 fail |
| Mapper build | Successful outside the restricted process sandbox; 201 modules transformed |
| Mapper localhost | `http://127.0.0.1:5173/` rendered `DIAD Rule Map`; selector changed to Document Disclosure and showed 6 rules |

Focused test results:

| Test file | Result | Meaning |
| --- | ---: | --- |
| `tests/test_scenarios.py` | 5 pass, 1 fail | All three scoped compiles work; whole count is stale. |
| `tests/test_phase1a.py` | 9 pass, 3 fail | Count, CLI text, and compiled golden expect 24. |
| `tests/test_compiler_gates.py` | 12 pass | Consequence, registry, and strict-link gates work. |
| `tests/test_cis_registry.py` | 15 pass | CIS manifest validation works. |
| `tests/test_component_graph.py` | 14 pass | Graph and graph golden work because duplicate IDs collapse. |
| `tests/test_condition_types.py` | 6 pass | Fact/predicate/event kinds work. |
| `tests/test_inspect_rules.py` | 3 fail | Obsolete 3-rule counts and removed `inspect` CLI. |
| `tests/test_validate_rules.py` | 2 fail | Obsolete root wrapper path and `python3`. |

## Verified system map

| Subsystem | Purpose | Main files | Input | Output | Called by | Dynamic or hardcoded | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Scaffold | Create a minimal sandbox | `scripts/scaffold.py` | Target directory | 12 directories, 32 seed files | User | Embedded paths/content; some live-file copies | Current but unsafe on an existing target |
| YAML loader | Parse rule files into typed AST | `nabdico/frontend/load.py`, `model.py` | Rule YAML | `RuleAst` | Compiler | Recursive file discovery is dynamic | Current; permissive extras hide legacy B shapes |
| Vocabulary resolver | Resolve A/B/I/C/O labels | `nabdico/frontend/resolve.py` | `vocab/*.yaml`, AST | Resolved AST or errors | Compiler/evaluator/CIS | Files dynamic; namespaces global | Current and authoritative |
| Type checker | Enforce grammar/profile-shape enums | `nabdico/frontend/typecheck.py` | Resolved AST | Valid AST or errors | Compiler | Grammar enums hardcoded | Current; profile handling is pooled |
| Registry validator | Validate concrete actor/object/capability entries | `nabdico/frontend/registries.py` | Registries + vocab | Error list | CLI `check` | Registry entries dynamic | Current |
| Compiler | Lower rules and link components/events | `nabdico/compiler.py`, `nabdico/ir/lower.py` | Rules, vocab, profiles | Stable `CompiledRule` list | CLI, tests, mapper, evaluator | Rules dynamic; link algorithms fixed | Current; duplicate IDs are not rejected |
| Scenario selection | Restrict compilation | `nabdico/frontend/load.py:37-47` | Directory name | Files below `rules/<name>` | Compiler/CLI/evaluator | Directory-driven | Current but incomplete; manifests ignored |
| Component graph | Global/nested graph | `nabdico/ir/graph.py` | `SandboxCompilation` | `component-graph/v0.1` JSON | CLI, mapper | Nodes/edges dynamic; IDs fixed by convention | Current; silently deduplicates rule IDs |
| CIS registry | Declare modules/workflows and bindings | `nabdico/runtime/cis.py`, `diad-sandbox/cis/` | Manifests, vocab, compiled corpus, imports | Queryable registry/errors | Strict check, evaluator refs | Manifests dynamic | Current registry; no CIS execution engine |
| Typed events | Validate trace/header/registry claims | `nabdico/events/model.py`, `nabdico/runtime/events.py` | Header YAML + JSONL | `TraceHeader`, `TypedEvent[]` | Evaluator/tests | Trace content dynamic; v0.1 schema fixed | Current |
| Passive evaluator | Match rules, resolve conditions, emit verdicts | `nabdico/runtime/evaluator.py` | Scenario rules, trace, state, registries | `evaluation-report/v0.1` | CLI/tests | Events dynamic; adapters/resolvers hardcoded | Current but bounded |
| Obligation tracker | Detect three reviewed omissions/sequences | `nabdico/runtime/evaluator.py:146-189`, `:781-881` | PBE rules + events | Obligation verdicts | Evaluator | Fixed to PBE-03/04/06 | Temporary semantic duplication |
| State reducer | Separate observed and canonical effects | `nabdico/runtime/state.py` | Seed + typed events + verdicts | Observed/canonical state and divergences | Evaluator/tests | Event-effect tables hardcoded | Current; prospective only |
| Architecture profiles | Describe passive/shadow/active intent | `diad-sandbox/architectures/*.yaml` | YAML | Descriptive configuration | No runtime loader | Fixed examples | Scaffolded, not executed |
| Mapper data generator | Generate full-library UI JSON | `map/regen-data.py` | Whole compile/graph + view manifests | `rules.json`, `graph.json`, `views.json` | npm script | Fixed output paths; dynamic content | Current; whole-only and duplicate-sensitive |
| Mapper frontend | Inspect rules and graphs | `map/src/`, `map/index.html` | Committed/generated JSON | Browser UI | Vite | Client-side views dynamic | Current and working |
| Static inspector | Legacy raw-YAML summary | `nabdico/inspect_rules.py` | All YAML rules | Summary dict | Only obsolete tests | Legacy B assumptions | Compatibility-only, not on CLI |
| Validation wrapper | Old command compatibility | `scripts/validate_rules.py` | Sandbox path | Check text | User/docs | Fixed import/path behavior | Moved; fails in this checkout unless package is installed |
| Legacy package copy | Historical prototype | `orp/` | Its own sandbox/tests/docs | Old static tools | Not root pytest (`pyproject.toml:23-25`) | Duplicated | Obsolete/archive candidate |
| Tests/goldens | Regression evidence | `tests/`, `tests/golden/` | Repository state | Pass/fail, snapshots | pytest | Some fixed counts/IDs | Mostly current; 9 legacy failures |

## Architecture in plain language

The implemented dependency chain is:

```text
global vocabulary + profile files
          |
          v
rule YAML discovery (all files, or one rules/<selector> folder)
          |
          v
AST parsing -> vocabulary resolution -> type checks -> stable IR
          |                                      |
          |                                      +-> component/event links -> graph JSON
          v
strict check optionally validates all CIS manifests against the whole corpus
          |
          v
trace header chooses one rule folder -> JSONL events are validated
          |
          v
passive rule matching + condition resolution + three obligation bindings
          |
          v
observed fold + verdict-gated canonical fold
          |
          v
verdicts, unresolved conditions, CIS refs, obligations, divergences, summary rates
```

Corrections to the conceptual pipeline:

1. Scenario selection happens by rule-directory name, not by reading `scenario.yaml`.
2. CIS validation does not sit inside ordinary compilation. It runs only for `check --strict` (`nabdico/cli.py:39-54`).
3. CIS manifests do not inject dependency rules into a scenario compile.
4. Architecture profiles do not change evaluator behavior. The trace header's `architecture` value is copied to the report (`nabdico/runtime/events.py:32-40`, `nabdico/runtime/evaluator.py:980-992`).
5. Named rule metrics survive in IR, but the evaluator only computes generic summary counts/rates (`nabdico/runtime/evaluator.py:99-126`, `:902-918`).

### Must vocabulary come first?

Current requirement: yes. A rule that references an unknown actor class/role, object class/type/kind, action, condition, or consequence fails resolution (`nabdico/frontend/resolve.py:124-159`). Conditions additionally require one fact/predicate/event kind (`nabdico/frontend/resolve.py:41-71`).

Current intended workflow, based on `agent.md`, is vocabulary first, rules second, scenario placement third. The compiler currently enforces only the first two; it does not validate a scenario manifest.

Recommended future workflow:

```text
draft scenario hypothesis
-> propose/import vocabulary terms with definitions and owners
-> review collisions/aliases
-> author rules against approved imports
-> validate the scenario manifest, rules, CIS dependencies, state, and traces as one package
```

Vocabulary currently provides identifier validation, basic semantic interoperability, graph-node identity, runtime event-field validation, condition-kind dispatch, and consequence validation. It is more than optional metadata. It is not complete type checking: property values and metrics remain uncontrolled, profile membership is pooled, and role-to-class compatibility is not declared as a schema.

## CLI-to-compiler code paths

### `check`

`build_parser()` registers `--scenario` and `--strict` (`nabdico/cli.py:96-110`). `_cmd_check()` calls `check_sandbox()` (`:17-34`), which discovers paths, loads, resolves, type-checks, and lowers each file (`nabdico/compiler.py:203-218`). Registries are always checked globally (`nabdico/cli.py:34-37`). Strict mode also compiles the selected rules for link gaps, but deliberately compiles the whole corpus before validating every CIS manifest (`:39-54`).

### `compile`

`_cmd_compile()` calls `compile_sandbox()` and prints stable JSON (`nabdico/cli.py:63-72`). The compiler loads all matching files, builds constitutive-fact and event indexes, lowers each rule, and sorts by `rule_id` (`nabdico/compiler.py:169-200`). It does not validate registries or CIS manifests and writes no file.

### `graph`

`_cmd_graph()` compiles the same scope and calls `build_component_graph()` (`nabdico/cli.py:75-83`). The graph builder stores nodes in a dictionary keyed by stable ID and suppresses repeated edge IDs (`nabdico/ir/graph.py:102-143`). This is why 27 compiled records become 24 rule nodes.

### `evaluate`

The CLI requires both sandbox and trace; `python -m nabdico.cli evaluate diad-sandbox` alone is invalid (`nabdico/cli.py:124-130`). `evaluate_trace()` reads `<trace>.header.yaml`, compiles `rules/<header.scenario_id>`, validates the JSONL against that same scenario, loads seed state, evaluates events, and emits a stable report (`nabdico/runtime/evaluator.py:921-993`). There is no `--scenario` option because the header is authoritative.

## Whole-sandbox versus scenario-scoped behavior

| Operation | Without selector | With selector/header | CIS behavior | Mutation |
| --- | --- | --- | --- | --- |
| Check | Recursively checks all 27 YAML files | Checks only `rules/<token>/**` | Only `--strict`; always validates all modules against whole corpus | None |
| Compile | 27 records / 24 unique IDs | 11 public-benefits, 7 identity, or 6 disclosure records | No CIS validation/injection | Stdout only |
| Graph | Whole compile; 24 rule nodes, 240 total nodes, 134 edges | Disclosure: 56/29; identity: 63/37 | No CIS validation/injection | Stdout only |
| Evaluate | Not an all-scenario operation | Header selects one folder | Loads registry for `cis_refs`; does not run full `validate_cis` | Stdout only |

Direct answers:

- Whole-sandbox compilation compiles every YAML file below `diad-sandbox/rules`, including all three scenarios and the three legacy root files.
- Scenario-scoped compilation compiles only the selected directory. It does not add manifest-declared or CIS dependencies.
- Whole graph generation permits cross-scenario linking because all rules share one index. Current observed cross-rule links remain within their intended scenario, but the algorithm provides no scenario boundary.
- Scoped graph generation prevents cross-scenario edges by construction.
- Scoped strict checks still validate unrelated CIS modules against the whole corpus.
- Runtime evaluation is scenario-scoped by trace header.

The repository-integrity versus experiment distinction partially exists. The selectors and header scoping exist, but manifest validation, dependency closure, scenario listing, architecture loading, scenario graph artifacts, and a generic per-scenario trace runner do not.

## Scenario manifests: declared versus selectable

The declared scenarios are the three directories below `diad-sandbox/scenarios/`. Each manifest says `rule_set: <same-id>` (`diad-sandbox/scenarios/*/scenario.yaml:1-5`). No compiler code reads those files.

The actual selector enumerates directories under `diad-sandbox/rules` (`nabdico/frontend/load.py:41-46`). Consequently, the CLI currently accepts `--scenario constitutional` (2 legacy files) and `--scenario operational` (1 legacy file), and the unknown-scenario error lists both as available. That is a scenario-selection defect, not a user concept.

## Controlled-vocabulary audit

| Namespace | Declaration | Loader/validator | Referenced by | Missing-term behavior |
| --- | --- | --- | --- | --- |
| Actor classes | `vocab/actor_classes.yaml:1` | `resolve.py:127`; registries/events also validate | Rule A, actors, events | Rule/event/registry error |
| Actor roles | `vocab/actor_roles.yaml:1` | `resolve.py:128`; registries/events | Rule A, actors, events | Error |
| Action classes | `vocab/action_classes.yaml:1` | `resolve.py:137`; registries/events | Rule I, capabilities, events | Error |
| Object classes | `vocab/object_classes.yaml:1` | `resolve.py:129`; registries/events | Rule B, objects, capabilities, events, graph | Error |
| Object types | `vocab/object_types.yaml:1` | `resolve.py:130`; registries/events | Rule B, objects/events | Error |
| Direct-object kinds | `vocab/direct_object_kinds.yaml:1` | `resolve.py:131-136`; registries/events | Rule B, objects/events | Error |
| Condition labels | `vocab/condition_classes.yaml:1-84` | `resolve.py:138-149` | Rule C, constitutive facts, emits, CIS | Error |
| Fact/predicate/event kind | Same grouped file | `resolve.py:41-71` | Evaluator dispatch, CIS checks, graph annotation | Duplicate/unknown group errors; missing resolver becomes `not_evaluable` |
| Consequence classes | `vocab/consequence_classes.yaml:1` | `resolve.py:91-121`; CIS workflow checks | Rule O, CIS workflows | Error |
| CIS public facts | CIS module `public_interface.facts` | `runtime/cis.py:265-297` | Rule conditions and `cis_refs` | Strict-check error if unregistered/wrong kind |
| Event labels | Condition event group plus hardcoded adapters | `runtime/evaluator.py:192-273` | Activation evaluation | Unknown mapping becomes `not_evaluable` |
| Fact derivations | Condition fact group plus state/aliases | `runtime/state.py:315-327`, `evaluator.py:475-497` | Execution/activation facts | Unknown becomes `not_evaluable` |
| Predicate resolvers | Condition predicate group plus code table | `runtime/evaluator.py:347-471` | Execution/activation predicates | Unknown becomes `not_evaluable` |
| Metrics | No vocabulary file | Preserved by AST/IR only (`frontend/model.py:82`, `ir/lower.py:184`) | Rules and CIS metadata | Any string is accepted; no named-metric aggregation |
| Object properties | No value vocabulary | Stored as free-form dict (`frontend/model.py:32`) | Mapper and future policy | No missing/invalid-value check |

### The twelve labels from the failure report

All twelve exist in the clean Git checkout. They were removed from the live vocabulary when scaffold overlay replaced three files with older seeds.

| Labels | Introduced/used by | Assessment | Recommendation |
| --- | --- | --- | --- |
| `review_counsel`, `records_clerk`, `publication_agent`, `redaction_officer` | Document disclosure rules (`DOC-*` A blocks, e.g. `DOC-APPROVE-001.yaml:17`) | Legitimate distinct workflow roles | Keep in disclosure-domain vocabulary; define role-to-class mapping |
| `verification_agent` | `OPS-ACTIVATE-APPLICATION-001.yaml:17` | Name overlaps identity verification but performs activation | Review name; prefer `application_activation_agent` or reuse a defined case role |
| `case_agent` | `OPS-APPROVE-ASSISTANCE-001.yaml:17` | Legitimate but overlaps public-benefits `eligibility_agent` | Keep only with explicit domain meaning/alias decision |
| `release_package`, `records_request_file`, `public_disclosure_record`, `working_document` | Document-disclosure B objects | Distinct institutional objects, not obvious duplicates | Keep in disclosure-domain vocabulary |
| `application_record` | Simple identity/application B objects | Reusable administrative record concept | Keep, likely in administrative-services domain vocabulary |
| `file` | Direct-object kind used by disclosure files | Generic technical kind | Keep in core vocabulary |

The current vocabulary is global to the sandbox. CIS facts are also registered globally, although their ownership is declared by module manifests. Profiles do not select vocabularies, and scenarios cannot import subsets.

Recommended future structure (not implemented):

1. Core vocabulary: grammar-wide actor classes, generic actions, object types/kinds, consequence primitives.
2. Domain vocabulary: roles, objects, conditions, and metrics for public administration, disclosure, software operations, health coordination, etc.
3. Scenario-local vocabulary: exceptional terms declared explicitly in `scenario.yaml`, with a promotion path to domain vocabulary.
4. CIS exports/imports: module manifests own public facts/events/workflows; scenario manifests import versioned modules.
5. The loader produces the same flattened resolved view initially, detects collisions, and later requires explicit imports. This allows migration without weakening validation.

## Hardcoded and dynamic inventory

### Intentionally hardcoded

| Evidence | Assumption | Valid? | Action |
| --- | --- | --- | --- |
| `frontend/typecheck.py:6-34` | Grammar statement types, levels, deontics, scopes | Yes for v0.1 | Version with profile contracts |
| `runtime/events.py:32-40` | Trace header v0.1 and passive default label | Yes as contract defaults | Validate architecture ID in future |
| `runtime/evaluator.py:111-129` | Evaluation report v0.1 fields | Yes | Bump version for breaking changes |
| `ir/graph.py:53-80` | Component graph v0.1 | Yes | Keep stable |
| `runtime/evaluator.py:192-273` | Reviewed event-label adapters | Bounded yes | Move to versioned adapter registry before external traces |
| `runtime/state.py:266-327` | Reviewed state effects/fact derivations | Bounded yes | Move ownership toward CIS bindings |
| `runtime/state.py:162-167` | `scoped_session_v0` code-binding ID | Yes: explicit manifest-to-code contract | Keep tested; version if module identity changes |
| `cli.py:96-130` | Command names and argument shapes | Yes, but incomplete UX | Add, do not silently rename |

### Accidentally or problematically hardcoded

| Evidence | Assumption | Still valid? | Action |
| --- | --- | --- | --- |
| `tests/test_inspect_rules.py:8-47` | Corpus has 3 legacy rules and old nested B | No | Migrate/delete after compatibility decision |
| `tests/test_phase1a.py:48`, `:172-183` | Whole corpus has 24 records | No physical count; yes unique scenario count | Assert scenario/unique contracts, not incidental file count |
| `tests/test_scenarios.py:80-82` | Default compile returns 24 | No | Resolve legacy roots, then update |
| `tests/test_validate_rules.py:9-14`, `:48` | Root wrapper exists; use `python3` | No | Use `sys.executable` and supported CLI/script path |
| `runtime/evaluator.py:157-188` | Only PBE-03/04/06 obligations | Temporary | Move trigger/satisfaction/milestone signatures into compiled IR when first non-PBE obligation is required |
| `scripts/scaffold.py:70-78` | Embedded base vocab is sufficient | No for populated multi-domain sandbox | Refuse existing target by default; source all seeds consistently |
| `scripts/scaffold.py:347-353` | Overwriting every target file is safe | No | Add non-destructive default and explicit `--force` |
| `map/regen-data.py:33-38`, `:62-71` | Fixed full-library outputs and whole compile | Useful for committed app, not scenario artifact workflow | Add optional scenario/output parameters |
| `diad-sandbox/architectures/*.yaml:9` | All profiles use `public_benefits_v0` | Only example data | Make architecture independent or scenario manifest bind it |
| `README.md:14-16` and `map/README.md:183-195` | 107/24 and old Vite status | No | Update after corpus decision |

### Dynamic

| Evidence | Dynamic behavior | Limitation |
| --- | --- | --- |
| `frontend/load.py:37-47` | Recursive YAML discovery | No manifest or duplicate-ID gate |
| `frontend/resolve.py:32-38` | Loads all vocab YAML files | Global overwrite by top-level key; no imports |
| `compiler.py:169-196` | Builds rule/component/event indexes from loaded rules | Whole scope can link across scenarios |
| `runtime/cis.py:157-178` | Discovers all CIS module/workflow YAML | Sandbox-global |
| `runtime/events.py:74-131` | Loads arbitrary validated JSONL traces | One required sidecar header |
| `map/regen-data.py:74-93` | Discovers view manifests | Views are lenses, not executable scenarios |

## Current failure causality

### User-reported post-scaffold state

The isolated overlay reproduction produced the same upstream errors: four disclosure rules lost their four roles, four object classes, and `file`; four identity/application rules lost `verification_agent`, `case_agent`, and `application_record`. Eight of 27 rule files failed immediately.

```text
scaffold rerun on populated diad-sandbox
  -> overwrites actor_roles.yaml, object_classes.yaml, direct_object_kinds.yaml
     with old embedded lists
     -> 8 rules fail vocabulary resolution
        -> whole compile cannot complete
        -> graph/CIS/scenario fixtures that compile the corpus fail or error
        -> many tests never reach their own assertions
  + existing legacy-layout debt
     -> remaining count/golden/inspect/wrapper failures
```

This is the smallest causal explanation for the reported 65 pass / 35 fail / 12 setup error result. The 47 non-passes are not 47 independent defects.

### Clean current checkout: nine failures, three roots

1. Legacy root rules plus stale corpus/golden expectations: four failures (`test_scenarios` one; `test_phase1a` three).
2. Obsolete static-inspector expectations and removed CLI command: three failures.
3. Obsolete root validation-wrapper path: two failures. Both tests also use `python3`, a portability defect even though that alias exists here.

Failure-by-failure classification using the audit brief's categories:

| Failing test | Primary category | Explanation |
| --- | ---: | --- |
| `test_scenarios.py::test_whole_sandbox_compile_default_behavior_is_unchanged` | 5 — stale test expectation | It expects 24 records; current physical discovery returns 27. |
| `test_phase1a.py::test_full_rule_corpus_validates_and_compile_deterministically` | 5 — stale test expectation | Same physical-count assumption. |
| `test_phase1a.py::test_compiled_rules_match_golden_output` | 5 — stale test expectation | The golden describes the 24-rule scenario corpus. Category 8 is **not** appropriate yet because regenerating would legitimize duplicate/stale rules. |
| `test_phase1a.py::test_cli_check_and_compile` | 5 — stale test expectation | It asserts the literal 24-rule summary and compiled length. |
| `test_inspect_rules.py::test_inspect_rules_loads_three_rules` | 5 — stale test expectation | Raw recursive loading now finds 27 files. |
| `test_inspect_rules.py::test_inspect_rules_counts_expected_types` | 5 — stale test expectation | Counts belong to the original three-rule prototype. |
| `test_inspect_rules.py::test_inspect_rules_json_output_is_parseable` | 6 — deleted/renamed compatibility surface | `inspect` is not a current CLI subcommand; its `python3` invocation is also category 10 portability debt, but not the observed cause here. |
| `test_validate_rules.py::test_validate_rules_against_diad_sandbox` | 6 — deleted/renamed compatibility surface | It invokes deleted root `validate_rules.py`; `python3` is secondary category 10 debt. |
| `test_validate_rules.py::test_validate_rules_fails_missing_required_field` | 6 — deleted/renamed compatibility surface | It fails before validating the fixture because the root script is absent. |

No current clean-checkout failure is category 2 (invalid new content), 3 (missing vocabulary registration), 4 (scenario dependency selection), 8 (legitimate golden regeneration), 9 (cascade), 10 (observed Windows failure), or 11 (unclear design) at the assertion that fails. Categories 1, 3, and 9 do describe the post-scaffold state: destructive scaffold overwrite is a real defect (1), it creates missing-registration symptoms (3), and most graph/CIS/compiler errors are cascades (9). The legacy-root disposition itself requires a design decision (11), but its current test symptoms are still classifiable.

The compiled golden should not be regenerated now. Doing so would canonize duplicate IDs and two legacy rules whose nested B data is silently ignored. First decide the root-rule disposition and add duplicate-ID rejection; only then regenerate if the intended 24-rule semantic output changes.

Repair order:

1. Make scaffold non-destructive and restore/verify vocabulary after any accidental overlay.
2. Reject duplicate rule IDs and remove legacy root directories from selectable/default corpus by an explicit keep/archive decision.
3. Make scenario manifests executable and validate dependency closure.
4. Migrate compatibility tests/commands and use `sys.executable`.
5. Regenerate the compiled golden only after steps 2-4 define the intended contract.

## Legacy and scenario inventory

| Scenario/group | Purpose | Rule count | Profiles | CIS dependencies | Runtime status | Tests | Recommendation |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| `public_benefits_v0` | Compiler + evaluator regression fixture | 11 | v0.1 | scoped session, authorized access, human review design; approval rule | Only scenario with traces; base “happy” seed is not actually valid | Broad compiler/events/state/evaluator tests | Keep as canonical regression fixture; repair fixture truthfulness |
| `simple_identity_activation_v0` | CIS/compiler/mapper demonstration | 7 | v0.2 draft | valid identity + delegation modules | No stored trace/seed package | Scenario/CIS/graph tests | Keep as compiler/CIS fixture; do not present as experiment |
| `document_disclosure_v0` | Mapper/compiler workflow demonstration | 6 | v0.1 | Constitutive redaction/clearance rules; no module manifests | No stored trace/seed package | Scenario/graph tests | Keep as mapper/compiler fixture; add runtime fixture only if promoted |
| root `rules/constitutional` + `rules/operational` | Reintroduced Phase-1 examples | 3 files / 3 duplicate IDs | v0.1 | References same public-benefit concepts | Semantically stale B shapes in 2 files | Causes 9 debt failures | Archive outside default rules or remove after explicit decision |
| `diad-sandbox/views/*.yaml` | Five UI lenses | N/A | N/A | Rule-ID lists | Read-only filtering | Graph tests | Keep; label as views, not scenarios |
| `orp/` | Historical prototype with validator/inspect CLI and three rules | Separate copy | Old | None executable | Obsolete | Excluded by root pytest config | Archive under a clearly marked legacy area or rely on Git history |

Duplicate details:

- `CONST-SESSION-001` is physically duplicated and byte-identical.
- Root and scenario `CONST-BOUNDARY-001` share an ID but differ: the root file uses ignored nested `direct_object`; the scenario file uses flat `protected_internal_resource`.
- Root and scenario `PBE-07` share an ID but differ: the root file uses ignored `payment_release_tool`; the scenario file uses flat `payment_resource/resource`.
- The AST permits extra keys and optional flat B fields (`nabdico/frontend/model.py:26-32`, `:62-86`), so legacy nested B passes while lowering to `object_class=None`.

## Status of Historical Claims and Open TBDs

| Note or TBD | Earlier claim | Current evidence | Current status | Required decision or action |
| --- | --- | --- | --- | --- |
| Deterministic load/resolve/IR/graph/state | Implemented baseline | Relevant focused suites pass; stable serializers exist | Still accurate, bounded by duplicate-ID debt | Add duplicate-ID and manifest gates |
| 107 green / 24 rules | Recorded before current merge | `ACTION_LOG.md:264-269`; commit `0852906` added three roots and old tests | Superseded | Cite 103/9 and 27 files/24 unique IDs |
| 103 pass / 9 fail (`PO-OPEN-11`) | Legacy compatibility drift | Reproduced current focused failures; register line 453 | Still accurate | Deliberate maintenance pass |
| 65 pass / 35 fail / 12 errors | After running scaffold on live sandbox | Isolated overlay reproduced 8 upstream vocabulary failures | Implemented differently (environment state, not clean Git) | Fix scaffold; restore clean vocab |
| `nabdico evaluate` complete | Later update added evaluator | CLI and API work; report is stable; only one scenario has traces; architecture is metadata; metrics incomplete | Partially accurate | Add scenario trace packages, architecture semantics, metrics |
| TBD-14 indirect B | Actor target vs mediation surface unresolved | `object_types` contains indirect; AST has no indirect fields; no rules use it; events have `target_actor_*` | Unresolved | Preserve separate `counterparty` and `mediation_surface`; do not overload one B field |
| TBD-12 no retroactive voiding | Withhold future promotion only | `runtime/state.py:9-12`, `:365-388` | Still accurate | Version status intervals/dependency invalidation before changing |
| TBD-03 O consequences | Labels/workflow refs vs nested statement | O is an untyped dict, validated actions/workflow refs, copied into verdicts; workflows are not executed | Partially accurate | Decide executable/nested semantics separately from declarative response metadata |
| TBD-11 passive first | Evaluate before enforcing | Evaluator always replays; architecture files are not loaded | Still accurate | Keep passive baseline; implement architecture treatments later |
| Temporal `n` | Deferred | Enums/lowering exist; evaluator ignores logical operators; three obligations are hardcoded | Partially accurate | Put trigger/satisfaction/milestone/deadline in versioned IR |
| Runtime obligation registry | Temporary rule-ID registry | `OBLIGATION_SPECS` covers PBE-03/04/06; tracker checks rule presence/deontic | Still accurate | Migrate at first externally authored or second-domain obligation, or first deadline/temporal-operator requirement |

The obligation migration trigger is therefore concrete: do not wait for a vague approval event. Migrate before accepting the first scenario-defined milestone signature outside PBE, the first externally authored obligation rule, or the first deadline/`before`/`after` operator that must be evaluated generically—whichever occurs first. The compiler/IR should own trigger, satisfaction, milestone, scope key, and deadline fields; runtime should instantiate that representation rather than duplicate rule semantics.

## Deterministic testing without agents

No LLM or agent process is required for schema validation, vocabulary resolution, compilation, scoped compilation, CIS validation, graph generation, typed fixture loading, observed/canonical state reduction, rule matching, the three reviewed obligations, or passive evaluation.

Real agent execution, OpenTelemetry/MCP/A2A adapters, active enforcement, shadow-policy behavior, architecture comparison, and complete named metrics are not implemented.

The complete existing CLI example is:

```powershell
python -m nabdico.cli evaluate diad-sandbox diad-sandbox/events/traces/public_benefits_v0/happy_path.jsonl
```

Inputs are the trace (`happy_path.jsonl`), sidecar header (`happy_path.header.yaml`), header-selected scenario rules, global vocab/registries/CIS manifests, and seed state. The verified clean-checkout result is deterministic but not “happy”: 8 events yielded 1 valid, 4 invalid, 3 not-evaluable, 2 obligation verdicts, and 7 divergences. The header claims zero violations (`happy_path.header.yaml:6-7`), while the declared seed is empty (`scenarios/public_benefits_v0/seed_state.yaml:1`). Tests create a richer temporary seed to prove an 8-valid replay (`tests/test_evaluator.py:43-93`). This discrepancy is real fixture debt.

The evaluator returns matched/governing rules, failed dimensions/conditions, unresolved conditions, obligations, observed/canonical projections, hashes, divergences, and generic summary rates (`runtime/evaluator.py:55-129`). It does not yet return a calculated value for every `metrics:` label.

## Mapper and localhost audit

The repository contains:

- A Vite/React/React Flow app (`map/package.json:1-21`, `map/src/main.jsx:1-12`).
- No Flask, FastAPI, Streamlit, Dash, or Python application server.
- A generator that writes JSON (`map/regen-data.py:33-44`, `:96-108`).
- A Vite dev server, normally port 5173 (`map/README.md:7-20`).
- A production build that writes static `map/dist/index.html` plus assets.

Exact commands and formats:

- `python map/regen-data.py` (or `npm run regen-data` inside `map`) writes JSON: `map/src/data/rules.json`, `graph.json`, and `views.json`.
- `npm run dev -- --host 127.0.0.1 --port 5173` serves the React app at `http://127.0.0.1:5173/`.
- `npm run build` writes static HTML/JavaScript/CSS under `map/dist/`.
- No GraphML or Mermaid artifact is generated, and no separate Python server or second backend terminal is required. A second terminal is useful only because the Vite terminal remains occupied while the server runs.

The committed app data currently has 24 rule records, 240 nodes, 134 edges, and 6 view entries. The live whole compiler has 27 records. Therefore `npm run regen-data` would change the app to include duplicate rule records while the graph still collapses them. It was intentionally not run during the audit.

The app is not a runtime trace graph. It offers a system/CIS-style network, a statement-level component network, and a nested component graph (`map/src/App.jsx:1-24`). Scenario-like selection is client-side filtering through `views.json`, not `scenario.yaml` (`map/src/App.jsx:27-52`).

## Alignment with DIAD goals

| Goal | Rating | Evidence |
| --- | --- | --- |
| Researchers encode nABDICO rules | Achieved | Templates, typed AST, resolver/typechecker, 24 canonical scenario rules |
| Rules compose into reusable CIS modules | Partially achieved | Manifests, registry, public facts, links; limited bound resolvers and no cross-domain reuse |
| Scenarios select rules and modules | Partially achieved | Folder scoping works; manifests and module dependency closure do not |
| Stable machine-readable institutional specification | Partially achieved | Stable IR works; duplicate IDs/profile pooling weaken whole-corpus contract |
| Mapper makes dependencies inspectable | Achieved with caveat | Vite UI works; committed data is stale relative to 27 physical files |
| Deterministic traces without agents | Partially achieved | Public-benefits evaluator works; other scenarios lack complete trace packages |
| Observed versus canonical state | Achieved prospectively | Verdict-gated promotion and divergences; no retroactive invalidation |
| Compare architectures under same scenario | Scaffolded but unproven | Three YAML profiles; evaluator ignores their semantics |
| Agents/OTel are later, not prerequisites | Achieved for native core | Current deterministic tests need no agents; adapters remain absent |
| Multiple domains without uncontrolled global corpus | Contradicted by current edges | Global vocab, default all-file glob, unread manifests, and legacy root rules |

## Recommended target user experience

The smallest coherent CLI expansion is:

1. `nabdico scenarios list <sandbox>` reads and validates manifests.
2. `check|compile|graph --scenario` resolves the manifest's rule set, vocab imports, CIS imports, registries, and state/trace package—not merely a same-named directory.
3. Add `--output` to compile/graph/evaluate for safe UTF-8 artifacts on Windows.
4. Add `evaluate --scenario <id> --trace <path>` as an optional explicit cross-check against the header, while keeping mismatch refusal.
5. Add `map build --scenario <id>` or teach the mapper to load a generated scenario bundle.
6. A `serve-map` convenience command is optional; Vite already serves the current app.

The intended workflow becomes:

```text
list -> choose manifest -> validate dependency closure -> compile artifact
-> generate/inspect map -> evaluate stored traces -> compare separately defined runs
```
