# Day 14 — Full Repository Checkup

**Date:** 2026-07-02 · **Branch:** `Mapper` · **Tests:** 24/24 passing · **Rules:** 20 compiled, 0 failures, 0 link gaps

This is a point-in-time audit of the whole repository: what exists, how each
piece relates to the others, how the successive rounds of work produced the
current state, and where the risks are. No code was changed for this document.

---

## 1. What this project is

The **DIAD Sandbox** (Digital Institutional Analysis and Development) turns
natural-language institutional rules into **nABDICO** — an execution-oriented
profile of Institutional Grammar (ABDICO/nADICO/IG 2.0) — so that agent
behaviour can eventually be *evaluated against institutions* from typed event
traces. The governing documents are:

- **`agent.md`** — the orchestrator manual: the component grammar (n-A-B-D-I-C-O),
  the sentence→rule transformation procedure, the rule file format, the folder
  invariants ("vocabulary is law", provenance mandatory, passive-first), and
  the open-decision register (§10) that must not be silently resolved.
- **`DIAD_Technical_MVP_Roadmap_v0.1.md`** — the five-phase build plan. Its
  single leverage point: freeze **two contracts** in Phase 1 (the `CompiledRule`
  IR and the `TypedEvent` contract) and let every later phase bind to them.

The five phases: **P1** parser/schema/IR → **P2** map layer → **P3** trace
evaluator → **P4** Docker/telemetry → **P5** agents/isolation.

---

## 2. Where we are against the roadmap

| Phase | Roadmap deliverable | Status today |
| --- | --- | --- |
| **1 — Parser, schema, skeleton** | YAML→AST→resolve→typecheck→IR; vocab/registries; CLI; 10-rule corpus; golden tests | ✅ **Done and exceeded.** Full compiler pipeline, 20-rule corpus (10 roadmap core + boundary guard + 9 demo), CLI `check/compile/graph`, 24 tests with goldens. Contracts versioned (`compiled-rule/v0.1`, `typed-event/v0.1`). |
| **2 — Map layer (INA mapper)** | Read-path graph render, **FastAPI model server**, **editing path** (map ⇄ YAML), B-object inspector | 🟡 **Read-path done, rest not started.** Three read-only React Flow viewers over compiled JSON. No model server — data flows through a regen script, not an API. No editing, no round-trip, no B inspector. |
| **3 — Trace → evaluation** | Event-sourced state, rule index, evaluation loop, failure attribution, metrics, `replay/report` | ❌ **Not started.** The IR carries everything the evaluator needs (guards, failure attribution, metrics, state effects), and every compiled component is now addressable — but nothing consumes events yet. |
| **4 — Docker + telemetry** | Containers, OTel, normaliser, bus | ❌ Not started (correctly deferred). |
| **5 — Agents + isolation** | Agents, tool gateway, k8s namespaces | ❌ Not started (correctly deferred). |

**Net position:** solidly through Phase 1, roughly one-third into Phase 2, with
one deliberate deviation: instead of the roadmap's Phase-2 model server, effort
went into **richer compiled artifacts** (`expanded_edges`, the global component
graph) that serve both the mapper *and* the future Phase-3 evaluator. That is a
defensible trade — it deepens the frozen-contract seam rather than adding a
service — but the Phase-2 "editing path" and "one model, two views" promise
remain entirely unbuilt.

---

## 3. How every piece relates: the pipeline

Everything in the repo is a stage of, an input to, or a view over one pipeline:

