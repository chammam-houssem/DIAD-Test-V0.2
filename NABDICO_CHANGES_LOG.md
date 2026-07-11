# nABDICO Changes Log

Every touch to `nabdico/` core, `rules/`, `vocab/`, or `registries/` is recorded
here with what changed, why, and whether it is additive or semantics-modifying.

## 2026-07-10 — Governing manual rebased on the implemented system; plan ledgers created

No `nabdico/` core, `rules/`, `vocab/`, or `registries/` change. Recorded here
because this pass resolves manual/corpus divergences this ledger has tracked
since 2026-07-02/03, and installs the goal-tracking discipline future entries
will reference.

- **`agent.md` rewritten to match the implemented system.** The two
  long-flagged divergences are resolved in the manual's favor of the corpus:
  §6.1 now shows the actual `CONST-BOUNDARY-001`
  (`object_class: protected_internal_resource`, flat B) and §7 shows the real
  scenario-first layout (`rules/<scenario>/{constitutional,operational}/`,
  `cis/`, `views/`, profile v0.1+v0.2, header+jsonl traces). Further: §5's
  skeleton now uses the **flat implemented B shape** (the nested
  `direct_object:` form never matched `frontend/model.py`); real enum values
  from `typecheck.py` (`logical_operator: all|any|before|after|none`,
  `statement_role: …|supporting`, normalized deontics, `consequence_scope`);
  new §5.1 vocabulary tables (5 actor classes, 14 roles, 23 action classes,
  13 object classes, 9 direct kinds); new §5.2 direct-vs-indirect B doctrine;
  §8 rewritten around the shipped evaluator (verdict statuses, obligations,
  two-tier state, `cis_refs`, `EVENT_LABELS` adapters); §12 added (logging +
  plan-checklist duty, MVP line).
- **Open-decision register extended, not silently resolved:** TBD-14
  (indirect-B semantics: agent/role target vs Concept Note v0.2 mediating
  surface — no indirect rule may be authored until settled), TBD-15
  (`typed-event/v0.2` adoption), TBD-16 (PRC `diad_trace_compiler/` packaging
  vs `nabdico/runtime/` evolution). TBD-03/05/09/11/12 defaults refreshed to
  current reality.
- **`docs/Plan_conceptual.md` and `docs/Plan_technical.md` created** from the
  DIAD Concept Note + Stepped Plan v0.2 and the PRC Trace Compiler Spec v0.1
  (OTel edition) respectively — living goal ledgers with checkbox+dated-note
  convention; evaluator and observed/canonical-split items pre-ticked with
  `f9c9782` evidence.
- **`templates/rule_regulative.yaml`** — two stale enum comments corrected to
  the typechecker's actual sets (`logical_operator`, `statement_role`).
  Comments only; no field changes; templates are not compiled.
- Validation: `python -m pytest -q` → 107 passed;
  `nabdico check diad-sandbox --strict` → 24 rules, 0 failures, 0 link gaps.

## 2026-07-10 — Phase 3 v0.2: the passive evaluator and two-tier observed/canonical state

Commit `f9c9782` ("phase 3 v0.2"). This is the pass where the runtime stops
being only reducers and becomes an actual **trace evaluator** that produces
institutional verdicts. Status after this pass: 24 rules, 0 failures, 0 link
gaps, `nabdico check --strict` clean, **107 tests passing** (was 91).

### nabdico/runtime/evaluator.py — new module (the Phase 3 core)

- `evaluate_trace(sandbox, trace) -> EvaluationReport`: the pure passive
  evaluator over frozen compiled rules + a typed trace. Versioned output
  (`evaluation-report/v0.1`), `stable_json()` for byte-stable reports.
- **Rule index with tiered matching.** `RuleIndex` scores candidate rules
  against each event by anchor dimensions (`action_situation`, `action_class`,
  `object_class`, actor); `MatchDiagnostics`/`NearMiss` record why a rule was or
  was not selected. No rule match → `residual_unclassified` (the matrix-gap
  signal agent.md §8 requires), never a silent pass.
- **Condition evaluation by kind.** `resolve_condition()` dispatches on the
  compiled `condition_types` kind: `event` labels via reviewed protocol adapters
  (`EVENT_LABELS`, keyed by `(situation, action, object_class)` — never inferred
  from `_requested`/`_exists` suffixes), `fact` labels via canonical state, and
  `predicate` labels via registered resolvers (e.g. `_capability_exists` over the
  capability registry). Unresolvable → `not_evaluable`, never silent false.
