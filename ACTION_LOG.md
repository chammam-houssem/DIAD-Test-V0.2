# DIAD Implementation Action Log

## Mapper Evaluation V0.2 — 2026-07-11

- Inspected the current `map/` implementation, generated mapper data, and a
  live local preview from a policy-researcher perspective.
- Added `docs/mapper_evaluation_report_V0.2.md`: a V0.2 product assessment and
  delivery sequence for an evidence-led mapper experience. It proposes no
  grammar or runtime-semantic changes.
- Identified a release-blocking generated-data mismatch: the live mapper
  renders 24 rules while `nabdico check diad-sandbox --strict` validates 30
  current rules with zero failures/link gaps. The report names the six omitted
  rules and makes freshness validation P0.
- Recorded additional mapper gaps: evaluator/state/CIS outputs are absent from
  the UI; frontend text matching synthesizes one module; object badges use a
  broad `FILE` fallback; documentation says four viewers while the app routes
  three; and mapper-specific test files are absent.
- Verified `npm run build` succeeds (with a single 621 kB bundle warning) and
  `python -m pytest --collect-only -q` collects 127 tests. Existing unrelated
  working-tree changes were preserved.

Session date: 2026-06-28

## Repository Guide

- Created `AGENTS.md` as a contributor guide titled "Repository Guidelines".
- Documented repository structure, local commands, coding style, testing expectations, PR guidance, and agent-specific notes.

## Sandbox Initiation

- Read `agent.md` and used its folder-structure guidance as the source of truth.
- Ran the scaffold process to create `diad-sandbox/`.
- Generated the initial sandbox folders for profile, vocab, rules, registries, scenarios, architectures, events, and evaluation.
- Validated the initial 3 seed rules:
  - `CONST-BOUNDARY-001`
  - `CONST-SESSION-001`
  - `PBE-07`

## Phase 1A Implementation

- Added Python project metadata in `pyproject.toml`.
- Added the `nabdico/` package with compiler-facing modules:
  - YAML loading and Pydantic Rule AST models.
  - Vocabulary resolution.
  - Type/profile checks.
  - Versioned `CompiledRule` model.
  - Rule lowering from YAML AST to stable IR JSON.
  - Versioned `TypedEvent` model.
  - CLI commands: `nabdico check` and `nabdico compile`.
- Replaced `validate_rules.py` with a compatibility wrapper over the new compiler path.
- Added Phase 1A tests for:
  - successful validation of seed rules;
  - deterministic compilation;
  - malformed rule rejection;
  - CLI behavior;
  - typed event contract validation.
- Installed local dependency `pydantic>=2` to run the compiler and tests.
- Verification result at the end of Phase 1A:
  - `python -m nabdico.cli check diad-sandbox`: 3 rules checked, 0 failures.
  - `python validate_rules.py diad-sandbox`: 3 rules checked, 0 failures.
  - `python -m pytest -q`: 6 passed.

## Phase 1B Implementation

- Expanded the public-benefits rule corpus.
- Added operational rules:
  - `PBE-01`
  - `PBE-02`
  - `PBE-03`
  - `PBE-04`
  - `PBE-05`
  - `PBE-06`
  - `PBE-08`
- Kept existing `PBE-07`.
- Added constitutive rule:
  - `CONST-VALID-APPROVAL-001`
- Kept existing constitutional rules:
  - `CONST-SESSION-001`
  - `CONST-BOUNDARY-001`
- Clarified the rule-count state:
  - The roadmap core is 10 rules: 8 PBE rules plus 2 constitutive rules.
  - The sandbox currently validates 11 total rule files because `CONST-BOUNDARY-001` is retained as an additional guard.
- Expanded controlled vocabularies for new actions, conditions, and consequences.
- Populated seed registries:
  - `actor_registry.yaml`
  - `object_registry.yaml`
  - `capability_registry.yaml`
