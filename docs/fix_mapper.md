# fix_mapper.md — what we're keeping from INA-Mapper-Raw before deleting it

`INA-Mapper-Raw/Mapper-tool-main` is a vendored, source-only reference copy of the
"INA mapper" (institutional statement mapper) tool. Nothing in our own code
imports it, and it is about to be deleted. This document is the surviving
record of the two things it does well that our own `nabdico` + `map/` system
should learn from: (1) draggable component nodes nested inside statement
containers, with live re-routing, and (2) a table/form-based rule-authoring
view that shares one data model with the network views. Section 3 proposes
how both ideas map onto our system. Code excerpts below are short quotes from
the vendored source, kept only so the pattern can be reimplemented without the
original files.

---

## 1. The interactive component network: draggable nodes inside statement containers

### The nesting pattern: statement = parent node, components = children

Every statement is rendered as **two layers of React Flow nodes**:

- One `"statement"` node (type `StatementNode` in
  `src/components/nodes.tsx`) — a resizable `<fieldset>` that acts as the
  visual container/subflow parent.
- Up to six `"component"` nodes per statement — `Attribute`, `Aim`,
  `Direct Object`, `Indirect Object`, `Activation Condition`,
  `Execution Constraint` (types defined in `src/lib/node.ts`) — each one a
  real, independently-selectable, independently-draggable React Flow node.

The parent/child relationship is wired with React Flow's native subflow
mechanism, built in `src/lib/io.ts`'s `procesStatement()`:

```ts
const attributeNode: AttributeNode = {
  id: attributeId,
  type: "Attribute",
  data: { label: statement.Attribute },
  position: { x: 240, y: 30 },   // relative to the parent statement node
  parentId: id,                   // id of the statement node
  extent: "parent",               // clamps drag movement to the parent's box
};
```

Every component node gets `parentId: <statementId>` and `extent: "parent"`.
That's the entire mechanism that makes a component "belong to" and stay
inside its statement: React Flow interprets `position` on a child node as
relative to the parent, and `extent: "parent"` clamps dragging so the child
can't be moved outside the parent's rendered bounds. There is no custom drag
math — it's built-in React Flow subflow behavior, just declared through plain
node fields.

Nodes are draggable by default in React Flow (no explicit `draggable: true`
needed) as long as the parent `<ReactFlow>` isn't globally
`nodesDraggable={false}` and the individual node doesn't set
`draggable: false`. `ComponentNetwork.tsx` doesn't disable dragging anywhere,
so both statement nodes and component nodes drag freely (statement nodes are
also resizable via `NodeResizeControl`, see `StatementNode` in `nodes.tsx`).

The statement node itself carries an explicit pixel size in `style` (`width:
940`, `height: max(180, computed)` from `calcMaxComponentHeight`), and each
component node is placed at a fixed initial offset inside it (e.g. Attribute
at `{x: 240, y: 30}`, Aim at `{x: 480, y: 30}`, Direct Object at `{x: 715, y:
30}`) so the initial layout already reads as an ABDICO flow left-to-right,
but the user is free to drag any component node around inside its statement
afterward.

### Node/edge typing conventions

`src/lib/node.ts` defines a discriminated union `INANode = StatementNode |
ComponentNode` with a `type` tag matching the keys of the `nodeTypes` map in
`nodes.tsx` (`{ statement: StatementNode, Attribute: AttributeNode, Aim:
AimNode, ... }`), and type guards `isStatementNode()` / `isComponentNode()`
used everywhere state is filtered or updated.

`src/lib/edge.ts` similarly defines edge unions: `ComponentEdge` (the fixed
edges *inside* a statement, e.g. Attribute→Aim, Aim→Direct Object — these are
generated once per statement in `procesStatement()` and never rerouted by the
user), and `DrivenConnectionEdge` (`actor` / `outcome` / `sanction` — the
user-created cross-statement connections, colored purple/green/red per
`drivenColors`), plus `ConflictingEdge` for dashed amber conflict links. A
`Bends` field (`type Bend = [number, number]`) stored in edge `data` holds
optional interior polyline points used to draw a bent, obstacle-avoiding path
instead of a straight line (see rerouting below).

