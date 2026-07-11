# Mapper Evaluation Report V0.2

**Date:** 2026-07-11  
**Audience:** policy researchers using DIAD/nABDICO to understand, test, and compare institutional systems  
**Scope:** the current `map/` experience, its generated data boundary, and its fit with the current compiler, CIS, state, and passive-evaluator capabilities.

## Executive finding

The current mapper is a capable **static rule-structure viewer**, not yet a
credible policy-research workspace. It makes parts of the compiled grammar
visible, especially ABDICO components and constitutive dependencies, but it
does not help a researcher answer the questions the backend is now built to
answer: *What applies? Why? What happened? What has canonical force? What
failed, with what evidence? Which institutional design performs better?*

The primary V0.2 decision is therefore not to add another graph. It is to
make the mapper an **evidence-led institutional analysis surface** with the
map as one coordinated view. The suggested product name in this report is
**DIAD Policy Evidence Studio**; it can retain “Rule Map” as the name of its
map view.

There is also a release-blocking integrity issue: the live mapper’s “Full Rule
Library” contains **24 rules**, whereas `nabdico check diad-sandbox --strict`
currently validates **30 rules** with zero failures and zero link gaps. The
missing rules are `CONST-P1-MANDATE-001`, `CONST-P1-SESSION-001`, `DCO-01`,
`DCO-02`, `DCO-03`, and `OPS-P1-PROVENANCE-001`. A researcher must never be
asked to infer policy from a map that silently excludes part of the compiled
library.

## Assessment basis

This is an artifact and interface assessment, not a user study. Evidence
reviewed in this pass:

- The current three-tab app in `map/src/App.jsx`, its three views, transforms,
  styling, and data generator.
- A live local inspection of the System and Nested Statement views.
- Current compiler and runtime capability described in
  `docs/nABDICO_State_Phase3.md` and implemented in `nabdico/runtime/`.
- Current validation: 30 strict-checked rules, 127 collected Python tests, and
  a successful production mapper build. The build emits one 621 kB JavaScript
  chunk warning.

| Dimension | Current assessment | Why it matters to a policy researcher |
| --- | --- | --- |
| Data trust | **Critical gap** | The app serves 24 stale rules while the compiler validates 30. No revision, generation time, or freshness warning is shown. |
| Orientation | **Partial** | The System Network gives a helpful roles/objects/modules overview, but it is a catalogue, not a policy question or workflow overview. |
| Rule interpretation | **Partial** | Components, types, levels, and dependencies are visible, but the exact source text, provenance, rationale, metrics, and runtime semantics are not. |
| Evidence and evaluation | **Absent** | The passive evaluator produces verdicts, obligations, observed/canonical state, divergences, and CIS references, yet no mapper view consumes them. |
| Research comparison | **Absent** | No architecture, scenario, trace-run, metric, or before/after comparison exists. |
| Analytical interaction | **Partial** | Search, selection, filters, minimap, and local layout persistence exist in the nested view; they are graph-management tools, not analysis tools. |
| Semantic fidelity | **At risk** | `systemNetwork.js` synthesizes a “Permission Verified” module from frontend text matching. That presentation inference can drift from compiler-owned institutional semantics. |
| Accessibility and quality guardrails | **Absent** | There are no mapper test/spec files, no visual-regression or accessibility checks, and no generated-data freshness test. |

## What the mapper already does well

V0.2 should preserve these strengths rather than replace the mapper wholesale:

- Three legible reading levels: system overview, statement-level network, and
  nested component network.
- A researcher can search the nested network, inspect a selected component,
  toggle dependency/event/internal links, pan/zoom, and retain a local working
  layout.
- The nested map uses compiled component endpoints and compiled cross-rule
  links rather than inventing those links in the browser.
- The visual distinction between actor, deontic, aim, object, condition, and
  outcome is a good foundation for teaching and close policy reading.
- Test-structure selection is a useful seed for scenario- and question-based
  framing.

## Why it falls behind the backend

The backend has crossed from static validation into institutional execution
analysis. It owns controlled vocabularies, scenario scoping, stable compiled
IR, typed event contracts, component/event links, CIS registrations,
observed-versus-canonical state, and the passive evaluation report. The mapper
still reads three static JSON files produced by a manual regeneration step.

The gap is not merely visual polish. It is a mismatch of epistemic level:

```mermaid
flowchart LR
  R["Policy source and nABDICO rule"] --> C["Compiler: typed, linked IR"]
  C --> E["Evaluator: verdicts, obligations, state, divergences, CIS refs"]
  E --> Q["Research question: explain and compare institutional performance"]
  C --> M["Current mapper: static rule and graph rendering"]
  M -. "missing evaluation and evidence bridge" .-> Q
```