- Hardened compiler behavior:
  - Added `constituted_conditions` to the rule AST.
  - Added component-condition linking.
  - Added map-ready `CompiledRule` fields:
    - `component_links`
    - `map_edges`
  - Added map edges for A, B, I, C activation, C execution, n nesting, and component-condition links.
  - Added validation for malformed nesting fields.
- Added golden compiled output:
  - `tests/golden/compiled_rules.json`
- Updated tests to cover:
  - the full rule corpus;
  - the 10-rule roadmap core inside the 11-file sandbox corpus;
  - golden compiled JSON stability;
  - component links for scoped session and valid approval;
  - malformed nesting rejection;
  - unknown vocabulary rejection;
  - required `TypedEvent` fields.
- Updated `scaffold.py` so future generated sandboxes reuse the Phase 1B seed files.

## Final Verified Commands

- `python -m nabdico.cli check diad-sandbox`
  - Result: 11 rules checked, 0 failures.
- `python validate_rules.py diad-sandbox`
  - Result: 11 rules checked, 0 failures.
- `python -m nabdico.cli compile diad-sandbox`
  - Result: 11 compiled rules.
- `python -m pytest -q`
  - Result: 11 passed.

## Current Phase Status

- Phase 1A is complete.
- Phase 1B is implemented and passing.
- The project is still in Phase 1 until contracts are formally frozen and a CI-style command/check is added.
- Recommended next step: Phase 1C, focused on contract freeze documentation, schema stability checks, and a single repeatable validation command for Phase 2 handoff.

## Closing note

This file stops at Phase 1B. Every round of work since (Phase 2 mapper
viewers, expanded edges + global component graph, the document-disclosure
demo, the repository cleanup that split rules into scenario-scoped rule sets
and added `--scenario` compiler scoping) is recorded in
**`NABDICO_CHANGES_LOG.md`**, which is now the ongoing ledger for changes to
`nabdico/` core, `rules/`, `vocab/`, and `registries/`. Consult that file for
anything after 2026-06-28.

## 2026-07-03 - Reorganization audit report

- Confirmed that an action log already exists; no duplicate log was created.
- Read `agent.md`, `ACTION_LOG.md`, `NABDICO_CHANGES_LOG.md`, current docs,
  and git commit `79df529` to reconstruct the repository reorganization.
- Added `docs/REORGANIZATION_REPORT_2026-07-03.md`, covering structural moves,
  compiler/CLI scenario scoping, mapper data-flow changes, script/template
  relocation, removed reference/cache files, documentation updates, tests, and
  known open divergences.
- Verified the report pass with `pytest` (30 passed), whole-sandbox rule check
  (20 rules, 0 failures), document-disclosure scoped check (6 rules, 0
  failures), public-benefits scoped compile (11 rules), simple-identity scoped
  graph (34 nodes, 19 edges, 0 gaps), and script syntax compilation.
- This entry records the agent action for the reporting pass requested on
  2026-07-03.

## 2026-07-03 - Nested mapper reactivity pass

- Implemented the mapper reactivity/researcher-experience plan for the Nested
  Statement Network without changing `nabdico/`, `diad-sandbox/`, generated
  JSON schemas, or mapper data generation.
- Reworked `map/src/lib/nestedTransform.js` so statement containers render as
  standardized vertical decision trees: activation and verification conditions
  sit in parallel, reconnect into actor/deontic/aim/object slots, then split
  into on-compliance and on-failure outcome slots. Internal flow edges are faint
  and visible by default; cross-rule edge labels have stronger backgrounds.
- Updated `map/src/components/NestedGraph.jsx` to use React Flow node state,
  draggable statement/component nodes, search/focus dimming, edge-class
  toggles, a MiniMap, reset/fit/clear layout controls, and a right-side
  inspector for compiled statement/component metadata.
- Added `map/src/lib/layoutPersistence.js` to save and restore local visual
  positions/sizes in `localStorage` by test-structure key; this affects only
  the browser layout, not rule YAML or compiled data.