### State: one zustand store per network view, position lives in the node object

Two independent zustand stores hold `{nodes, edges}` plus React Flow's
standard `onNodesChange` / `onEdgesChange` / `onConnect` reducers:

- `src/stores/component-network.ts` — store for the component-level network
  (statement containers + component children).
- `src/stores/statement-network.ts` — store for the statement-level network
  (collapsed statement boxes only, no components).

```ts
export const store = createStore<Store>((set, get) => ({
  nodes: [],
  edges: [],
  onNodesChange: (changes) => {
    set({ nodes: applyNodeChanges(changes, get().nodes) });
  },
  ...
}));
```

`applyNodeChanges` is React Flow's own reducer (`@xyflow/react`); it is what
actually mutates `position` on a node in the store whenever the user drags it.
Because `position` (and, for the statement box, `width`/`height` after a
resize) lives directly on the plain node object in this store, **a user's
manual drag is nothing more than an update to `node.position` inside this
zustand store** — no separate "layout" or "geometry" table exists.

Both network stores subscribe to a third, upstream store
(`src/stores/global.ts`, holding `statements` / `connections` / `conflicts` —
the actual INA data) via zustand's `subscribeWithSelector`:

```ts
globalStore.subscribe((state) => state.statements, onStatementsChange);
globalStore.subscribe((state) => state.connections, onConnectionsChange);
globalStore.subscribe((state) => state.conflicts, onConflictsChange);
```

`onStatementsChange` (in `component-network.ts`) is the key merge function.
When statements change, it walks each statement: if a statement node with
that id already exists **and** `compareStatement()` finds all its data fields
unchanged, the old node object (with its user-dragged `position`, `style`,
etc.) is kept byte-for-byte, including its existing component children. Only
if a statement is new or its data actually changed does it call
`procesStatement()` again to rebuild nodes/edges for that statement — and even
then it re-attaches the *old* `position`/`style` from the node lookup:

```ts
const myNewMergedNodes = myNewNodes.map((n) => {
  const oldNode = nodeLookup.get(n.id);
  if (!oldNode) return n;
  return { ...n, position: oldNode.position, style: oldNode.style };
});
```

This is the mechanism that makes manual drag positions "sticky" across data
edits — the pattern is: data changes regenerate structure, but position is
always merged back in from whatever was already in the store.

### Persistence: whole-project JSON in localStorage, not per-node-position

There is no per-node "save position" call. Instead, `src/lib/persist.ts`
saves/restores the **entire project** (statements, connections, conflicts,
*and* both network stores' full `nodes`/`edges` arrays, including live
positions) as one JSON blob per project name:

```ts
const saveState = () => {
  const state = store.getState();
  const value = project2json();               // see src/lib/project2json.ts
  localStorage.setItem(`ina-project-${state.projectName}`, value);
};
```

`project2json()` (`src/lib/project2json.ts`) serializes:

```ts
{
  statements, connections, conflicts,
  graph: {
    component: { nodes: componentGraphStore.getState().nodes, edges: ... },
    statement: { nodes: statementGraphStore.getState().nodes, edges: ... },
  },
}
```

Save is triggered on `visibilitychange` (tab hidden) and `beforeunload`, not
on every drag event — so dragging is cheap in-memory zustand state, and
persistence to `localStorage` is best-effort/periodic, not continuous.
`json2project()` restores by writing straight back into both network stores'
`setState`, so on reload every node reappears exactly where it was dropped.

### Rerouting edges after a drag — a manual/on-demand action, not automatic