Concrete symptoms of that gap:

- The default view reports counts and clickable rule IDs but cannot state
  whether a rule has been evaluated, whether it is evaluable, or whether it
  failed in an observed trace.
- The nested view renders placeholder “compliance path” and “violation /
  failure path” chips when compiler endpoints are absent. This is useful
  diagram scaffolding, but it can look like a real institutional consequence
  to a researcher unless explicitly marked as a visual placeholder.
- Every object that does not match the small heuristic for spreadsheet/table
  or registry/database gets a `FILE` badge. A payment resource, public
  interface, and institutional entity are therefore visually misclassified.
- Clicking reveals only a small metadata subset. It omits source text,
  provenance, condition kind/evaluation status, state effect, consequence
  detail, metrics, and failure-attribution information that the researcher
  needs to assess a claim.
- There are only three active tabs. `docs/Mapper_report.md` still describes
  four viewers and an original Component Network, but `RuleGraph.jsx` and
  `RuleList.jsx` are no longer routed in the app. Documentation and interface
  inventory have drifted.

## V0.2 experience: one question, coordinated evidence

The mapper should begin with a research question, not a choice among three
technical graphs. A session starts by selecting a scenario and either an
evaluation run or “policy design only.” The interface then keeps one shared
selection (scenario, rule, institutional object, trace event, and comparison
baseline) across coordinated views.

### Core workspace

1. **Research home — “What should I investigate?”**
   - Scenario cards with rule count, latest compilation status, available
     traces/evaluations, architecture, and coverage/evaluability indicators.
   - Plain-language research entry points: *follow a process*, *inspect a
     policy rule*, *explain a failure*, and *compare designs*.
   - A visible data stamp: compiled revision, generation time, rule count,
     scenario scope, and evaluation-run identifier.

2. **Policy map — “How is this institution meant to work?”**
   - Make the default map a workflow- and consequence-led view: stages and
     public institutional facts first; ABDICO detail on demand.
   - Use one clear visual grammar: solid arrows for compiled dependency,
     dashed arrows for emitted-event activation, and a separate evidence
     overlay for observed trace flow. Do not overload red as both an object
     property and an error signal.
   - Replace generic object icons with typed `direct_object_kind` rendering;
     use neutral labels where the type is absent.

3. **Rule dossier — “What exactly does this rule claim?”**
   - A persistent side panel or drawer with the source sentence, document,
     section, coder/reviewer/confidence, version, nABDICO decomposition,
     applicable scenario(s), controlled vocabulary references, links to
     defining/consuming rules, and declared metrics.
   - Translate labels into researcher-readable phrasing while preserving the
     stable machine labels and copyable IDs.
   - Clearly label derived visual elements and unresolved semantics; never
     present a frontend inference as a compiler fact.

4. **Trace and state lens — “What happened, and what has institutional force?”**
   - Load an existing evaluation report or run the passive evaluator through a
     deliberate read-only action.
   - Show an event timeline aligned with the policy map: matched rule,
     verdict, evidence used, resulting obligation/consequence, and
     observed/canonical state changes.
   - Provide an explicit “not evaluable / missing evidence” state. This is a
     research result, not an empty or failed rendering.

5. **Comparison lens — “Which design changes the result?”**
   - Compare two selected scenario/architecture/evaluation runs by the same
     rule IDs and metrics: applicable rules, verdict distribution, divergence
     classes, evaluation coverage, and CIS-module use.
   - Keep comparison descriptive until the project’s architecture-comparison
     proof obligations are satisfied; the UI must not imply causal superiority
     from unvalidated profiles.

### The researcher flow

```mermaid
flowchart LR
  A["Select scenario"] --> B["Choose question"]
  B --> C["Policy map: stages and dependencies"]
  C --> D["Rule dossier: source and formal claim"]
  D --> E["Optional trace lens: verdict, evidence, state"]
  E --> F["Optional comparison: run or architecture"]
  F --> G["Export a citable research view"]
```

This flow intentionally preserves a policy-design-only route. Evaluation is
valuable when a trace exists, but the mapper must remain useful for legitimate
ex ante institutional analysis.

## Data contract required for V0.2

Introduce a versioned, generated `mapper-bundle/v0.2` rather than letting the
frontend infer its own institutional categories. The compiler/export layer
should provide:

- **Manifest:** schema version, compiler/profile version, generation time,
  source revision/checksum, strict-check status, full/scoped rule counts, and
  warnings. The app must block or visibly warn when its counts/checksum do not
  match the selected compiler output.