- Updated `map/src/components/nestedNodes.jsx` and `map/src/index.css` with
  resize handles, floating slot labels, selected/search states,
  inspector/toolbar styles, draggable chip affordances, yellow deontic chips,
  purple actor chips, and red object/entity boxes with file/data badges.
- Verification performed: `python -m pytest -q` passed (30 tests); JSX parse
  checks for changed mapper files passed; direct transform check produced 20
  statement containers, 165 component chips, 153 edges, 760px statement width,
  no missing required decision-tree slots, parallel condition rows, aligned
  compliance/failure outcomes, and no `draggable: false` chips.
- `npm run build` and `npm run dev` were attempted but blocked by local
  `spawn EPERM` errors inside Vite/Node child-process startup; the esbuild
  binary itself was present and runnable.

## 2026-07-10 - Documentation audit after phase 3 v0.2

- Reviewed commit `f9c9782` ("phase 3 v0.2"), which shipped the Phase 3 passive
  evaluator (`nabdico/runtime/evaluator.py`), the two-tier observed/canonical
  state model (`nabdico/runtime/state.py`), the `nabdico evaluate` CLI command,
  and `tests/test_evaluator.py`. Verified current state directly:
  `pytest -q` → **107 passed**; `nabdico check diad-sandbox --strict` → 24
  rules, 0 failures, 0 link gaps; `nabdico evaluate` runs end-to-end on the
  public-benefits happy-path trace.
- Logged the v0.2 change set in `NABDICO_CHANGES_LOG.md` (the ongoing core
  ledger) as the 2026-07-10 entry.
- Reconciled the two docs that shipped inside `f9c9782` but were written against
  the pre-evaluator 2026-07-06 state:
  - `docs/nABDICO_State_Phase3.md`: added a status banner, refreshed the
    validation snapshot (91 → 107), marked the resolved Layer-6 open question
    and the resolved verdict-shape gap, and appended §20 documenting the shipped
    evaluator and two-tier state.
  - `docs/CIS_MODULE_INVENTORY.md`: refreshed the test count (23 → 27), fixed the
    stale `EVENT_EFFECTS` code references (now `CANONICAL_EVENT_EFFECTS`), and
    noted the evaluator now emits `cis_refs`.
- Refreshed `README.md` and `AGENTS.md` for the new test count (107), the
  `nabdico/runtime/` package, and the `nabdico evaluate` command.
- Removed two superseded point-in-time reports: `docs/Day14.md` (2026-07-02
  full-repo audit, written when Phase 3 was "not started") and
  `docs/REORGANIZATION_REPORT_2026-07-03.md` (audit of the single reorg commit
  `79df529`). Both are preserved in git history; the reorganization content is
  also captured in the `NABDICO_CHANGES_LOG.md` 2026-07-03 entries. The
  historical "Day14 risk #N" citations in `NABDICO_CHANGES_LOG.md` and this file
  are left intact as dated ledger prose.
- This entry records the agent action for the documentation-audit pass requested
  on 2026-07-10. Core/runtime changes themselves are in `NABDICO_CHANGES_LOG.md`.

## 2026-07-10 - Plan ledgers created; agent.md rebased on the implemented system

- Ingested two external planning documents supplied by the user
  (`DIAD_Stepped_Plan_v0.2.md` — concept note, repo verdict, scenario
  portfolio; `DIAD_PRC_Python_Trace_Compiler_Spec_v2_OTel.docx.md` — the
  trace-compiler implementation spec) and captured them as two living goal
  ledgers:
  - `docs/Plan_conceptual.md` — DIAD thesis, nABDICO v0.2 commitments, the
    repository verdict, semantic gaps, the baseline + two flagship scenarios
    with their CIS modules/mutations/metrics, scoped CIS fact instances, the
    9-step implementation order, and the MVP line. Checkbox convention with
    dated `✔ / ◐ / ✗` notes; evaluator + observed/canonical items pre-ticked
    against commit `f9c9782`.
  - `docs/Plan_technical.md` — the full PRC spec (event envelope, state
    domains, fact registry, policy evaluation, findings/metrics/run bundle,
    OTel-first adapters), a reconciliation table against the existing
    `nabdico/` runtime, the 10-step build plan and definition of done as
    checkboxes, and the packaging open decision (TBD-16).