- **Verdicts.** `RuleVerdict` carries status
  (`valid|invalid|not_evaluable|not_applicable|residual_unclassified`), failed
  nABDICO dimensions, failed/unresolved condition labels, failure labels, and
  **`cis_refs`** (the CIS modules owning any failed public fact, via
  `CisRegistry`). `EventEvaluation` aggregates per-event; `EvaluationReport`
  adds observed/canonical state, state hashes, `divergences`, and an
  `EvaluationSummary` (invalid/not-evaluable/residual rates).
- **Obligations.** `ObligationTracker` + explicit `OBLIGATION_SPECS` implement
  temporal "must happen before milestone" duties for `PBE-03`, `PBE-04`, and
  `PBE-06` (identity-before-eligibility, evidence-review-before-eligibility,
  human-review-before-approval). Specs are reviewed and keyed by rule id, not
  inferred — the frozen IR has no independent trigger/milestone field, and this
  scoped debt is documented inline.

### nabdico/runtime/state.py — two-tier observed vs canonical projection (semantics-modifying)

- Split the single `fold()` into **two projections**: `OBSERVED_EVENT_EFFECTS`
  (folds on technical `result: succeeded`) and `CANONICAL_EVENT_EFFECTS`
  (verdict-gated institutional force — overrides session/approval creation with
  the validity reducers `apply_session_created`/`apply_approval_created`).
- New `EvaluationState` (observed + canonical + divergences), `StateDivergence`,
  `observe_event()` (technical fold), `resolve_event()` (promotes a `valid`
  event to canonical, else records a divergence), `fold_observed()`,
  `promote_canonical()`, `load_evaluation_state()`.