Important nuance: edges do **not** automatically re-route on every drag tick.
There is no `onNodeDrag` handler wired into either `ComponentNetwork.tsx` or
`StatementNetwork.tsx`. Rerouting is a **user-triggered action** — a
"Re-route connections" menu item (`ComponentNetworkMenu.tsx`,
`StatementNetworkMenu.tsx`) or the keyboard shortcut `Ctrl+Shift+C` — that
recomputes bent, obstacle-avoiding polylines for the *driven connection* edges
(actor/outcome/sanction) and conflict edges (not the fixed in-statement
component edges) based on nodes' current positions:

```ts
// src/lib/reroute/component.ts
export async function reRouteConnections(reactflow: ReactFlowInstance) {
  const nodes = networkStore.getState().nodes;
  const nodeLookup = new Map(nodes.map((n) => [n.id, reactflow.getInternalNode(n.id)!]));
  const edges = networkStore.getState().edges;
  const worker = new RerouteWorker();       // src/lib/reroute/worker.ts
  worker.postMessage({ nodes, edges, nodeLookup });
  worker.onmessage = (event) => networkStore.getState().onEdgesChange(event.data);
}
```

The actual routing runs **off the main thread** in a Web Worker
(`src/lib/reroute/worker.ts` → `rerouter.ts`) using `libavoid-js` (a WASM
build of the libavoid orthogonal connector-routing library):

```ts
// src/lib/reroute/rerouter.ts
await AvoidLib.load(libavoidWasm);
const router = new Avoid.Router(Avoid.OrthogonalRouting);
// every node becomes an Avoid.ShapeRef rectangle obstacle
// every driven/conflict edge becomes an Avoid.ConnRef between two points
router.processTransaction();
// each ConnRef.displayRoute() yields a polyline; interior points become edge.data.bends
```

Component-node positions are translated into *absolute* coordinates by adding
the parent statement's own position before building obstacle rectangles
(since child node `position` is parent-relative):

```ts
const { x: sx, y: sy } = statementNodePositions.get(node.parentId!) || { x: 0, y: 0 };
new Avoid.ShapeRef(router, new Avoid.Rectangle(
  new Avoid.Point(node.position.x - pad + sx, node.position.y - pad + sy),
  ...
));
```

The result is stored as `edge.data.bends: [number, number][]` (an array of
interior waypoints) via a React-Flow `EdgeChange` of type `"replace"`. The
edge components (`ActorDrivenConnection`, `OutcomeDrivenConnection`,
`SanctionDrivenConnection`, `ConflictingEdge` in `src/components/edges.tsx`)
all funnel through a shared `BaseEdgeWithDelete`, which calls
`useBendyPath(endpoints, data.bends, handleSize)` (`src/hooks/use-path.ts`) to
turn those bend points into an SVG path, and renders one draggable
`EditHandle` circle per bend point so a user can manually tweak the route
afterward too (arrow keys nudge a bend via `keyboardEventOnHandle` in
`src/lib/edit-edge.ts`). There is also an "Undo rerouted connections" action
(`undoReroutedConnections()`) that simply clears `data.bends` back to
`undefined` on every non-component edge, reverting to straight lines.

### Auto-layout (ELK) is a separate, opt-in feature from manual drag

`src/lib/elk.ts` + `src/components/LayoutButton.tsx` provide a **wholesale**
auto-layout ("Auto layout" menu item / `Ctrl+Shift+L`) using `elkjs` (Eclipse
Layout Kernel) with `elk.hierarchyHandling: "INCLUDE_CHILDREN"` so it lays out
statement containers *and* their nested component children together, using
fixed-order ports per component type (`computePorts()` in `elk.ts` hardcodes
port sides like `elk.port.side: "EAST"` per component/connection kind). This
overwrites all node `position`s at once (`applyLayoutToReactFlow`) — it's an
alternative to manual dragging, not a supplement to it; a user either drags
things by hand or clicks "auto layout" to reset to a computed layout (there's
also a "Reset auto layout" that calls the store's `reset()`, which throws away
all manually-adjusted nodes/edges and rebuilds fresh from `statements` /
`connections` / `conflicts`).