```
agent.md (grammar + procedure)          ← the constitution of the repo itself
        │ governs authoring
        ▼
diad-sandbox/vocab/*.yaml               ← controlled vocabularies ("vocabulary is law")
diad-sandbox/rules/**/*.yaml            ← 20 rule files, one statement each, with provenance
diad-sandbox/registries/*.yaml          ← scenario binding (actors/objects/capabilities)
        │
        ▼  nabdico/frontend/load.py       YAML → pydantic RuleAst (structural errors)
        ▼  nabdico/frontend/resolve.py    names checked against vocab (A/B/I/C only)
        ▼  nabdico/frontend/typecheck.py  profile conformance, decomposed C, provenance
        ▼  nabdico/compiler.py            LINKING: condition→constitutive-rule index,
        │                                 emit_<x>→activation event index — both gated
        │                                 through the condition registry; misses become
        │                                 LinkGaps, never silent edges
        ▼  nabdico/ir/lower.py            RuleAst → CompiledRule:
        │                                   guard / norm / consequence / runtime /
        │                                   failure_attribution / metrics / source
        │                                   + map_edges          (legacy flat graph)
        │                                   + component_links    (condition → rule id)
        │                                   + expanded_edges     (endpoint-enriched,
        │                                     stable ids, interface + derivation)
        ▼  nabdico/ir/graph.py            ComponentGraph: global shared-vocabulary
        │                                 nodes + nested statement containers with
        │                                 component children + gaps (queryable)
        ▼  nabdico/cli.py                 check | compile | graph
        ▼  map/regen-data.py              writes map/src/data/{rules,view,graph}.json
        │                                 (full library or a views/*.yaml subset)
        ▼  map/ (React + React Flow)      three READ-ONLY viewers:
             transform.js → RuleGraph          "Component Network"   (global graph)
             statementTransform.js → StatementGraph  "Component Level Network"
             nestedTransform.js → NestedGraph  "Nested Statement Network"
                                                (containers + component child nodes)
```

Key structural facts about this pipeline:

- **The compiler owns institutional semantics; the frontend only renders.**
  Cross-rule links (`component_condition`, `event_activation`) are computed once
  in `compiler.py` and serialized twice (legacy `map_edges`, enriched
  `expanded_edges`). The mapper never re-derives condition matching — the
  endpoint metadata (stable ids like
  `rule::PBE-07::C.execution::valid_approval_exists_in_canonical_record`,
  `interface: resource|event_condition|workflow`, `derivation.mode:
  explicit|compiled`) is consumed as-is. Even the red "file being worked on"
  styling reads compiled B-endpoint properties, not label heuristics.
- **The two frozen contracts are real and tested.** `CompiledRule`
  (`nabdico/ir/model.py`) and `TypedEvent` (`nabdico/events/model.py`) are
  pydantic models with version fields; golden files pin the full compiled
  output; a test proves old JSON without `expanded_edges` still validates.
- **Views are filters, not forks.** `diad-sandbox/views/*.yaml` list rule ids;
  `regen-data.py` compiles the *whole* sandbox and filters output. One model,
  many demo lenses (identity, payment, boundary, simple-activation, document
  disclosure).
- **The rest of the repo is scaffolding and reference.** Root `scaffold.py`
  regenerates a sandbox; `validate_rules.py` is a thin wrapper over
  `check_sandbox`; root YAML files are authoring templates;
  `INA-Mapper-Raw/` is a vendored *design reference only* (its container/child
  node pattern was deliberately adapted, per
  `docs/COMPONENT_LEVEL_NETWORK_COMPARISON.md`, into our nested view — nothing
  is imported from it).

### Inventory at a glance

| Area | Contents | Role |
| --- | --- | --- |
| `agent.md`, `AGENTS.md`, `README.md` | Orchestrator manual, contributor guide | Governance |
| Root `*.yaml`, `scaffold.py`, `validate_rules.py` | Templates + sandbox generator + legacy validator | Authoring/bootstrap |
| `nabdico/` (10 modules) | frontend passes, IR + lowering + graph, events contract, compiler, CLI, exceptions | **The product** |
| `diad-sandbox/` | profile, 8 vocab files, 20 rules (3 constitutional + 8 PBE + 9 demo across 2 demo scenarios), 3 registries, 1 scenario, 3 architecture profiles, event schema, 5 views | **The data** |
| `map/` | Vite/React app, 3 viewers, regen pipeline, generated JSON | Phase-2 read path |
| `tests/` | 24 tests + 2 golden files | Regression net |
| `docs/` | MAPPER_VIEWS, COMPONENT_LEVEL_NETWORK_COMPARISON, this file | Working docs |
| `ACTION_LOG.md`, `NABDICO_CHANGES_LOG.md` | Session log; dated core-change ledger | Audit trail |
| `INA-Mapper-Raw/` | Third-party mapper source | Reference only |