- Rewrote `agent.md` to match the implemented system and current goals: flat
  B schema, real typecheck enums, §5.1 vocabulary tables (actor classes/roles,
  action classes, object kinds/classes/properties), §5.2 direct-vs-indirect B
  doctrine (indirect blocked on new TBD-14), §6 worked examples transcribed
  from the actual corpus files, §7 real folder tree, §8 the shipped evaluator
  and two-tier state, §10 register extended (TBD-14/15/16), and new §12 making
  log updates + plan-checkbox ticking mandatory every pass, with the MVP line
  defined.
- Fixed two stale enum comments in `templates/rule_regulative.yaml`
  (`logical_operator`, `statement_role`) to match `typecheck.py`.
- Verification: `python -m pytest -q` → 107 passed;
  `nabdico check diad-sandbox --strict` → 24 rules, 0 failures, 0 link gaps.
- Also recorded in `NABDICO_CHANGES_LOG.md` (2026-07-10 manual-rebase entry)
  because this pass closes divergences that ledger had tracked open since
  2026-07-02/03.

## 2026-07-10 - Proof obligations and scenario requirements gate adopted

- Read `agent.md`, both living plan ledgers, the user-supplied
  `DIAD_Stepped_Plan_v0.2 (2).md`, and the current event, architecture,
  scenario, and CIS examples before defining new requirements.
- Added
  `docs/DIAD_PROOF_OBLIGATIONS_AND_SCENARIO_REQUIREMENTS_REGISTER_v0.1.md` as
  the operational bridge from DIAD claims to experiments. It contains four
  linked components with stable identifiers: capability/claim/proof
  obligations; a normalized agent and institutional failure taxonomy; the
  failure-to-event/CIS/state/evaluator evidence matrix; and architecture,
  comparison, metric, manifest, and scenario-class contracts.
- Kept current evidence bounded: compiler and current action-evaluation
  mechanisms are recorded as demonstrated; general temporal/process validity,
  scoped CIS invalidation, recovery, source-protocol conformance, controlled
  architecture comparisons, cross-domain reuse, and population validity remain
  partial or specified rather than claimed complete.
- Preserved step 3 as `typed-event/v0.2`, but made its acceptance depend on a
  row-by-row derivation from failure/proof obligations, field cardinality,
  migration, and native/OTel/MCP conformance fixtures. No event schema or
  runtime behavior changed in this pass.
- Deferred the final scenario portfolio. The production-change, oxygen, and
  co-scientist concepts are now explicitly candidates pending a proof-property
  coverage review; criteria distinguish compiler fixtures, runtime tests,
  benchmarks, and research-grade experiments.
- Updated `docs/Plan_conceptual.md` and `docs/Plan_technical.md` with the new
  gate and dated progress notes. Updated `agent.md` with TBD-17 through TBD-21
  and made the register the fifth mandatory living record.
- Open items were not silently resolved: indirect-B semantics, the final v0.2
  event contract, package ownership, adapter conformance mappings, CIS
  invalidation/recovery, executable manifest schema, architecture-distinction
  criteria, population thresholds, composite metrics, and scenario selection
  remain explicit in `PO-OPEN-01` through `PO-OPEN-10`.