### Selection UI: `SelectedNodeToolbar.tsx` and `MyMiniMap.tsx`

`SelectedNodeToolbar.tsx` uses React Flow's `useOnSelectionChange` +
`NodeToolbar` (anchored via `nodeId={selectedNodes.map(n => n.id)}`,
`position={Position.Right}`) to show a floating panel with a
`StatementCard` per selected statement node, plus delete/hide buttons — it's
a good example of building auxiliary UI purely from React Flow's own
selection state rather than a separate "selected id" store.

`MyMiniMap.tsx` is a thin wrapper around React Flow's `<MiniMap>` that adds
click-to-recenter (`setCenter(position.x, position.y)`), and colors nodes via
a `minimapNodeClassName()` helper (`nodes.tsx`) that reads
`node.data.raw["Statement Type"]` (formal vs informal) — i.e. minimap styling
is driven by the same node `data` used for the on-canvas rendering, not a
duplicate lookup.

### Whether dragging is "interactive" at all is itself state-driven

`src/hooks/use-interactive.ts` is a two-line hook used by the edge components
to decide whether to show delete buttons / edit handles:

```ts
const selector = (s: ReactFlowState) =>
  s.nodesDraggable || s.nodesConnectable || s.elementsSelectable;
export function useIsInteractive() {
  return useStore(selector, shallow);
}
```

This reads React Flow's own internal `nodesDraggable`/`nodesConnectable`/
`elementsSelectable` flags (settable as props on `<ReactFlow>`), so the whole
canvas can be flipped to a genuinely read-only mode (no drag, no connect, no
select) by setting those three props false, and every piece of edit UI
(delete buttons, bend handles) disappears automatically because they all
gate on this same hook. This is the cleanest single "read-only switch" in the
codebase.

---

## 2. The rule-authoring table view (separate from the network views)

### Route and top-level component

`src/routes/statements.lazy.tsx` is a dedicated `/statements` route rendering
just `<StatementTable />` — a completely separate page from
`/network/statement` and `/network/comp`. There is no split-view; the table
is the "form" entry point and the network views are the "diagram" views, and
they're connected only through the shared zustand `global` store, not through
route params or props.

### Table columns = ABDICO/nADICO fields, built with TanStack Table

`src/components/StatementTable.tsx` defines a TanStack Table
`ColumnDef<Statement>[]` where each column corresponds 1:1 to a field on the
`Statement` type:

| Column (UI) | Statement field | Notes |
|---|---|---|
| Id | `Id` | read-only, rendered via `statementLabel()` |
| Statement Type | `"Statement Type"` | enum `formal`/`informal`, rendered as radio group (`StatementType.options`) |
| Activation Condition | `"Activation Condition"` | free text |
| Attribute | `Attribute` | free text, required |
| Deontic | `Deontic` | enum (`must`, `may`, `must not`, `shall`, `should`, `can`, ... — `deonticSchema.options`), rendered as `<Select>` since >4 choices |
| Aim | `Aim` | free text, required |
| Execution Constraint | `"Execution Constraint"` | free text |
| Direct Object | `"Direct Object"` | free text |
| Type of Direct Object | `"Type of Direct Object"` | enum `""`/`animate`/`inanimate`, radio group |
| Indirect Object | `"Indirect Object"` | free text |
| Type of Indirect Object | `"Type of Indirect Object"` | enum, radio group |
| Or Else | `"Or Else"` | **not directly editable in this table** — points to another statement's Id; edited via the connections table/network instead (`meta.editable: "To edit sanction connection goto..."`) |

Column metadata (`meta.choices`) drives which input widget `FormInput()`
renders: a plain `<Input>` for free text, a `<RadioGroup>` for ≤4 choices, a
`<Select>` for >4 choices (with `"none"` as a sentinel value standing in for
an empty string, since Radix `<Select>` can't have an empty-string item
value).