---

## 4. How consecutive changes led here

The git history is short (7 commits) but each step is legible, and the two log
files fill in the rest:

1. **`a31952b` Initial commit — the skill package.** `agent.md`, templates,
   `scaffold.py`, `validate_rules.py`. At this point the repo was a *manual*,
   not a system.
2. **Phase 1A (per `ACTION_LOG.md`).** The `nabdico/` package: load → resolve →
   typecheck → lower, versioned `CompiledRule` and `TypedEvent`, CLI, first
   3 rules, 6 tests. `validate_rules.py` became a compatibility wrapper.
3. **Phase 1B.** Corpus grown to 11 (PBE-01..08 + 3 constitutive/boundary),
   registries populated, and — decisively — the compiler learned **component
   linking** (`constituted_conditions`, `component_links`, `map_edges`). This
   is the moment institutional nesting became machine-readable.
4. **`8ae0ab7`–`27309ac` INA example + `map/`.** The React Flow visualizer over
   compiled JSON, deliberately read-only and backend-free. The mapper's first
   form: one global component network.
5. **`d2ef975` PowerShell fix.** A real Windows lesson encoded in tooling:
   PS 5.1's `>` writes UTF-16 and breaks Vite, hence `regen-data.py`.
6. **`5167077` mapper scenarios.** View manifests + the 3-rule
   `simple_identity_activation` demo, taking the corpus to 14, plus the
   generated `event_activation` (emit → activation) edge type.
7. **`004b6c9` compare ina / `19f3280` "not done".** The gap analysis
   (`docs/COMPONENT_LEVEL_NETWORK_COMPARISON.md`) concluding that INA's nested
   component graph was structurally superior, and specifying expanded endpoint
   metadata. The commit name "not done" is accurate: it was a spec, not an
   implementation.
8. **Uncommitted work on `Mapper` (this week, logged in
   `NABDICO_CHANGES_LOG.md`).** Two rounds:
   - **Addressable component endpoints.** `expanded_edges` on every rule,
     registry-gated linking with surfaced `LinkGap`s, the global
     `ComponentGraph` + `nabdico graph` CLI, the "Nested Statement Network"
     viewer, and 12 new tests. This *implemented* the comparison doc's
     recommendation — with `derivation.mode` chosen over INA's `driven_by`.
   - **The document-disclosure demo.** 6 layered statements (4 operational
     chained by emit→activation, 2 constitutive institutions), object-oriented
     B files with `canonical_status: in_progress` rendering **red** in all
     three viewers, topological workflow ordering in the nested view. Corpus:
     14 → 20.

The through-line: each round pushed institutional structure **downward into the
compiler** (linking → endpoint metadata → properties) so that views stay thin.
That is exactly the anti-rework posture the roadmap prescribes.

---

## 5. Current state, in numbers

- **Rules:** 20 total — 3 constitutional (session, approval, boundary) + 8 PBE
  operational + 9 demo (3 identity-activation, 6 document-disclosure, incl. 2
  demo-constitutive). `collective_choice/` is empty.
- **Vocab:** 8 files; `condition_classes` has grown to ~60 entries.
- **Compiled output:** every rule carries `map_edges` (backward compatible,
  golden-pinned) + `expanded_edges`; full-library component graph = 157 nodes /
  87 edges / 0 gaps.
- **Viewers:** 3, all verified in-browser this week; active generated view is
  `document_disclosure_demo` (6 rules, 3 red in-progress files).
