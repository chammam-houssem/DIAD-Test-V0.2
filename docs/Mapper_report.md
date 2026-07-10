# Mapper Report

**Date:** 2026-07-03 · **Branch:** `reorganization` · **Tests:** 32/32 passing
(`python -m pytest -q`) · **Rules:** 24 compiled, 0 failures, 0 link gaps

> **Note (2026-07-10):** This is a dated mapper-subsystem status report; the
> mapper was not touched by the later runtime work, so it is kept as-is. Two
> docs it cites — `docs/Day14.md` and `docs/REORGANIZATION_REPORT_2026-07-03.md`
> — were removed in the 2026-07-10 doc audit (preserved in git history; their
> content lives in `NABDICO_CHANGES_LOG.md`). Those citations below are
> historical references, not live links. For the current repo state see
> `README.md`, `docs/nABDICO_State_Phase3.md`, and `NABDICO_CHANGES_LOG.md`.
> Note also that the test count (32) predates the runtime work — the suite is
> now 107; the mapper-relevant numbers in this report are unchanged.

This is a living status document for the mapper (`map/`) and the compiler
substrate it renders (`nabdico/`, `diad-sandbox/`). It compares the current
codebase against the goals recorded in [`fix_mapper.md`](fix_mapper.md) —
the design note written when `INA-Mapper-Raw/` was vendored, studied, and
then deleted — and records what has actually landed since. Update this file
(don't replace it) the next time mapper work happens; keep old dated entries
if the report grows long enough to need history.

---

## 1. Scope of `fix_mapper.md` vs. what has been implemented

`fix_mapper.md` documents two things INA-Mapper-Raw did well and proposes,
**as a design note only**, how they might map onto our system in a deferred
Phase-2 "editing path." Its own §3.3 is explicit: *"no code in `map/src/`
should be changed as a result of this document."* So the correct comparison
is not "did we build INA's editor" (we were told not to) but "how much of the
groundwork the note calls out has since appeared anyway, and is the read-only
boundary still holding."

| `fix_mapper.md` idea | Status | Evidence |
| --- | --- | --- |
| §1 Draggable component nodes nested inside statement containers (`parentId`/`extent: "parent"`) | ✅ **Implemented**, independently of the design note's Phase-2 framing | `map/src/lib/nestedTransform.js` produces exactly this subflow shape; `NestedGraph.jsx` now sets a **mutable node/edge state** (via `@xyflow/react`'s `useNodesState`/`useEdgesState` or equivalent, wired through `onNodesChange`), so component chips and statement containers are genuinely draggable and resizable — the note's item 1 (`draggable: false` removed, a real node-state store added) is done. |
| §3.2 item 2 — position divergence preserved across data reloads | ✅ **Implemented, but via a different mechanism than proposed** | Instead of INA's node-object merge-on-reload (`applyStatementsChanges`), the mapper persists positions in `localStorage` keyed by active test structure via `map/src/lib/layoutPersistence.js`. Reloading `rules.json`/`graph.json` doesn't merge positions back into a compiled node object — it's a separate client-side layer, closer to INA's whole-project JSON persistence idea (§1, "Persistence") than to its live-store merge idea. |
| §3.2 item 3 — persistence layer | ✅ **Implemented** (client-side only, as anticipated) | `layoutPersistence.js` — `localStorage`, keyed by test-structure id, exactly the simplest option the note flagged as sufficient for us. No YAML/compiler round-trip; positions never touch `diad-sandbox/` or generated JSON, so the read-only boundary is intact. |
| §1 Re-routing edges after drag (libavoid-js Web Worker, orthogonal routing) | ❌ **Not implemented** | No worker, no `libavoid`/orthogonal-routing dependency in `map/package.json`. Cross-rule edges in the nested view render as direct/faint bent lines from CSS, not computed obstacle-avoiding polylines. Correctly the lowest-priority item per the note itself ("could be deferred further even after dragging itself is added"). |
| §1 Auto-layout (ELK) as a separate opt-in pass | 🟡 **Partially implemented, different shape** | There is a "Reset layout" control (per `map/README.md`'s Nested-view controls) that restores the deterministic generated layout — the equivalent of INA's "Reset auto layout." There is no ELK/hierarchical re-layout algorithm; the deterministic layout is the transform's own layered/decision-tree layout (`nestedTransform.js`), not a pluggable layout engine. |
| §2 Rule-authoring table view (TanStack Table, Zod schema, CSV/XLSX/JSON upload) | ❌ **Not implemented** | No `/statements`-equivalent route, no table component, no upload path. All three mapper views remain read-only renderers over `map/src/data/*.json`; there is no write path back into `diad-sandbox/*.yaml`. This matches the roadmap's still-deferred Phase-2 "editing path (map ⇄ YAML)" per `docs/Day14.md` — nothing here contradicts the note's own scope statement. |
| §3.1 Hypothetical YAML-field-to-table-column mapping | ❌ **Not implemented** (correctly deferred) | Design note only; no form/table code exists to validate it against. |
| §3.2 item 1 — node state store separate from the derived transform memo | ✅ **Implemented** | `NestedGraph.jsx` no longer passes `nestedTransform(graph)`'s output straight through with no `onNodesChange`, as the note observed at the time of writing. It now owns mutable node/edge state, seeded from the transform once. |

**Net read on `fix_mapper.md`:** the note predicted three concrete gaps
(mutable node store, position-preservation-on-reload, a persistence layer)
needed before component chips could be "genuinely movable in the INA style."
All three have since been built — in a subsequent pass logged as the "Nested
mapper reactivity pass" in `ACTION_LOG.md` (2026-07-03) — via a
client-side-only design that keeps the mapper strictly read-only relative to
`diad-sandbox/` and generated JSON, exactly as §3.3 required. The rule-editing
table view (§2) and edge re-routing (§1's rerouting subsection) remain
unbuilt and are not currently scheduled; nothing in the current codebase
claims otherwise.

---

## 2. What else changed since the last full audit (`docs/Day14.md`, 2026-07-02)

`docs/Day14.md` is a dated point-in-time snapshot; it is not being rewritten
here, but several things it flagged as stale or missing have since moved:

- **Repository reorganization landed** (`79df529`, documented in full in
  `docs/REORGANIZATION_REPORT_2026-07-03.md`): rules moved to
  `diad-sandbox/rules/<scenario_id>/{constitutional,operational}/`, scenario
  manifests now name an executable `rule_set`, the compiler/CLI gained
  `--scenario` scoping, scripts moved to `scripts/`, templates moved to
  `templates/`, and `INA-Mapper-Raw/` was deleted (its useful ideas preserved
  in `fix_mapper.md`, `map/SOURCES.md`, and
  `docs/COMPONENT_LEVEL_NETWORK_COMPARISON.md`).
- **A fourth viewer shipped: "System Network (CIS overview)"** — not present
  at all in `Day14.md`'s inventory of three viewers. `map/src/components/SystemNetwork.jsx`
  + `map/src/lib/systemNetwork.js` render roles, institutional objects, and
  reusable "CIS coding modules" (constitutive facts + a synthesized
  "Permission Verified" boundary module) as a higher-level summary graph. It
  is now the **default tab** in `map/src/App.jsx`, ahead of the Component
  Level Network and Nested Statement Network.
- **The corpus grew from 20 to 24 rules**, entirely inside
  `simple_identity_activation_v0` (3 → 7 rules): three new constitutive "CIS
  foundation" rules were added (`CONST-IDENTITY-CLAIM-001`,
  `CONST-DELEGATION-001`, `CONST-ACTIVE-APPLICATION-001`, all citing source
  document *"DIAD CIS foundation demo"*), and the four operational rules were
  renamed `DEMO-* → OPS-*` and expanded (each `.yaml` grew from 37 to 46
  lines). Every doc that quoted rule counts for this scenario is now
  corrected in this pass (`docs/MAPPER_VIEWS.md`, this file).
- **A new runtime profile was introduced**: `diad-sandbox/profile/nabdico-runtime-v0.2.yaml`,
  `status: draft`, `purpose: cis_foundation_rule_examples`. It formally
  declares a `cis_model` block (`grouped_condition_vocab`,
  `reusable_constitutive_facts`, `inline_compositions` — all `true`;
  `fact_resolution_type_declared_on_fact` — `planned`) and a
  `consequence_model` block (`reusable_workflows: planned`,
  `simple_consequence_labels: true`, `nested_consequential_statements:
  planned`, `existential_consequences: true`). This is the first place the
  term **"CIS"** is defined in machine-readable form — see the open
  questions in §4 below, since the term is used but not spelled out in
  `agent.md`.
- **Test count grew from 30 (per the reorg report) to 32** — `pytest -q`
  passes 32 tests as of this report. `tests/test_phase1a.py` and
  `tests/test_scenarios.py` were both touched in the same commit that added
  the CIS foundation rules.
- **`nabdico/frontend/resolve.py` changed** (18 lines) in the same "mapper
  CIS update" commit — worth a follow-up read to confirm whether it's a new
  vocabulary check or a scoping fix; not reviewed line-by-line for this
  report.
- **The Nested Statement Network became genuinely interactive** (see §1
  table above): search/focus dimming, edge-class toggles (Dependencies /
  Event chains / Internal links), a right-side inspector, a MiniMap, and
  reset/fit/clear-layout controls were all added in the "Nested mapper
  reactivity pass" (`ACTION_LOG.md`, 2026-07-03), on top of the
  drag-and-persist mechanics discussed in §1.

---

## 3. Current numbers (verified this pass)

- **Rules:** 24 — 11 public-benefits + 7 simple-identity-activation (CIS
  foundation) + 6 document-disclosure. 0 compile failures, 0 link gaps
  (`python -m nabdico.cli check diad-sandbox`).
- **Tests:** 32 passing (`python -m pytest -q`).
- **Nested view (full library):** 24 statement containers, 189 component
  chips, 178 edges (measured directly via Node against the committed
  `nestedTransform.js` + `rules.json`/`graph.json` — see the corrected note
  in `map/README.md`, which previously quoted stale 20/165/153 figures from
  before the corpus grew).
- **Viewers:** 4 — System Network (CIS overview, default), Component Level
  Network, Nested Statement Network, plus the original Component Network
  (`RuleGraph.jsx`/`RuleList.jsx`, reachable via its own tab per
  `map/src/App.jsx`).
- **Test structures (views):** 5 named views + the synthetic "Full Rule
  Library" entry, all listed and rule-counted correctly as of this pass in
  `docs/MAPPER_VIEWS.md`.
- **Mapper editing status:** still fully read-only against `diad-sandbox/`
  and generated JSON. All drag/persist/search/inspector interactivity added
  since `Day14.md` is client-side browser state (`localStorage`), not a
  round-trip to YAML. This matches `docs/Day14.md`'s Phase-2 assessment
  ("read-path done, editing not started") — that line has **not** changed
  with this pass; only the read-path's interactivity has deepened.

---

## 4. Open questions about the CIS approach

> **Editor's note (2026-07-06):** question 1 below is resolved. CIS means
> **Compositional Institutional Semantics** — a project-local binding layer
> for composing nABDICO statements into reusable institutional modules, not a
> new grammar or engine. The authoritative definition, manifest schema, and
> non-goals live in `docs/CIS_DOCTRINE.md`. The remaining questions are
> addressed by the CIS-aware runtime plan (typed conditions shipped as
> `CompiledRule.condition_types`; reusable workflows live in
> `diad-sandbox/cis/workflows/` referenced via `O.consequence_scope: cis`).

These are genuinely unresolved as far as this pass could tell from the
codebase — the term "CIS" and its supporting model now appear in the runtime
profile and in three new rule files' provenance (`source.document: "DIAD CIS
foundation demo"`), but `agent.md` (the governing grammar manual) never
defines the acronym or its rules. Recording them here rather than guessing,
per the project's own "don't silently resolve open decisions" discipline
(`agent.md`'s open-decision register, referenced throughout `docs/Day14.md`):

1. **What does "CIS" stand for, and is it a new layer on top of nABDICO or a
   renaming of an existing concept?** `nabdico-runtime-v0.2.yaml` adds a
   `cis_model` block alongside the existing `context_model` and
   `consequence_model` blocks, but nothing in `agent.md` or the vocab files
   defines the term. Is this "Composite/Constitutive Institutional
   Statement," an IG 2.0 term of art, or a project-local coinage?
2. **How should reusable workflows be represented?** `consequence_model.reusable_workflows`
   is marked `planned` in the v0.2 profile — today `O.on_compliance`/`O.on_violation`
   are per-rule, single-effect blocks. Would a "reusable workflow" be a named,
   shared consequence template referenced by `rule_id` (like the constitutive
   fact pattern used by `CONST-IDENTITY-CLAIM-001` etc.), or a first-class new
   node type in the compiled graph?
3. **What is the distinction between facts, predicates, and events in this
   model?** The new constitutive rules use `constituted_conditions` (e.g.
   `valid_identity_claim_exists`) that read as boolean facts, `guard.activation_conditions`
   that read as events (`identity_review_completed`), and `constituting_properties`
   that read as predicates evaluated over some entity. All three currently
   live in the same flat, untyped `condition_classes` vocabulary — a gap
   `docs/Day14.md` already flagged (§6.2 "Condition classes are a flat,
   untyped, fast-growing list") before the CIS rules even existed. Does the
   CIS model intend to formally type these three categories, and if so, where
   — a new vocab file, a `kind:` field on each `condition_classes` entry, or
   something else?
4. **What does `fact_resolution_type_declared_on_fact` (currently `planned`)
   mean concretely?** Is this a per-fact `resolution_type` field (e.g.
   `state_dependent` vs `event_local`, mirroring `runtime.evaluation_type` on
   regulative rules) that would live inside each constitutive rule's YAML, or
   a separate resolver configuration?
5. **How do "inline compositions" (`cis_model.inline_compositions: true`)
   differ from the existing `n` (nesting) block's `component_level` nesting
   type**, which already lets one statement's condition list reference
   another rule's constituted condition? Is "inline composition" describing
   the same mechanism under a new name, or a distinct authoring pattern (e.g.
   embedding a full sub-statement inline rather than referencing it by
   condition label)?
6. **Should the System Network view's synthesized "Permission Verified"
   module (`map/src/lib/systemNetwork.js`'s `permissionModule()`) be treated
   as a preview of a first-class CIS "boundary module" type**, or is it
   presentation-only sugar with no compiler-side counterpart? Right now it is
   built purely in the frontend by pattern-matching `action_situation ===
   "data_boundary"` / capability-related text — nothing in `nabdico/`
   recognizes "boundary module" as a category, so if CIS intends this to be
   a real institutional category, the classification logic currently lives
   in the wrong layer (view, not compiler) per this project's own stated
   principle that "the compiler owns institutional semantics; the frontend
   only renders" (`docs/Day14.md` §3).
7. **Does grouping condition vocab (`cis_model.grouped_condition_vocab: true`)
   imply namespacing or hierarchy inside `diad-sandbox/vocab/condition_classes.yaml`**
   (which grew by 86 lines in the same commit that introduced the CIS
   rules)? If so, is that grouping expressed anywhere yet, or still
   aspirational alongside the other three `planned` fields in the profile?

None of these block current mapper work — the CIS foundation rules compile
cleanly and render correctly in all four viewers today. They matter for
whoever next extends the compiler or vocab to formally support the `planned`
fields in `nabdico-runtime-v0.2.yaml`, so that "vocabulary is law" continues
to hold once CIS-specific typing is added.

---

## 5. Bottom line

The mapper's read path is materially ahead of where `docs/Day14.md` left it:
a fourth "System Network" summary viewer exists, the Nested Statement Network
gained the interactive drag/search/inspector layer that `fix_mapper.md`
scoped out as future work — and built it, using a simpler client-side
persistence design than INA's rather than porting INA's store/merge
mechanism wholesale. The read-only boundary against `diad-sandbox/` YAML and
generated JSON is unbroken; nothing added since `Day14.md` writes back into
compiled data or rule source. The rule-authoring table view and edge
re-routing from `fix_mapper.md` §1–2 remain unbuilt, consistent with the
roadmap's still-deferred Phase-2 "editing path." The corpus grew by four
CIS-labeled constitutive/operational rules whose underlying "CIS" model is
now declared in a runtime profile but not yet defined anywhere in `agent.md`
or the vocab — the seven questions in §4 are the concrete unknowns that
declaration creates.