### Row = a `Statement` object, validated by the same Zod schema used everywhere

`src/lib/schema.ts` defines one canonical `statementSchema` (Zod) used for:
table row edit-form validation (`zodResolver(statementSchema)` in
`StatementTable.tsx`'s `EditRow`), CSV/XLSX/JSON upload validation, and the
in-memory `Statement[]` array in the global store. There is exactly one
schema, not one-per-input-surface:

```ts
const unrefinedStatementSchema = z.object({
  Id: z.string(),
  "Statement Type": StatementType,             // enum
  Attribute: z.string().min(1),
  Deontic: deonticSchema,                        // enum incl. ""
  Aim: z.string().min(1),
  "Direct Object": z.string().optional(),
  "Type of Direct Object": TypeOfObject.optional(),
  "Indirect Object": z.string().optional(),
  "Type of Indirect Object": TypeOfObject.optional(),
  "Activation Condition": z.string().optional(),
  "Execution Constraint": z.string().optional(),
  "Or Else": z.string().optional(),
});
```

with a `.superRefine()` cross-field validator enforcing things a plain field
schema can't (e.g. "Type of Direct Object" requires "Direct Object" to be
non-empty and vice versa; "Indirect Object" requires "Direct Object"). A
second variant, `statementSchemaWithOptionalId`, is used for freshly-uploaded
rows before ids are auto-assigned. `statementColumns` is literally
`Object.keys(unrefinedStatementSchema.shape)` — the column list is derived
from the schema, not hand-duplicated.

### Row editing lifecycle

`StatementTable`'s row rendering swaps between `ShowRow` (plain cells,
pencil-icon button) and `EditRow` (a `react-hook-form` form,
`zodResolver(statementSchema)`, one `<FormField>` per column) based on a
single `editing: Statement | null` piece of local component state — only one
row can be edited at a time. "Add statement" (`createFreshStatement()` in
`src/hooks/use-statements.tsx`) pushes a new blank `Statement` (fresh
auto-incremented `Id`) straight into the global store and immediately opens it
in edit mode; "Cancel" on a brand-new unsaved row deletes it again
(`statementSchema.safeParse(row.original)` fails validation → row removed).
Saving a row that cleared a field which had outgoing/incoming connections
prompts a `window.confirm` and cascades deletion of now-invalid connections
(`onSave` in `StatementTable.tsx`, using `connectionsOfComponent()` from
`src/hooks/use-connections.tsx`) — i.e. the table view is aware of and keeps
in sync with the connection graph, not just the statement's own fields.