- **Tests:** 24 passing (corpus determinism, goldens, linking, gap surfacing,
  global-graph query, demo component-level links, event contract).
- **Working tree:** ~25 modified/untracked files on `Mapper` — the entire
  expanded-edges + disclosure-demo effort is **not yet committed**.

---

## 6. Potential problems

Ordered roughly by how much they could hurt later phases.

### Semantic / architectural

1. **`O` (consequences) is a validation blind spot.** `resolve.py` checks
   A/B/I/C names against vocab, but consequence actions are never checked
   against `consequence_classes`. Demo rules already use `emit_*` and
   `log_violation`, none of which exist in the vocabulary — they pass silently.
   Since `emit_<x>` strings *drive generated workflow edges*, a typo in an emit
   action silently drops an edge instead of failing. "Vocabulary is law" has a
   carve-out nobody decided on (relates to TBD-03: O as label vs statement).
2. **Event-index "first wins" is order-dependent.** `_event_index` maps an
   activation condition to the *first* rule that declares it, in file-glob
   order. Two rules sharing an activation condition (e.g.
   `identity_verification_requested` in both PBE-03 and DEMO-VERIFY-IDENTITY)
   would route an emit chain to whichever file sorts first. Latent today (no
   emit targets a shared condition) but it is unstated semantics that Phase 3
   will trip over — the evaluator must match *all* candidates, not the first.
3. **Demo rules live inside the canonical corpus.** 9 of 20 rules are mapper
   demos, sharing one vocabulary and one global graph with the "real"
   public-benefits institution. The full-library graph and any corpus-wide
   metric now mix three worlds. Views filter the *mapper*, but nothing scopes
   the *compiler or future evaluator* to a scenario. A `scenario ↔ rule-set`
   binding (the `scenario.yaml` `rule_set:` field exists but nothing reads it)
   will be needed before Phase 3 metrics mean anything.
4. **Condition classes are a flat, untyped, fast-growing list.** One list holds
   event-like conditions (`payment_release_requested`), state predicates
   (`identity_verified`), constituting properties (`no_open_privacy_hold`), and
   constituted conditions (`valid_approval_exists`). The evaluator will need to
   know which are event-matched vs state-reconstructed vs entity-backed; that
   typing does not exist and retrofitting it over 60+ entries gets harder each
   week.
5. **Object property values are uncontrolled.** The red-file feature keys off
   `canonical_status: in_progress`, a free-text value no vocabulary or
   validator constrains (TBD-07 defines the property *keys*, not value sets).
   A rule writing `in-progress` or `wip` would silently render blue.
6. **Roadmap Phase-2 divergence is real debt, not just sequencing.** The
   mapper's data path (subprocess → JSON files → static import) is fine for a
   read path but is *not* the roadmap's "map talks only to the model server
   which owns the one model". When editing arrives, `regen-data.py` and the
   static imports get replaced, and view/state handling moves server-side.
   Currently three generated JSON files are committed and change with every
   regen (the active view is whatever was generated last — right now the
   disclosure demo), which will produce noisy diffs until a server exists.

### Consistency / drift

7. **`agent.md` §6.1 vs the repo rule.** The manual's worked boundary example
   binds `object_class: protected_registry`; the actual `CONST-BOUNDARY-001`
   binds `protected_internal_resource` (both exist in vocab). Known, flagged in
   tests and the change log, still unresolved — the manual and corpus disagree
   about a worked example.