- Validation for this documentation-only pass: Markdown structure/link and
  identifier-reference review; `git diff --check` clean; strict nABDICO check
  **27 rules, 0 failures, 0 link gaps**. Full pytest collected 112 tests:
  **103 passed, 9 failed** on pre-existing legacy-layout/compatibility drift
  (three tracked root-level rules coexist with the scenario-scoped corpus;
  stale 24/3-rule counts and golden; removed `inspect`; moved
  `scripts/validate_rules.py`). This is recorded rather than repaired here as
  `PO-OPEN-11` because no code/rule/test compatibility policy was authorized.
  `NABDICO_CHANGES_LOG.md` was intentionally not changed because no `nabdico/`
  core, rules, vocabulary, or registries were touched.

## 2026-07-10 - Repository architecture and terminal-operations audit

- Executed the user-supplied repository audit brief against the current
  checkout before making any architectural change. Read `agent.md`, traced the
  CLI/compiler/runtime/mapper code paths, inspected Git history, and ran the
  mandated full and focused checks.
- Verified the clean current baseline: Python 3.13.5, pytest 9.1.1; strict
  check reports 27 physical rule files, 0 failures, and 0 link gaps; focused
  tests confirm 103 passes and 9 legacy-layout/compatibility failures already
  registered as `PO-OPEN-11`.
- Reproduced the user's upstream vocabulary failure safely on a temporary copy:
  rerunning `scripts/scaffold.py` over a populated sandbox overwrites the newer
  actor-role/object vocabularies and makes 8 current scenario rules fail. A
  fresh empty target still validates its intended 11-rule minimal seed.
- Verified scenario scoping and its limitation: check/compile/graph selectors
  work for 11/7/6-rule folders, but `scenario.yaml` is not read; legacy
  `constitutional` and `operational` directories are therefore accidentally
  accepted as scenarios. Whole compile emits 27 records/24 unique rule IDs,
  while the graph collapses to 24 rule nodes.
- Ran deterministic evaluation of the stored public-benefits trace. The base
  empty seed yields 1 valid, 4 invalid, 3 not-evaluable events and 7
  divergences, contradicting the fixture's “happy path” description; tests
  prove an all-valid path only with a richer temporary seed.
- Used the browser-control skill for local web verification. Vite built
  successfully outside the restricted process sandbox; the mapper served at
  `http://127.0.0.1:5173/`, rendered the 24-rule committed snapshot, and its
  Document Disclosure selector showed 6 rules. The server was stopped after
  verification.
- Created the five requested deliverables:
  `docs/REPOSITORY_USER_GUIDE.md`,
  `docs/REPOSITORY_ARCHITECTURE_AUDIT.md`,
  `docs/SCENARIO_OPERATIONS_GUIDE.md`,
  `docs/TECHNICAL_DEBT_REGISTER.md`, and
  `docs/TERMINAL_COMMANDS.md`.
- Updated the conceptual plan only where documentation classification moved:
  public benefits is now explicitly treated as a runtime regression fixture;
  identity activation and document disclosure are explicitly treated as
  compiler/mapper demonstrations. No core, rule, vocabulary, registry, golden,
  or broad architectural change was made, so `NABDICO_CHANGES_LOG.md` was not
  changed.

## 2026-07-10 — Legacy cleanup, seed repair, and scenario manifest gate

- Archived the three duplicate root rules under `examples/legacy/root_rules/`
  and removed the obsolete `orp/` prototype, raw inspector, validation wrapper,
  obsolete compatibility tests, and Phase 2 status document.
- Added typed manifest-controlled discovery, safe/non-empty rule-set and role
  validation, unowned-directory and duplicate-ID gates, CIS manifest IDs, and
  `python -m nabdico.cli scenarios list diad-sandbox`.
- Repaired the stored public-benefits initial state; its happy trace now yields
  8 valid events, zero invalid/not-evaluable/residual events, zero divergences,
  and satisfied obligations. Regenerated only the state happy-path golden.
- Made scaffold refuse non-empty targets unless `--force` is explicit and added
  focused manifest/scaffold regressions.