- **Policy layer:** compiled rules plus source/provenance, condition kinds,
  runtime fields, metrics, failure-attribution labels, and explicitly marked
  presentation-safe summaries.
- **Institutional graph:** nodes and typed edges with derivation provenance;
  no text-pattern module inference in React.
- **Scenario and CIS layer:** scenario metadata, CIS manifest bindings and
  known binding/evaluability status. A declared public fact that lacks a
  resolver must remain visibly unresolved.
- **Evaluation layer:** zero or more immutable `evaluation-report/v0.1`
  projections keyed by run/trace/architecture, including verdicts,
  obligations, observed state, canonical state, divergences, and `cis_refs`.
- **Research layer:** local-only filters, annotations, saved views, and
  export settings. These must never modify YAML, compiler data, or evaluator
  results.

The bundle should be generated by a single explicit command and checked in CI.
A change to rules, vocabularies, scenarios, CIS manifests, or graph lowering
must either regenerate the bundle or fail the mapper freshness check.

## Delivery sequence and acceptance gates

| Priority | Deliverable | Acceptance gate |
| --- | --- | --- |
| P0 — integrity | Regenerate the mapper data; add manifest/freshness validation; repair stale view documentation and remove or re-route orphaned views. | App shows 30 current rules; every compiled rule is reachable; CI fails on stale generated data. |
| P0 — semantic honesty | Remove browser text-matching used to fabricate institutional modules; carry explicit compiler/export provenance for all module labels. Mark visual placeholders. | Every map node/edge/module can identify its compiler or explicitly visual-only source. |
| P1 — research reading | Scenario home, workflow-first map, rule dossier, shared filters, source/provenance, accessibility pass, and exportable research snapshot. | A researcher can trace one rule from source sentence through dependencies and declared metrics without reading JSON or YAML. |
| P2 — evidence lens | Evaluation-report import/run, timeline, verdict/evidence/state overlays, and indeterminate-state handling. | A researcher can explain a selected divergence with linked rule, evidence, verdict, consequence, and canonical/observed state difference. |
| P3 — comparison | Run/architecture comparison and coverage dashboards, gated on the project’s proof-obligation work. | The UI produces a transparent comparison without asserting unsupported causal conclusions. |

## Quality bar for a frontier-grade research surface

The target is not decorative complexity. It is a workspace that is
simultaneously legible to an IG/policy researcher and faithful to executable
semantics. V0.2 should meet these measurable conditions:

- **Traceability:** any visible conclusion reaches a rule ID, exact source
  sentence, compiled revision, and—when evaluated—specific evidence/event.
- **Completeness:** displayed rule count and scenario membership equal the
  compiler manifest; stale data is impossible to miss.
- **Honesty about uncertainty:** not-applicable, not-evaluable, unresolved
  CIS binding, inferred presentation, and open-decision states have distinct
  treatment.
- **Cognitive economy:** workflow overview first; detail progressively
  disclosed; graph layout is never the only way to find a rule or result.
- **Comparability:** a stable selection and metric vocabulary supports
  repeatable cross-run analysis.
- **Accessibility and resilience:** keyboard navigation, meaningful labels,
  color-independent status encoding, responsive layouts, empty/error states,
  and automated UI/freshness/visual regression checks.

Suggested product measures are time to locate a governing rule, time to
explain a divergence with evidence, percentage of displayed claims with a
provenance path, evaluation-result coverage, and stale-bundle incidents. They
should be measured with researchers before assigning satisfaction scores.

## Explicit non-goals and safeguards

- This report does **not** recommend a YAML rule-editing path. Authoring
  remains a separate, validated workflow until a user-approved round-trip
  design exists.
- The evaluator remains passive. A “violation” overlay is evidence for
  analysis, not permission for the interface to enforce or block activity.
- The UI must not settle open decisions about indirect B, event v0.2,
  architecture-comparison validity, CIS invalidation, or runtime packaging.
- Dragging, annotations, and saved layouts remain presentation state; they
  cannot change institutional semantics.

## Conclusion

The mapper should graduate from **a diagram of the rule corpus** to **a
research instrument for institutional evidence**. The existing graph work is
worth keeping, but it needs a trustworthy generated-data contract and a
question-led experience that joins policy source, compiled semantics, runtime
evidence, canonical state, and cautious comparison. P0 restores trust; P1
makes the interface genuinely useful to a policy researcher; P2 and P3 let
the UI finally reflect the distinctive frontier capability already emerging
in the backend.