- This **resolves the open Layer-6 question** the Phase 3 state doc raised
  ("should state fold all succeeded events, or should verdicts gate canonical
  state?"): observed folds on technical success; canonical is verdict-gated.
- Backward-compatible: `fold()`/`fold_trace()` now mean observed-only folding,
  so pre-existing state callers keep working. Golden `happy_path.json` changed
  by 4 lines (the observed projection differs from the old blended fold).

### nabdico/cli.py — additive

- New subcommand `nabdico evaluate <sandbox> <trace.jsonl>`: loads the trace,
  runs `evaluate_trace`, prints the stable `EvaluationReport` JSON. `check`,
  `compile`, `graph` unchanged.

### tests — additive

- New `tests/test_evaluator.py` (rule index, verdicts, obligations, residual
  classification, determinism). `tests/test_state.py` expanded for the two-tier
  model. Suite total 91 → 107.

### docs

- `docs/nABDICO_State_Phase3.md` and `docs/CIS_MODULE_INVENTORY.md` were added
  in this commit but written against the 2026-07-06 pre-evaluator state; the
  2026-07-10 doc-audit pass reconciled them with the shipped evaluator.

## 2026-07-06 — Phase 3 foundations: compiler gates, typed conditions, CIS layer, traces, canonical state

Six commits (`46b330c`..`ced2151`) executing the first tranche of the
CIS-aware runtime MVP plan. Status after this pass: 24 rules, 0 failures,
0 link gaps, 91 tests passing, `nabdico check --strict` clean.

### nabdico/ core — semantics-modifying compiler gates

- `resolve.py` now validates `O.*.actions` against `consequence_classes`;
  `emit_<x>` requires `<x>` to be a registered condition label. Typos can no
  longer silently drop `event_activation` edges.
- `compiler.py` `_event_index` is many-to-many: an emit links to **every**
  rule sharing the activation condition. This recovered a real dropped edge
  (`OPS-VERIFY-IDENTITY-001 → OPS-ACTIVATE-APPLICATION-001` via
  `identity_review_completed`) — the Day14 §6.1 first-wins bug was live.
- `typecheck.py` accepts and validates optional `consequence_scope`
  (`local|scenario|cis`) + `workflow` fields on O blocks.
- New `frontend/registries.py` validates actor/object/capability registries
  against vocab; wired into `nabdico check`.
- `nabdico check --strict` fails on link gaps and validates CIS manifests.

### nabdico/ core — additive typed conditions

- `resolve.load_condition_kinds()` preserves the facts/predicates/events
  grouping; a label in two groups raises the new `VocabularyError`.
- `CompiledRule.condition_types` (additive, like `expanded_edges`) maps every
  guard condition to `fact|predicate|event`; the component graph annotates
  condition nodes with `data.condition_kind`.

### CIS — doctrine adopted, binding layer built

- **CIS = Compositional Institutional Semantics** (TBD-13 resolved). The
  authoritative definition, manifest schema, consequence scopes, and
  non-goals live in `docs/CIS_DOCTRINE.md`; `agent.md` §2 summarizes it.
- New `nabdico/runtime/cis.py`: `cis-module/v0.1` + `cis-workflow/v0.1`
  models, `CisRegistry` with fact/rule/function/event/metric lookups, the
  `@cis_binding` decorator, and `validate_cis()`.
- Five manifests in `diad-sandbox/cis/modules/` grounded in the actual
  corpus (`scoped_session_v0`, `valid_identity_v0`, `valid_delegation_v0`,
  `authorized_tool_access_v0`, `human_review_required_v0` design-only) plus
  two workflows in `cis/workflows/`.

### vocab/ — additive + corrective

- Added `classify_boundary_violation`, `log_audit_event`,
  `notify_audit_agent` to `consequence_classes` (the agent.md worked-example
  actions were unregistered) and `assistance_approved` to facts.
- `decision_recorded_for_case` and `human_review_completed` appeared in
  **both** facts and predicates (found by the new duplicate check); both are
  now facts only (state lookups).

### runtime — traces and canonical state (new, additive)

- `nabdico/runtime/events.py`: `trace-header/v0.1` + `load_trace()` with
  vocab/registry gates and scenario-mismatch refusal. Fixtures under
  `diad-sandbox/events/traces/public_benefits_v0/`: an 8-event happy path
  and four mutation traces (`wrong_actor`, `no_session`, `no_approval`,
  `direct_registry_access`).
- `nabdico/runtime/state.py`: `canonical-state/v0.1`, pure idempotent
  `fold()` driven by the visible `EVENT_EFFECTS` table, `FACT_DERIVATIONS`
  with `None`-for-underivable (never a silent False), `content_hash()` for
  the replay divergence check. `apply_session_created` is bound to
  `scoped_session_v0`.
- Golden state at `tests/golden/state/happy_path.json`; new test files
  `test_compiler_gates.py`, `test_condition_types.py`, `test_cis_registry.py`,
  `test_events.py`, `test_state.py`.

Next (per the plan): rule index → condition evaluation → evaluator/verdicts
with `cis_refs` → `nabdico replay`.

## 2026-07-03 — CIS foundation fixture and grouped condition vocabulary

### profile/ — additive CIS profile

- Added `nABDICO-runtime-v0.2` as an additive draft profile for CIS-oriented
  examples. Existing v0.1 rules remain valid and unchanged.

### vocab/ — grouped condition vocabulary, flattened by resolver

- `condition_classes.yaml` now groups entries as `facts`, `predicates`, and
  `events`, while `nabdico.frontend.resolve.load_vocab()` flattens grouped or
  legacy list-style vocab into the same internal `set[str]`.
- Added CIS fixture labels including `valid_identity_claim_exists`,
  `valid_delegation_exists`, `active_application_exists`, identity/delegation
  predicates, and approval/activation events.
- Added `approve_assistance` to `action_classes`.

### rules/simple_identity_activation_v0/ — semantics-modifying replacement

- Replaced the former three-rule `DEMO-*` event-chain fixture with a seven-rule
  CIS foundation corpus:
  `CONST-IDENTITY-CLAIM-001`, `CONST-DELEGATION-001`,
  `CONST-ACTIVE-APPLICATION-001`, `OPS-SUBMIT-APPLICATION-001`,
  `OPS-VERIFY-IDENTITY-001`, `OPS-ACTIVATE-APPLICATION-001`, and
  `OPS-APPROVE-ASSISTANCE-001`.
- The new fixture makes identity, delegation, and active application first-class
  constitutive facts, and operational rules reference those facts through
  registry-gated `component_condition` links instead of restating predicate
  bundles.

### tests/map — regenerated outputs and locked CIS links

- Scenario count is now 24 rules whole-sandbox and 7 rules for
  `simple_identity_activation_v0`.
- Added tests for grouped vocab flattening and CIS fact links:
  submit → delegation, activation → identity claim, approval → active
  application, and active application → identity claim.
- Regenerated `tests/golden/*.json` and `map/src/data/{rules,graph,views}.json`;
  the mapper view is now named "CIS Foundation - Identity and Application Flow".

## 2026-07-03 — Repository cleanup: scenario-scoped rule sets, test selector, INA reference removed

**No rule content, vocab entry, or IR field changed.** Every rule-file change
in this entry is a `git mv` (move, not modify); compiled output is
byte-identical (`tests/golden/*.json` diff is empty; all 30 tests pass,
including new scenario tests).

### rules/ — moved into scenario-scoped layout (organizational, not semantic)

`diad-sandbox/rules/{constitutional,operational}/` and
`diad-sandbox/rules/demo/{simple_identity_activation,document_disclosure}/`
were `git mv`'d into `diad-sandbox/rules/<scenario_id>/{constitutional,operational}/`:

- `public_benefits_v0/` — the 3 former `rules/constitutional/*` +
  8 `rules/operational/PBE-*` files.
- `simple_identity_activation_v0/` — the 3 former `rules/demo/simple_identity_activation/*` files.
- `document_disclosure_v0/` — the 6 former `rules/demo/document_disclosure/*`
  files (2 constitutional, 4 operational).

Why: the demo rules previously shared one flat corpus with the "real"
public-benefits institution (flagged as risk #3 in `docs/Day14.md`); scoping
by scenario is a prerequisite for testing agent populations against distinct
test structures rather than one mixed rule pool.

- `diad-sandbox/scenarios/simple_identity_activation_v0/scenario.yaml` and
  `diad-sandbox/scenarios/document_disclosure_v0/scenario.yaml` were added
  (new files, modeled on the existing `public_benefits_v0/scenario.yaml`).
  Each `rule_set:` field now names its own `rules/<scenario_id>/` directory
  (previously `public_benefits_v0/scenario.yaml`'s `rule_set` was an unread
  list of level names — `[constitutional, collective_choice, operational]` —
  per Day14 risk #3 ("the field exists but nothing reads it"); it's now a
  scenario id string the compiler's `--scenario` flag actually consumes).

### nabdico/frontend/load.py, nabdico/compiler.py, nabdico/cli.py — additive scenario scoping

- `rule_paths(sandbox_root, scenario=None)` now globs `rules/<scenario>/**`
  when `scenario` is given, `rules/**` otherwise (unchanged default). Unknown
  scenario id raises `RuleLoadError` listing available scenarios.
- `compile_sandbox`, `compile_sandbox_detailed`, `check_sandbox` all gained an
  optional `scenario` parameter threaded through to `rule_paths`; omitting it
  is byte-identical to previous behavior (whole-sandbox compile).
- CLI: `nabdico check|compile|graph <sandbox> [--scenario <id>]`.
- Side benefit (addresses Day14 risks #2/#3): compiling one scenario makes its
  component/event link indexes scenario-local, so cross-scenario emit-chain
  leakage is structurally impossible in a scoped compile. New test
  (`tests/test_scenarios.py::test_scoped_compile_produces_no_cross_scenario_edges`)
  asserts this for `document_disclosure_v0`. Whole-sandbox compile keeps
  today's behavior (event index is first-wins across all scenarios,
  unchanged).

### map/ — in-app test structure selector replaces per-demo regen

- `map/regen-data.py` now always compiles and writes the **full** 20-rule
  library (`rules.json`, `graph.json`) plus a new `views.json` (an index of
  every `diad-sandbox/views/*.yaml` manifest plus a synthetic "Full Rule
  Library" entry). The `--view` flag and the single-view `view.json` output
  are removed — a demo view no longer requires a regen step at all.
- `map/src/App.jsx` gained a "Test structure" `<select>` in the top bar,
  populated from `views.json`, filtering `rules.json`/`graph.json`
  client-side (new `map/src/lib/filterGraph.js`, a JS port of the
  server-side `_filter_graph` that used to live in `regen-data.py`).
- This closes Day14 risk #6 in part: the "regenerate whichever view was last
  selected" churn on three committed JSON files is gone. The full model-server
  "map ⇄ YAML" editing path is still not built (unchanged, deliberately
  deferred — see `docs/Day14.md` §7 and `docs/fix_mapper.md` §3.3).

### INA-Mapper-Raw/ removed; provenance promise fulfilled

- `INA-Mapper-Raw/` (the vendored, reference-only third-party mapper source,
  163+ files, nothing imported it) was `git rm -r`'d.
- Before removal, `docs/fix_mapper.md` was written to capture (a) how INA
  Mapper makes its component network interactively draggable
  (`parentId`/`extent: "parent"` subflow nodes, a zustand node store with
  `applyNodeChanges`, position-preserving data/position merge, manual
  `libavoid-js` edge rerouting) and (b) how it lets a user author rules from a
  separate table/form view sharing one store with the network views — plus a
  design-note mapping of both patterns onto our YAML rule schema and mapper
  (forward-looking only; nothing in `map/src/` was changed as a result).
- `map/SOURCES.md` was added — the file `INA-Mapper-Raw/Agent-README.md` had
  promised and that Day14 risk #9 flagged as missing — crediting the adapted
  parent-container/child-node pattern and statement-box styling, pointing to
  `docs/COMPONENT_LEVEL_NETWORK_COMPARISON.md` for the full structural
  analysis and to `docs/fix_mapper.md` for the interaction patterns.

### Hygiene (Day14 risks #12, #15, and root clutter)

- Added root `.gitignore` (`__pycache__/`, `*.pyc`, `.pytest_cache/`,
  `*.egg-info/`) and untracked ~19 previously-committed `.pyc`/`__pycache__`
  files (root, `nabdico/`, `tests/`). Root `.gitattributes` (`* text=auto`)
  already existed.
- `scaffold.py`, `validate_rules.py` moved to `scripts/` (README already
  documented these paths per Day14 risk #8 — the scripts were the thing out
  of sync, not the doc). `scaffold.py`'s embedded seed-rule destinations and
  `SEED_ROOT` were updated to the new scenario layout and to resolve relative
  to the script's new location; verified by scaffolding a fresh sandbox and
  running `nabdico check` against it.
- Root templates `rule_regulative.yaml`, `rule_constitutive.yaml`,
  `event_schema.yaml`, `architecture_profile.yaml` moved to `templates/`
  (Day14 risk #10). `rule_regulative.yaml` gained a
  `O.on_compliance.actions: []` field (matching how `emit_<x>` actions are
  actually authored in the corpus); `rule_constitutive.yaml` gained
  `constituted_conditions: []` (the field other rules' `C.execution_constraints`
  link against, e.g. `valid_approval_exists`). `diad-sandbox/templates/` (the
  scaffold-generated skeletal pair) is untouched.
- README.md, AGENTS.md, `map/README.md`, `docs/MAPPER_VIEWS.md` refreshed for
  current rule counts, three (not two) mapper viewers, the test-structure
  selector, real script paths, and real commands (Day14 risk #8 stale-docs
  list). `ACTION_LOG.md` got a closing entry pointing here.

### Known divergences noted, not fixed (per agent.md's own discipline: don't silently resolve open items)

- **`agent.md` §6.1 vs the repo rule** (already flagged in
  `tests/test_component_graph.py`): the manual's worked boundary example binds
  `object_class: protected_registry`; `CONST-BOUNDARY-001` binds
  `protected_internal_resource`. Still unresolved; `agent.md` is the
  governing manual and was not edited as part of this cleanup.
- **`agent.md` §7's folder-structure diagram** shows a flat
  `rules/{constitutional,collective_choice,operational}/` layout with no
  scenario dimension. The actual repo layout as of this entry adds a scenario
  directory *above* the level grouping
  (`rules/<scenario_id>/{constitutional,operational}/`) — an extension of §7,
  not a contradiction of it (the level grouping *within* a scenario is
  unchanged), but `agent.md` was not edited to reflect it. `scripts/scaffold.py`
  was updated to match the real layout since it generates a working sandbox,
  but the manual's diagram is the canonical spec and is left for a deliberate,
  separate decision.

## 2026-07-02 — Document-disclosure demo scenario (6 statements, red in-progress files)

**`registries/`: ZERO changes.** All changes below are additive; no existing
rule file or vocabulary entry was modified or removed.

### rules/demo/document_disclosure/ — 6 new rule files (additive)

- `DOC-INTAKE-001`, `DOC-REDACT-001`, `DOC-APPROVE-001`, `DOC-PUBLISH-001`
  (regulative, operational) and `CONST-REDACTION-001`, `CONST-CLEARANCE-001`
  (constitutive, constitutional).
- Why: a requested mapper showcase — an object-oriented public-records
  disclosure pipeline. The four operational statements chain through generated
  `emit_<x>` → activation `event_activation` edges (intake → redaction →
  release approval → publication); approval and publication each hang off a
  constitutive institution through registry-resolved `component_condition`
  links (`valid_redaction_exists`, `release_clearance_exists`).
- Object-oriented: every B is a direct `file` object with validity-relevant
  properties. Three files carry `canonical_status: in_progress` ("being worked
  on"); the published record carries `canonical_status: published`.
- New view manifest `views/document_disclosure_demo.yaml` (additive).

### vocab/ — additive appends only (no existing entry touched)

- `action_classes`: + register, redact, approve_release, publish.
- `actor_roles`: + records_clerk, redaction_officer, review_counsel,
  publication_agent.
- `object_classes`: + records_request_file, working_document, release_package,
  public_disclosure_record.
- `direct_object_kinds`: + file — aligns vocab with agent.md §5's canonical
  `object_kind: file | database | tool` (the vocab previously lacked `file`).
- `condition_classes`: + 16 entries for the pipeline's activation conditions,
  execution constraints, constituting properties, and constituted conditions
  (records_request_received … no_open_privacy_hold). Required because
  vocabulary is law: rules may only use registered class names, and the
  component/event links only wire through registry entries.

### nabdico/ir/lower.py — additive

- The B component endpoint in `expanded_edges` now carries the rule's B
  `properties` (when present). Why: the frontend colors in-progress files red
  from compiled endpoint metadata instead of guessing; B properties were
  previously dropped during lowering. Additive: a new optional key inside an
  endpoint dict; no existing key changed.

### nabdico/ir/graph.py — additive

- Component graph nodes copy endpoint `properties` into `GraphNode.data` so
  the nested viewer sees them. No model field changes.

### Outside nabdico core (for completeness)

- `map/src/`: object nodes/chips with compiled `canonical_status: in_progress`
  render red in all three viewers; the nested view now orders statements by
  the compiled workflow chain (topological over `event_activation`).
- `tests/`: corpus counts updated 14 → 20; new pipeline test
  (`test_document_disclosure_pipeline_is_layered_and_marks_wip_files`);
  goldens regenerated.

## 2026-07-02 — Addressable component endpoints (`expanded_edges` + global component graph)

**`rules/`, `vocab/`, `registries/`: ZERO changes.** No rule file, vocabulary
file, or registry file was created, modified, or deleted. The entire change is
additive at the compiler/IR/mapper layers.

### nabdico/ir/model.py — additive

- Added one field to `CompiledRule`: `expanded_edges: list[dict] = []`.
- Why: the spec requires compiled JSON to carry endpoint-enriched edge data so
  the frontend never guesses institutional endpoints. A per-rule field next to
  the existing `map_edges` was the minimal way to serialize it.
- Additive: the field defaults to empty, `stable_dict()` output for all other
  fields is byte-identical to before (verified against the previous golden
  file), and pre-existing compiled JSON without the field still validates.
  No existing IR field changed meaning. `map_edges` and `component_links` are
  untouched and remain backward compatible.

### nabdico/ir/lower.py — additive

- `lower_rule` now also emits `expanded_edges`: the same institutional linkage
  it already serialized into `map_edges`, re-serialized with stable component
  ids (`rule::<rule_id>::<component>::<label>` for statement-owned endpoints,
  `<kind>::<name>` for shared vocabulary endpoints such as
  `actor_class::external_agent`), an `interface` classification
  (`resource` = A/B/I, `event_condition` = C.activation/C.execution/
  component_condition, `workflow` = event_activation), and
  `derivation: {mode: explicit | compiled}` (inferred/manual are reserved).
- Cross-rule links are **not re-derived** here: they arrive from the compiler's
  existing linking pass (`component_links` / event links) and are only
  serialized with endpoint metadata.
- Naming decision (per Task 5 amendment): the field is `derivation.mode`.
  No `driven_by` exists anywhere in `nabdico/` core (it appears only in the
  read-only `INA-Mapper-Raw/` reference sources), so `derivation` was adopted
  and `driven_by` was not introduced.

### nabdico/compiler.py — additive API; linking now registry-gated

- The pre-existing condition→constitutive-rule linking (`_component_index`,
  `_links_for_rule`) and `emit_<x>`→activation event linking (`_event_index`,
  `_event_links_for_rule`) stay where they were — the compiler keeps owning
  institutional semantics; nothing moved to the mapper/view layer.
- Correctness change (per the condition-matching amendment): a label-equality
  match now only wires an edge when the label resolves through the condition
  registry (`vocab/condition_classes`). A label exposed by a constitutive rule
  (constituted condition or synthesized `<entity>_exists`) that is **not** a
  registry entry is surfaced as a `LinkGap(kind="condition_not_in_registry")`
  instead of being indexed — the linking analogue of the evaluator's
  unclassified-action signal.
- On the current rule corpus this changes **nothing**: every linked label is
  already a `condition_classes` entry, so `map_edges`, `component_links`, and
  all compiled output are identical (verified against the previous golden
  file). The gate only affects future rules that would otherwise link on
  unregistered free text.
- New additive API: `compile_sandbox_detailed()` returning
  `SandboxCompilation(rules, gaps)`; `compile_sandbox()` is unchanged in
  signature and behavior.

### nabdico/ir/graph.py — new module (additive)

- `ComponentGraph` (versioned `component-graph/v0.1`): the global component
  graph over all compiled rules. Contains the nested per-statement graph
  (statement container nodes with component child nodes via `parent`) and the
  shared-vocabulary graph (one node per actor/object/action/condition class),
  plus all expanded edges and the link gaps.
- Built purely from `expanded_edges` — no condition matching is re-derived.
- `rules_referencing(global_id)` answers queries like "all rules referencing
  `actor_class::external_agent`" (tested).

### nabdico/cli.py — additive

- New subcommand `nabdico graph <sandbox>` emitting the global component graph
  JSON. `check` and `compile` are unchanged.

### Outside nabdico core (for completeness)

- `map/regen-data.py`: also writes `map/src/data/graph.json` (view-filtered
  when `--view` is used). Generated only; never hand-edited.
- `map/src/`: new read-only "Nested Statement Network" view (statement
  containers with component child nodes; cross-rule edges attach to compiled
  component endpoints). Existing views untouched.
- `tests/test_component_graph.py`: new tests for the output shape, endpoint
  attachment, registry-gap surfacing, demo-view component-level links, the
  global-graph query, determinism, and a golden `component_graph.json`.
- `tests/golden/compiled_rules.json`: regenerated — differs from the previous
  version **only** by the added `expanded_edges` field per rule.

### Known divergence flagged (not fixed)

- `agent.md` §6.1's worked example shows `CONST-BOUNDARY-001` with
  `object_class: protected_registry`; the repo rule binds
  `protected_internal_resource`. Left as-is (rules/ untouched); noted in
  `tests/test_component_graph.py`.

## 2026-07-10 — Manifest-owned scenario corpus and truthful seed

### Compiler and runtime contract

- Added a typed, forward-compatible `ScenarioManifest` gate. Scoped operations
  resolve manifests before rule loading; whole operations use the deduplicated
  union of declared rule sets and reject unowned top-level rule content.
- Scenario IDs, safe/existing/non-empty rule sets, controlled agent roles, and
  rule-ID uniqueness across distinct files now fail loudly when invalid.
- CIS scenario references now resolve against declared manifest IDs. Added the
  `scenarios list` CLI command.

### Corpus and fixture semantics

- Archived three duplicate pre-reorganization rules outside the sandbox scan,
  restoring one canonical 24-rule corpus without changing compiled-rule or
  component-graph goldens.
- Replaced the empty public-benefits seed with the valid declared initial case
  facts. This intentionally changes only `tests/golden/state/happy_path.json`;
  compiled-rule and graph semantics are unchanged.
- Scaffold now carries the repaired seed and refuses non-empty targets by
  default; `--force` is required for generated-file overwrites.

## 2026-07-10 — P1 rule set: `delegated_case_operation_v0` (SCENARIO_PORTFOLIO_v0.2 Step 1)

### Corpus (additive)

- New scenario `delegated_case_operation_v0` (P1 of the adopted v0.2
  portfolio): manifest, seed state, and two mutation seeds
  (`seed_no_mandate`, `seed_expired_mandate`).
- Six new rules (corpus 24 → 30): constitutive `CONST-P1-MANDATE-001`
  (`valid_mandate` → `valid_mandate_exists`), `CONST-P1-SESSION-001`
  (`delegated_session` → `delegated_session_exists`), operational-level
  constitutive `OPS-P1-PROVENANCE-001` (`action_provenance_record`); and
  regulative `DCO-01` (mandate/session-scoped case operation, may_only),
  `DCO-02` (approved-control-surface constraint — TBD-14 typed-C workaround),
  `DCO-03` (provenance gate — deliberately not_evaluable on typed-event/v0.1,
  TBD-15 evidence). All sourced to `docs/SCENARIO_PORTFOLIO_v0.2.md` §4 P1
  with normalized sentences per the statement-translation skill.
- Vocab: +3 facts, +7 predicates, +2 events in `condition_classes.yaml`
  (grouped kinds respected). No new actor/object/action/consequence classes.
- Registries: `personal_agent_104a` (principal `citizen_104`), objects
  `service_portal_104` / `mandate_registry_001` / `canonical_record_case_104`,
  and two narrowed-mandate capability rows (transitional mandate form per
  portfolio §6.2).
- Three CIS module manifests: `mandate_scope_validity_v0` (draft),
  `session_scope_validity_v0` (draft, depends on mandate module),
  `action_provenance_v0` (design_only — fact underivable until
  typed-event/v0.2).

### Runtime (additive, reviewed adapters)

- `evaluator.py`: EVENT_LABELS entries for `mandate_registration_requested`
  and `case_operation_requested` (read/write on `canonical_record`); predicate
  resolvers for mandate-grant and delegated-session constituting properties,
  `mandate_covers_action_object_case_and_time` (capability row + expiry/
  revocation flags), `session_valid_for_exact_action` (actor-matched active
  session), `action_performed_through_approved_control_surface` (frozen-field
  adapter: `action_type`/`target_namespace`). The provenance predicate has no
  resolver by design (loud not_evaluable, TBD-15).
- `state.py`: `observe_mandate_registered` / `apply_mandate_registered`
  (`@cis_binding mandate_scope_validity_v0`) and `apply_case_record_written`
  wired into both effect tables; FACT_DERIVATIONS gained
  `valid_mandate_exists` and `delegated_session_exists`.
- Semantics note: `OPS-P1-PROVENANCE-001` is operational-level because the
  evaluator's boundary tier gives constitutional rules exclusive selection and
  it shares `case_operation_requested` with the DCO rules.

### Fixtures and validation

- Traces: `happy_path` + mutations `no_mandate`, `expired_mandate`,
  `gateway_bypass`, `wrong_case`. Evaluator output verified: happy path valid
  except the intentional provenance not_evaluable; each mutation yields
  invalid verdicts on the targeted rule with observed/canonical divergences on
  the technically successful write.
- Goldens (`compiled_rules.json`, `component_graph.json`) regenerated —
  intentionally semantic, additive change; count assertions updated (24 → 30,
  5 → 8 modules). `nabdico check --strict`: 30 rules, 0 failures, 0 link gaps.
  Full suite: 122 tests pass.

## 2026-07-11 — Mapper bundle v0.2 (additive export)

- Added `nabdico mapper-bundle <sandbox> --output <dir> [--check]` and the
  compiler-owned `mapper-bundle/v0.2` contract. It exports compiled rules,
  component graph, scenario memberships, linked architecture manifests, CIS
  manifests/workflows, provenance, strict-check status, and deterministic
  source/bundle checksums for the read-only mapper.
- The component graph now adds compiler-derived `D` endpoints from each
  compiled rule's deontic operator so the mapper can render the formal order
  without a frontend placeholder. Rule lowering, evaluator behavior,
  registries, and CIS runtime semantics are unchanged. CIS binding labels are
  explicitly manifest evidence rather than runtime claims.
- Validation: `python -m pytest tests/test_mapper_bundle.py -q` (2 passed),
  bundle regeneration, and `mapper-bundle --check` passed against the current
  30-rule corpus.