8. **Stale documentation in several places.** `map/README.md` still says
   "11-rule library" (it's 20) and documents `component_condition` as red —
   true in the network view's edge table but the statement/nested views draw it
   green. `AGENTS.md` still claims "There is no formal test suite yet" and "No
   Git history is available" (both false). Root `README.md` quick-start
   references `scripts/scaffold.py` / `scripts/validate_rules.py` — the scripts
   live at repo root. `ACTION_LOG.md` stops at Phase 1B; the two most
   significant rounds since (mapper views/expanded edges/disclosure demo) are
   only in `NABDICO_CHANGES_LOG.md` and git-uncommitted state.
9. **`map/SOURCES.md` is missing.** `INA-Mapper-Raw/Agent-README.md` says
   approved extractions from the reference codebase are documented in
   `map/SOURCES.md`; that file does not exist. Since we consciously adapted
   INA's container/child pattern and their statement-box look, the provenance
   promise is unmet.
10. **Two template sets drift.** Root templates (rich, commented) vs
    `diad-sandbox/templates/` (skeletal). Neither knows about fields the corpus
    now uses (`constituted_conditions`, `mechanism_type`, `on_compliance`
    emits, `workflow_stage`), so "copy a template, never hand-type" produces
    rules missing the fields the linking layer keys on.
11. **Registries are unvalidated.** `resolve.py` validates rules only.
    `actor_registry`/`object_registry`/`capability_registry` values (e.g.
    `direct_object_kind: registry` on the protected resource, capability
    tuples) are never checked against vocab, and nothing yet cross-checks that
    capability entries reference registered actors/objects. Fine now; Phase 3's
    rule index will consume these, so drift will surface as wrong verdicts.

### Hygiene

12. **The entire current milestone is uncommitted.** All expanded-edge, graph,
    nested-view, and disclosure-demo work sits in the working tree on branch
    `Mapper` whose last commit is literally named "not done". One crash or
    careless reset loses two logged work-sessions.
13. **`LinkGap`s don't fail `nabdico check`.** Gaps are surfaced via
    `compile_sandbox_detailed`/`graph` output, but the CI-style command
    (`check`) neither prints nor fails on them. A future unregistered condition
    match would be visible only to someone who looks at the graph JSON.
14. **No CI runner.** Phase 1's done-criterion "`nabdico check` runs clean in
    CI" is met in spirit (tests + golden files) but no workflow executes them
    automatically.
15. **Windows line-ending noise.** Repeated CRLF/LF warnings on generated and
    hand-written files; no `.gitattributes` to pin text normalization, in a
    repo that already had one UTF-16 encoding incident.

---

## 7. Sensible next steps (smallest first)

1. **Commit the milestone** (and consider making `ACTION_LOG.md` current).
2. **Close the O-validation hole**: either add emit/violation actions to
   `consequence_classes` and validate O in `resolve.py`, or record explicitly
   (per §10 discipline) that O stays unvalidated until TBD-03 is resolved.
3. **Fix the cheap doc drift**: map/README counts and colors, AGENTS.md test
   claim, README script paths, create `map/SOURCES.md`, reconcile agent.md §6.1.
4. **Add a scenario→rule-set boundary** (even just a manifest the compiler can
   filter on) before the corpus mixes further.
5. **Make `nabdico check` report LinkGaps** (warning or failure — decide).
6. **Add CI** (pytest + `nabdico check` + golden diff) — it is one small file
   away given the tests that already exist.
7. Then return to the roadmap: Phase 2's model server *or* a deliberate,
   written decision to defer editing and proceed to Phase 3's evaluator on the
   now-addressable IR (the stronger candidate, given how much of the IR already
   anticipates it).

---

## Bottom line

Phase 1 is genuinely finished and battle-tested; the frozen contracts held
through two additive extensions exactly as the roadmap intended. The mapper is
ahead of the roadmap on rendering (three viewers, component-level endpoints,
scenario views) and behind it on architecture (no model server, no editing).
The most valuable recent shift is invisible in screenshots: institutional
linkage now lives in the compiler as *addressable, registry-gated, typed
component endpoints* — which is precisely the substrate the Phase-3 evaluator
needs. The main threats are not in the code that exists but in the seams:
unvalidated consequences, demo/corpus mixing, order-dependent event linking,
and documentation that lags the system it describes.