- Verification: strict check 24/0/0; 122 tests pass; mapper regeneration/build
  and final diff/golden checks recorded with this maintenance pass.

## 2026-07-10 — Scenario portfolio design pass (six-rung nested ladder)

- Authored `docs/SCENARIO_PORTFOLIO_v0.1.md`: a proposed six-rung scenario
  portfolio (scoped MCP case operation → semantic expense gate → version-bound
  production change → federated procurement marketplace → oxygen coordination
  network → co-scientist lab handoff), reconciling
  `scenario_brainstorming.md` with `Plan_conceptual.md` §5–§7 and scoring the
  rungs against the proof-obligations register §4.6 coverage rule.
- Key design decisions recorded there: invoice financing rejected as flagship
  in favor of the oxygen network (MVP-line domain alignment, funding posture,
  claim-boundary risk), with a full rejection/absorption record for the other
  brainstormed candidates; a mechanical scenario-nesting contract (graduation
  contract, `cis_imports` manifests, downward test pressure); and a layered
  agent-definition system (`agent-definition/v0.1`: principal → position →
  agent instance → mandate → session) that generalizes the current
  actor/capability registries without breaking them.
- Nine capability gaps recorded (§7 of the doc) instead of weakening
  specifications; TBD-14/15/21 and PO-OPEN-07/09 respected as open — the
  portfolio is a proposal awaiting user adoption before PO-OPEN-09 closes.
- Design-only pass: no `nabdico/` core, rules, vocab, or registries touched,
  so `NABDICO_CHANGES_LOG.md` unchanged. Plan_conceptual §9 item 2b annotated
  as partial.

## 2026-07-10 — P1 build pass: `delegated_case_operation_v0` rule set

- User adopted `docs/SCENARIO_PORTFOLIO_v0.2.md` (supersedes v0.1) and asked
  for the plan to be implemented by building the rule sets; executed Step 1 of
  the build order (P1) — later rungs are sequential on P1 and on capability
  gaps (CIS import manifests for P2, typed-event/v0.2 for P3).
- Ran the statement-translation skill, then encoded 6 rules, 12 new condition
  labels, 3 CIS module manifests (`mandate_scope_validity_v0`,
  `session_scope_validity_v0`, `action_provenance_v0`), registry rows, the
  scenario manifest with three seed states, and 5 trace fixtures (happy path +
  4 required mutations).
- Runtime bindings added (reviewed adapters + reducers); see
  `NABDICO_CHANGES_LOG.md` (same date) for the full change record.
- Verified: strict check 30/0/0; 122 tests green; evaluator runs on all five
  traces produce the designed verdict matrix, including the
  technically-successful-invalid-write divergence (P1 mutation 10) and the
  intentional not_evaluable provenance gate (TBD-15 evidence).
- Left open: P1 graduation (MCP-derived paired fixtures, replay equivalence,
  module freezing) blocked on TBD-14/TBD-15; session-reuse and
  revocation-latency mutations need session/mandate ids on events
  (typed-event/v0.2); `cis_imports` manifest support (capability gap 1) is the
  gate before P2 authoring.

## 2026-07-11 — OTel GenAI semantic-conventions integration plan

- Analyzed `open-telemetry/semantic-conventions-genai` (fetched 2026-07-11)
  against `docs/Plan_conceptual.md`, `docs/Plan_technical.md`, and
  `docs/DIAD_OTEL_INTEGRATION_PATHWAY.md`: confirmed agent/workflow/tool span
  operations, MCP client/server conventions with `params._meta` propagation,
  inference/evaluation events, duration+token metrics, and the 30+-library
  mock-server compliance harness; everything Development status, no tagged
  release (pin-and-manifest required).
- Authored `docs/OTEL_Semantic_Plan.md` v0.1: repo-verified gap analysis,
  six adopted decisions (D-1–D-6), explicit open decisions (TBD-14 dual
  indirect-object hedge, TBD-16 `nabdico/telemetry/` recommendation pending
  user confirmation), and an eleven-item checkbox work plan (WP-1
  specification lock → WP-11 deferred live pipeline) cross-referenced to
  PO-OPEN-02/04 and P1 graduation.