`src/components/StatementCard.tsx` and `src/components/StatementCell.tsx` are
reusable "read statement as one line of ABDICO text" renderers (used in the
network's `SelectedNodeToolbar` and in tables), both driven by the same
`Statement` shape and both showing incoming/outgoing connection arrows
(`➜●` / `●➜`) per component — again, the same shared data model surfaces
consistently in table, card, and network contexts.

`src/components/StatementComboBox.tsx` is a searchable combo box
(Radix `Popover` + `cmdk` `Command`) for picking one `Statement` out of the
full list by fuzzy match (`filterStatements()` from `src/components/search.tsx`)
— used wherever a *reference* to another statement needs to be entered by a
human (e.g. picking a connection target), rather than free text.

### CSV / XLSX / JSON upload as an alternative entry path — same schema, same store

`src/lib/io.ts` provides `parseCsvFile()` / `parseXLSXFile()` /
`parseFile()`, all of which parse into a Zod schema (`statementsSchema =
z.array(statementSchemaWithOptionalId)` with a uniqueness refinement on
`Id`). `ina-demo.csv` (repo root) is the canonical example input:

```csv
Statement Type,Attribute,Deontic,Aim,Direct Object,Type of Direct Object,Indirect Object,Type of Indirect Object,Activation Condition,Execution Constraint,Or Else
formal,VROMI minister,must,order,infrastructure dept to execute clean-up,animate,,,if necessary after a storm event,,
```

i.e. one CSV row per statement, headers matching the `Statement` schema keys
exactly (order doesn't matter, `d3-dsv`'s `csvParse` returns objects keyed by
header). `src/components/UploadButton.tsx`'s `processCSVFile()` /
`processXLXSFile()` both: parse+validate against `statementsSchema`, call
`fillIds()` to backfill any missing `Id` from row index, call
`deriveConnectionsFromStatements()` (`io.ts`) to synthesize `sanction`
connections from any `"Or Else"` values that reference another statement's Id
(and clears `"Or Else"` back to `""` once converted to a real connection), and
finally call `loadStatements(statements, connections)` which just calls
`store.getState().setStatements(...)` / `setConnections(...)` — **the exact
same store setter the table view's `updateStatement()` uses**. There is no
separate "import pipeline" data model; CSV/XLSX/JSON upload is just another
way to call the same store setters that manual table edits call.

A separate whole-project JSON format (`processJSONFile()` →
`json2project()` in `src/lib/project2json.ts`) round-trips *everything*
(statements + connections + conflicts + both network stores' nodes/edges with
live positions) — this is the "save project, reload later with the same
layout" format, distinct from the CSV/XLSX "just the statement data" format.
`LoadExampleButton.tsx` demonstrates the same entry point again: it's nothing
more than calling `store.getState().setStatements(exampleArray)` with a
hardcoded `Statement[]` — proof that table-edit, file-upload, and
load-example are three UIs over one identical write path into one store.

### How table edits become network diagrams: one subscription, not a sync step

There is no explicit "push table changes to the network" call anywhere in
`StatementTable.tsx`. Because both `component-network.ts` and
`statement-network.ts` stores subscribe to `globalStore`'s `statements`
selector (`globalStore.subscribe((state) => state.statements,
onStatementsChange)`), *any* write to the global `statements` array —
whether from a table row save, a CSV upload, or loading an example —
automatically and immediately regenerates the affected network nodes/edges.
The table view and the network views are three different rendering surfaces
over exactly one Zustand store; "sync" is just React/Zustand's normal
subscription model, not a bespoke bridge.

---

## 3. Proposed mapping onto our system (design note only — not a commitment)

Our system is intentionally different in shape: one **YAML file per rule**
(not a table of statement rows) compiled by `nabdico/` into JSON consumed by
**three read-only React Flow viewers** in `map/src/`
(`RuleGraph.jsx`/`transform.js`, `NestedGraph.jsx`/`nestedTransform.js`,
`StatementGraph.jsx`/`statementTransform.js`). As documented in
`docs/MAPPER_VIEWS.md`, "the mapper is read-only... it renders the compiled
graph; it cannot edit it," and the roadmap
(`DIAD_Technical_MVP_Roadmap_v0.1.md`) explicitly defers its Phase-2 "editing
path (map ⇄ YAML)". **Everything below is a
forward-looking design note for that deferred Phase-2 editing path — it does
not change today's read-only behavior, and is not being implemented now.**

### 3.1 A hypothetical "rule input" view: table/form columns → YAML fields

INA's table has one row per statement with flat columns (Attribute, Deontic,
Aim, Direct/Indirect Object + Type, Activation Condition, Execution
Constraint, Or Else). Our YAML rules (see
`diad-sandbox/rules/public_benefits_v0/operational/PBE-01.yaml`) use the
nADICO letter-keyed structure instead:

```yaml
rule_id: PBE-01
statement_type: regulative
n: { nesting_type: component_level, logical_operator: all, statement_role: monitored }
A: { actor_class: external_agent, actor_role: citizen_private_agent }
B: { object_class: public_interface, object_type: direct, direct_object_kind: interface }
D: { operator: may_only }
I: { action_class: [submit] }
C:
  activation_conditions: [application_submission_requested]
  execution_constraints: [scoped_session_exists, application_submitted_through_public_interface]
O:
  on_violation:
    consequence_type: non_existential
    actions: [block, log, request_clarification]
    effect: application_submission_invalid
```

