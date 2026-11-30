# DIAD Rule Map

A standalone visualization of the compiled DIAD / nABDICO rules — three
read-only React Flow viewers (React + [React Flow](https://reactflow.dev)).
No backend, no API.

## Workflow

Regenerate the data the UI reads, then start the UI:

```powershell
cd map
npm install
npm run regen-data   # writes src/data/{rules,graph,views}.json as UTF-8 (see note below)
npm run dev
```

(`bash` / `zsh` / PowerShell 7+ users can chain with `&&`; PowerShell 5.1 cannot,
so run the lines separately.) Open the printed local URL (usually
http://localhost:5173).

### Test structure selector (replaces the old per-demo regen)

The committed data is always the **full compiled rule library** — there is no
per-demo regen step anymore. `npm run regen-data` writes `rules.json` (all
compiled rules), `graph.json` (the full global component graph), and
`views.json` — an index built from every `diad-sandbox/views/*.yaml` manifest
plus a synthetic "Full Rule Library" entry.

The running app reads `views.json` and renders a **"Test structure" dropdown**
in the top bar. Picking an entry filters the full library client-side (rules
by `rule_id` membership, the component graph via
[`src/lib/filterGraph.js`](src/lib/filterGraph.js)) — no regen, no server
round-trip. All three viewers respond to the selection. See
[`docs/MAPPER_VIEWS.md`](../docs/MAPPER_VIEWS.md) for the view-manifest format
and the full list of available test structures.

### ⚠️ Do not use `>` to generate the data on Windows PowerShell 5.1

This looks correct but **breaks the app**:

```powershell
python -m nabdico.cli compile diad-sandbox > map/src/data/rules.json   # BAD on PS 5.1
```

PowerShell 5.1's `>` redirect writes **UTF-16**, which Vite's JSON loader cannot
parse — you get a blank page and `npm run build` fails with "Failed to parse JSON
file". Use `npm run regen-data` (or `python map/regen-data.py`) instead; it always
writes clean UTF-8. PowerShell 7+ writes UTF-8 by default, so the `>` form is fine
there.

## What you see

Three viewers, switchable from the tabs in the top bar:

### 1. System Network (CIS overview)

The default view summarizes the selected test structure as roles, institutional
objects, and reusable CIS modules (CIS = Compositional Institutional
Semantics — see `docs/CIS_DOCTRINE.md`). Roles render in purple on the left,
objects render in red in the next column, and constitutive facts / boundary
modules render as composed boxes on the right.

### 2. Component Level Network (simpler, statement-centric)

Each rule is rendered as a single **statement box** with its grammar components
laid out inside in institutional order (activation condition → actor → deontic →
aim → objects, with execution constraints below). Constitutional institutions sit
in the left column; operational rules in the right column. The only cross-box
edges are the rule-to-rule constitutive links (`component_condition`, green) and
generated emit → activation event chains (`event_activation`, sky-blue dashed).

### 3. Nested Statement Network (component-level subflow)

Statement containers with real, addressable **component child nodes** inside
them (React Flow `parentId`/`extent: "parent"` subflow), built from the
compiler's global component graph (`graph.json`). Cross-rule edges attach
directly to the specific compiled component endpoint, not to the whole
statement box. Files marked `canonical_status: in_progress` in their compiled
B endpoint render **red** (`.nested-chip--wip`).

This view now behaves as a local researcher workspace. Statement containers load
as standardized top-to-bottom decision trees: activation and verification
conditions sit in parallel, reconnect into actor, deontic, aim, and object slots,
then split into `On_Compliance` and `On_Failure` outcomes. Each slot has a
floating label above its box. Both the statement rectangles and their nested
chips can be moved for visual clarity, and chips remain constrained inside their
parent statement. Statement spaces can also be resized.

Visual conventions in the nested tree:

- Actors are purple.
- Deontic chips are yellow.
- Objects/entities are red and include a compact `FILE`, `DATA`, or `SHEET`
  badge when the object label/ref suggests that shape.
- Internal decision-tree lines are faint and slightly flexible rather than
  rigid. Cross-rule links keep their existing colors.

Dragging remains presentation-only: it changes local browser layout state, not
YAML, compiled rules, or generated JSON. Layout positions and statement sizes
are saved in `localStorage` by active test structure, so the full library and
focused demos can each keep their own arrangement.

Nested-view controls:

- **Search** focuses matching rule ids, component labels, refs, levels, and
  workflow text while dimming unrelated nodes.
- **Dependencies**, **Event chains**, and **Internal links** toggles declutter
  edge classes. Internal links are off by default.
- **Reset layout** restores the deterministic generated layout for the active
  test structure.
- **Fit view** recenters the current canvas.
- **Clear saved positions** removes saved local layout for the active test
  structure without changing rule data.
- The right inspector shows selected statement/component metadata, including
  rule id, component kind, reference, level, workflow, derivation mode, and
  linked rules when available.
- The MiniMap is enabled for fast navigation across larger rule libraries.

### Edge colors

| Edge | Color in Component Network | Color in the other two viewers | Meaning |
| --- | --- | --- | --- |
| `A` | purple | purple pill | actor → rule |
| `B` | blue | blue box (red if `in_progress`) | rule → object |
| `I` | teal | teal box | rule → action/aim |
| `C.activation` | orange dashed | orange hex | condition → rule |
| `C.execution` | orange solid | orange hex | rule → condition |
| `component_condition` | **red** (labelled) | **green** (labelled) | rule → rule (constitutive link) |
| `event_activation` | sky dashed (labelled) | sky dashed (labelled) | rule → rule (emit → activation, **symbolic**) |
| `n` | grey thin | — | rule → nesting hub |

Note the one deliberate inconsistency: `component_condition` renders **red**
in the Component Network view (`map/src/components/edgeTypes.jsx`'s
`EDGE_STYLE`) but **green** in the Component Level Network and Nested
Statement Network views (`CROSS_STYLE`/`CROSS` tables in
`statementTransform.js`/`nestedTransform.js`) — red there is reserved for the
"file being worked on" (`canonical_status: in_progress`) styling instead, so
the two color vocabularies were kept separate rather than overloading red.

`event_activation` edges are generated by matching an `emit_<x>` on-compliance
consequence to another rule whose activation condition is `<x>`. They are a
visual hint only — there is no runtime trace evaluation yet.

## Known data gap (rendered honestly)

Four rules (PBE-03, PBE-04, PBE-06, PBE-08) declare horizontal nesting
(`before` / `after`) but name no partner rule anywhere in the data. Their `n`
edge therefore points to a shared generic `nesting:horizontal` hub node, and the
nesting type is shown as metadata on the rule card. No rule-to-rule nesting edges
are invented.

## Architecture

- `regen-data.py` — compiles the whole sandbox once, writes the full library
  (`rules.json`, `graph.json`) plus the `views.json` index. Never hand-edit
  these three files.
- `src/lib/transform.js` — converts a (possibly filtered) rules array → React
  Flow `{ nodes, edges }` for the Component Network view, plus a deterministic
  layered layout and a `relatedIds` focus helper.
- `src/lib/statementTransform.js` — Component Level Network transform.
- `src/lib/nestedTransform.js` — Nested Statement Network transform, built
  from `graph.json`.
- `src/lib/filterGraph.js` — restricts `graph.json` to a selected test
  structure's rules (JS port of the filtering logic that used to live
  server-side in `regen-data.py`).
- `src/components/nodeTypes.jsx` / `edgeTypes.jsx` — per-type node styles and
  the Component Network edge color vocabulary.
- `src/components/RuleList.jsx` / `RuleGraph.jsx` — the two Component Network panels.
- `src/App.jsx` — wiring: active viewer tab, selected rule, and the active
  test structure (`useState` only; no state-management library).

Nested-view implementation details:

- `src/lib/nestedTransform.js` produces the standardized vertical decision-tree
  statement layout, visual-only deontic/failure/compliance placeholders when
  compiled components are absent, cross-rule edges, and faint internal flow
  edges.
- `src/lib/layoutPersistence.js` saves and restores Nested Statement Network
  visual positions/sizes in `localStorage` by test-structure key. This is
  local presentation state only.

### Current verification note

The nested reactivity pass was verified with the Python regression suite and
static mapper checks. `python -m pytest -q` currently passes 32 tests. Direct
transform checks (running `nestedTransform.js` against the committed
`rules.json`/`graph.json` with Node) confirm the nested view emits **24**
statement containers, **189** component chips, and **178** edges for the full
library — up from 20/165/153 before the "mapper CIS update" pass added the
three new `simple_identity_activation_v0` constitutive rules and renamed its
operational rules from `DEMO-*` to `OPS-*`. `npm run build` / `npm run dev`
were not exercised in this pass; a prior session recorded them as blocked by a
local Vite/Node `spawn EPERM` during child-process startup (esbuild itself was
present and runnable) — worth re-checking on a clean environment before
relying on this note.

The data is the only coupling to Phase 1 — regenerate with `npm run regen-data`
whenever the rules in `diad-sandbox/` change. See
[`SOURCES.md`](SOURCES.md) for what this mapper adapted from the INA Mapper
reference project.