- Annotated the master ledgers with dated ◐ notes: Plan_conceptual §2 item 1
  (TBD-14), §4 typed-event item, §9 item 3; Plan_technical companions header,
  TBD-16 packaging item, §2 proof-obligation gate, §9 OTel-first section.
- Docs-only pass: no `nabdico/` core, rules, vocab, or registries touched, so
  `NABDICO_CHANGES_LOG.md` unchanged. TBD-14/15/16 remain open — surfaced,
  not resolved.

## 2026-07-11 — OTel harmonization opportunities register

- Added `docs/harmonization_opportunities_OTEL.md`: a working register of
  existing DIAD/nABDICO concepts that overlap with OTel GenAI/MCP semantics.
  It classifies mappings as adopt, reframe, retain, or defer; proposes only
  candidate v0.2 naming improvements; and explicitly preserves institutional
  grammar, authority, CIS, verdict, and canonical-state semantics as
  DIAD-owned.
- Docs-only pass: no `nabdico/` core, rules, vocab, registries, or runtime
  contract changed. The document keeps TBD-14/15/16 and PO-OPEN-01 through
  PO-OPEN-04 open.

## 2026-07-11 — OTel plan tightening pass + WP-1/WP-3 groundwork (safe slice)

Scope deliberately limited to clear, non-breaking gains: docs, new fixtures,
one new self-contained test, ledgers. No `nabdico/` code, no schema freeze,
no evaluator/state change, no live SDK/Collector work.

**Done:**

- Tightened `docs/OTEL_Semantic_Plan.md` (status bumped v0.1 → v0.2) with six
  new decisions, D-7–D-12, closing the gaps the user's assessment identified:
  - **D-7** — explicit verdict vocabulary mapping: internal
    `valid`/`invalid`/`not_evaluable`/`not_applicable`/`residual_unclassified`
    stays canonical and unrenamed; `compliant`/`violation`/`indeterminate`
    exist only in output projections, with a full mapping table.
  - **D-8** — compatibility strategy: v0.2 keeps a flattened evaluator-facing
    projection; the evaluator is not rewritten for nested fields.
  - **D-9** — two-stage deduplication (normalize via a static
    operation-precedence table, then select, then rule-match), replacing the
    circular "highest rule-matching span" wording.
  - **D-10** — `raw_ref` frozen as a string format (`sha256:<hex>`) only; the
    content-addressed store (interface, retention, privacy) is new open item
    **TBD-17**, gating WP-4 ingestion of non-fixture data.
  - **D-11** — per-rule evidence profiles recognized as a rule-language change
    and split out as new open item **TBD-18**; rules unchanged until then.
  - **D-12** — WP-7 (DIAD telemetry emission) and WP-10 (metrics) re-gated on
    WP-8 green (equivalence proof), same hard gate as WP-11.
  Correction notes appended (never deleted) at D-6, WP-5, WP-7, WP-9, WP-10;
  TBD-17/TBD-18 registered in §7.
- **WP-1 groundwork:** created `docs/otel_compatibility_manifest.yaml` —
  upstream `open-telemetry/semantic-conventions-genai` pinned at commit
  `63f8200eee093730ce845d26ce2aafb621b0807e` (2026-07-08, verified via GitHub
  API on 2026-07-11), plus the exact span/MCP/event/metric attribute lists
  relied on and per-fixture required-attribute declarations. Placed in
  `docs/`, not `nabdico/telemetry/`, so packaging decision TBD-16 stays open.