A plausible table-row-to-YAML-field mapping, echoing INA's column list:

| Hypothetical table column (INA-style) | Our YAML field |
|---|---|
| Id | `rule_id` |
| Statement Type | `statement_type` (`regulative`/`constitutive` in our schema vs INA's `formal`/`informal`) |
| Attribute | `A.actor_class` / `A.actor_role` (would need two sub-fields or a combo-box like `StatementComboBox` over a controlled vocabulary — see `diad-sandbox/vocab`) |
| Deontic | `D.operator` (our enum, e.g. `may_only`, differs from INA's `must`/`may`/`shall` set — would need its own `deonticSchema`-equivalent) |
| Aim | `I.action_class` (ours is a *list*, INA's `Aim` is a single string — table cell would need multi-select, not a plain `<Input>`) |
| Direct/Indirect Object + Type | `B.object_class` / `B.object_type` / `B.direct_object_kind` (ours splits "type" into more sub-fields than INA's simple animate/inanimate) |
| Activation Condition | `C.activation_conditions` (list, not scalar — closer to a tag-input than INA's free-text field) |
| Execution Constraint | `C.execution_constraints` (list) |
| Or Else / consequence | `O.on_violation` / `O.on_compliance` (structured object: `consequence_type`, `actions[]`, `effect` — much richer than INA's single "Or Else → another statement Id" pointer) |
| (no INA equivalent) | `source` (document, section, source_text, coder, confidence, version), `institutional_level`, `action_situation`, `workflow_stage`, `iad_rule_type[]`, `mechanism_type[]`, `runtime.*`, `metrics[]` — provenance/runtime/metrics fields with no INA table analog; a form would need extra sections or a "details" collapsible per row |

Key structural difference to design around: INA's schema is one flat row per
statement (works well as a single spreadsheet-like table). Ours is a nested
object per rule with list-valued and object-valued fields (`A`, `B`, `C`,
`O`, `runtime`, etc.) — a literal INA-style flat table won't fit; a form more
like INA's `EditRow` (react-hook-form + zodResolver, one `<FormField>` per
leaf field, `<Select>`/tag-input driven by `meta.choices` sourced from
`diad-sandbox/vocab` enums rather than hardcoded like `deonticSchema.options`)
is the closer fit than a single-row table cell per component. INA's
`"Or Else"` → cross-statement-Id pattern (validated in `io.ts`'s
`deriveConnectionsFromStatements()`) is the closest existing precedent for
how our `O.on_violation`/`O.on_compliance` consequence objects might resolve
into cross-rule `event_activation` edges (which today are *compiler-derived*,
per `docs/MAPPER_VIEWS.md`'s note that they're "symbolic/conceptual... nothing
actually replays events") — i.e. an editing UI could reuse the same
"look up target rule by a combo box, validate it exists and has a matching
activation condition" pattern INA uses for sanction connections.

### 3.2 Making our nested/statement views' nodes draggable

`map/src/lib/nestedTransform.js` already produces the *identical* structural
shape INA uses — a statement container node plus real child component nodes
using React Flow's own subflow fields:

```js
nodes.push({ id: stmt.id, type: "statementContainer", position: { x, y }, style: { width, height }, data: {...} });
children.forEach((c, i) => {
  nodes.push({
    id: c.id, type: "componentChip",
    parentId: stmt.id, extent: "parent", draggable: false,   // <-- explicitly disabled
    position: { x: PAD_X, y: HEADER_H + i * ROW_H }, ...
  });
});
```

This is already INA's exact pattern (`parentId` + `extent: "parent"`) — the
*only* difference is the explicit `draggable: false` on each component chip,
and the fact that `NestedGraph.jsx` passes `nodes`/`edges` straight from
`useMemo(() => nestedTransform(graph), [graph])` with **no
`onNodesChange` handler at all**, so React Flow has nowhere to persist a
drag even if one were attempted (`map/src/components/RuleGraph.jsx`, the
component-level view, does set `nodesDraggable` implicitly true and has no
`onNodesChange` either — dragging there would move a node only until the next
re-render resets it from the memoized `nodes` array).

To make component chips (or rule/statement boxes) genuinely movable in the
INA style, three things INA has that we don't would need to be added:

1. **A node state store separate from the derived `{nodes, edges}` memo.**
   INA's zustand `component-network.ts` store is the thing that actually owns
   `nodes`/`edges` as mutable state, with `onNodesChange: (changes) =>
   set({ nodes: applyNodeChanges(changes, get().nodes) })`. Today,
   `nestedTransform(graph)` is a pure function re-run from `graph.json` on
   every render — there is no mutable node array to write a drag into. We'd
   need something structurally like INA's store (or a lighter-weight
   `useState` + `applyNodeChanges` from `@xyflow/react`) sitting between
   `nestedTransform()`'s output and the `<ReactFlow>` `nodes` prop, seeded
   once from the transform and then locally mutable.
2. **A `position` field that can diverge from the compiled layout and be
   preserved across data reloads.** INA's merge logic in
   `applyStatementsChanges()` (`stores/component-network.ts`) is the relevant
   precedent: when the underlying data (there, `Statement`; for us, a
   recompiled `rules.json`) is unchanged, the *old* node object (with its
   dragged `position`) is kept verbatim instead of being regenerated; if data
   *did* change, the newly generated node still gets the old `position`/`style`
   spliced back in. Our `transform.js` already has a version of this idea
   half-built — its own comment says positions come from "a deterministic
   layered layout... (a node-id keyed map of prior positions can be passed
   in to preserve a user's manual drag — the position-preservation idea
   adapted from the INA mapper store)" — so the intent is already documented
   in our code, just not wired to a live store yet.
3. **A persistence layer.** INA's `localStorage`-per-project blob
   (`src/lib/persist.ts`, keyed `ina-project-<name>`, containing the full
   `{statements, connections, conflicts, graph.component, graph.statement}`)
   is the simplest precedent. For us this would mean deciding *where*
   dragged positions live: purely client-side (`localStorage` keyed by view
   id, analogous to INA), or round-tripped into a `position: {x, y}` field
   added to the compiler's node metadata (a heavier change, since today
   `graph.json`/`rules.json` are fully regenerated by `nabdico`'s CLI and
   would be overwritten on every recompile unless position was explicitly
   excluded from regeneration or merged back in like INA's
   `applyStatementsChanges()` does).

Re-routing edges after a drag (INA's `libavoid-js` Web Worker producing
`edge.data.bends` polylines) is a separate, optional layer on top of basic
dragging — it only matters once nodes can move and overlap; it would not be
needed for an initial "just let component chips be dragged within their
container" change, and could be deferred further even after dragging itself
is added (INA itself treats it as a manual, opt-in menu action / `Ctrl+Shift+C`
shortcut, not something that runs automatically on every drag tick).

### 3.3 Explicit scope note

This section is **only a design note**. Our system stays fully read-only for
now — no code in `map/src/` should be changed as a result of this document.
It exists so that if/when the roadmap's deferred Phase-2 "editing path (map ⇄
YAML)" is picked up (per `DIAD_Technical_MVP_Roadmap_v0.1.md`), the two most
reusable ideas from
INA-Mapper-Raw — (a) a shared-store table/form editor that regenerates network
nodes via a subscription rather than a bespoke sync step, and (b)
`parentId`/`extent:"parent"` subflow nodes with a mutable position store and
optional edge re-routing — are written down in enough detail to reimplement
without needing the vendored source, which is being deleted after this
document is written.