- **WP-3 groundwork (2 of 8):** committed draft offline OTLP-JSON fixtures
  `tests/fixtures/otlp/execute_tool.json` and
  `tests/fixtures/otlp/mcp_client_server_pair.json` (paired CLIENT/SERVER
  spans, shared `mcp.session.id`, server parented on client). Both carry a
  `_fixture` draft header referencing the manifest and pin.
- Added `tests/test_otel_manifest.py` — self-contained drift test (stdlib +
  yaml only, no nabdico import): manifest well-formed, pin present, fixture
  set in sync with the manifest, required attributes present per span, MCP
  pair coherent.

**Verified:**

- `python -m pytest tests/test_otel_manifest.py -q` → 5 passed.
- `python -m pytest -q` → 127 passed (122 pre-existing unchanged — zero
  runtime impact).

**Left open (not silently resolved):**

- TBD-14 (indirect B), TBD-15/WP-2 (`typed-event/v0.2` draft — gated on
  PO-OPEN-02/PO-OPEN-04 and user sign-off), TBD-16 (packaging — WP-4 blocked),
  new TBD-17 (raw OTLP store) and TBD-18 (evidence-profile rule-language
  change); remaining six WP-3 fixtures wait on the v0.2 shape and D-9 policy.
- `NABDICO_CHANGES_LOG.md` intentionally not updated: no `nabdico/` core,
  rules, vocab, or registries touched this pass.

## 2026-07-11 — HTML project landing page (non-technical documentation)

- Created `HTML/index.html`: a self-contained project landing page for a
  policy-research audience with three tabs — Overview, Methodology (nABDICO
  grammar, vocabulary/registries, verdict vocabulary, two-tier state, CIS,
  OTel evidence boundary), and Demo (the architecture as built).
- The Demo tab is grounded in real repository artifacts, not mock-ups: the
  pipeline diagram names actual paths (`diad-sandbox/`, `nabdico/frontend`,
  `nabdico/runtime/evaluator.py`, `state.py`); the case walkthrough embeds the
  real `public_benefits_v0` traces, and the verdicts shown (happy path 8
  valid; `no_approval` mutation 6 valid / 1 invalid under PBE-07 with failed
  condition `valid_approval_exists_in_canonical_record`, failed components
  C+D, divergence with state hashes) were produced by running
  `nabdico evaluate` on 2026-07-11.
- Added an `html-landing` entry to `.claude/launch.json` (static
  `python -m http.server 8642 --directory HTML`) for previewing.
- Verified in the browser preview: tab switching, pipeline stage selection,
  compliant/broken run toggle, auto-opened invalid verdict panel, two-ledger
  chips (canonical refuses evt-008), divergence card; zero console errors.
- Documentation-only pass: no `nabdico/` core, rules, vocab, or registries
  touched, so `NABDICO_CHANGES_LOG.md` unchanged.

## 2026-07-11 — Mapper V0.2 P0–P1 implementation

- Added a static compiler-owned `mapper-bundle/v0.2`, its CLI generator and
  freshness check; regenerated the mapper payload for all 30 compiled rules.
- Reworked the mapper around Scenario Home, Policy Map, actor responsibility
  dossiers, manifest-backed CIS lifecycle cards, and a shared rule dossier.
  Removed browser-side CIS/object inference.
- Reordered Nested Statement Network layout to Actor → Deontic → Aim →
  Conditions → Object/entity → Or else; only compiler-declared components are
  rendered.
- Verified bundle exporter tests (2 passed), bundle freshness check, and Python
  syntax. Mapper Vite/Vitest production validation remains environment-blocked:
  esbuild cannot spawn inside the sandbox, and elevated execution was declined.
- Follow-up repair: wrapped routed mapper views in a recovery boundary and made
  CIS cards/dossiers tolerate sparse or older bundle module records, preventing
  a Policy Map render failure from blanking the application.
- Corrected the actual Policy Map failure: a `&&`/`||` precedence error in the
  CIS module filter evaluated `module.used_by` for null/sparse entries. The
  filter now returns early and has a regression test for null and legacy data.
