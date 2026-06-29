# Component-Level Network Comparison: INA Mapper vs DIAD Mapper

## Executive summary

INA Mapper's component-level network is stronger than our current DIAD mapper because it treats statement components as first-class graph nodes. A statement is a parent container, and Attribute, Aim, Direct Object, Indirect Object, Activation Condition, and Execution Constraint are child nodes inside it. Internal edges connect those components, and cross-statement edges can attach to the specific component that drives or receives the relationship.

Our mapper currently has two useful but separated ideas:

- The "Component Network" renders components as graph nodes, but they are global shared nodes outside statement containers.
- The "Component Level Network" renders statement boxes with visible internal chips, but those chips are only JSX inside one React Flow node. Cross-rule edges still connect whole statements to whole statements.

So the visual problem is real: our component-level network looks statement-centric, while INA Mapper's component network is component-centric inside statement containers. We should move our component-level network toward the INA structure.

## Scope of comparison

Compared code areas:

- INA Mapper component graph: `INA-Mapper-Raw/Mapper-tool-main/src/components/ComponentNetwork.tsx`
- INA Mapper statement/component construction: `INA-Mapper-Raw/Mapper-tool-main/src/lib/io.ts`
- INA Mapper component graph store: `INA-Mapper-Raw/Mapper-tool-main/src/stores/component-network.ts`
- INA Mapper connection schema: `INA-Mapper-Raw/Mapper-tool-main/src/lib/schema.ts`
- INA Mapper edge model: `INA-Mapper-Raw/Mapper-tool-main/src/lib/edge.ts`
- Our component-level view: `map/src/components/StatementGraph.jsx`
- Our statement node: `map/src/components/statementNode.jsx`
- Our component-level transform: `map/src/lib/statementTransform.js`
- Our full component graph transform: `map/src/lib/transform.js`
- Our lowerer/compiler: `nabdico/ir/lower.py`, `nabdico/compiler.py`

## Current DIAD mapper behavior

### Full Component Network

The current full graph in `map/src/lib/transform.js` renders unique endpoint IDs from `map_edges` as graph nodes:

- `actor_class:*`
- `condition:*`
- `rule:*`
- `action_class:*`
- `object_class:*`
- `nesting:*`

This is structurally useful because edges are honest reflections of compiler output. The issue is that it is not statement-container based. If two rules use `actor_class:public_agent`, they share one global actor node. That is correct for a global dependency graph, but it is not the same as an institutional statement diagram.

### Component Level Network

The current component-level network in `map/src/lib/statementTransform.js` creates one React Flow node per rule:

```text
rule:PBE-01
rule:PBE-03
rule:CONST-SESSION-001
```

The visible internal grammar pieces are rendered inside `map/src/components/statementNode.jsx` as spans:

- activation conditions
- actor
- deontic
- aims/actions
- objects
- execution constraints

However, those internal pieces are not React Flow nodes. They do not have stable graph IDs, their own handles, or their own edges. The only actual cross-box handles are the statement node handles:

```jsx
<Handle type="target" position={Position.Right} />
...
<Handle type="source" position={Position.Left} className="ig-out-handle" />
```

As a result, `component_condition` and `event_activation` edges are rendered as rule-to-rule edges even when the semantic relationship is really condition-to-constituted-condition or emitted-event-to-activation-condition.

## INA Mapper behavior

INA Mapper separates two graph modes:

1. Statement network: each statement is collapsed into one node.
2. Component network: each statement is a parent node with child component nodes.

The second mode is the relevant model for us.

### Parent statement containers

INA's `procesStatement` function creates a parent statement node:

```ts
const statementNode: StatementNode = {
  id,
  type: "statement",
  data: { raw: statement, label },
  position: { x: 0, y: 0 },
  style: {
    width: 940,
    height: Math.max(DEFAULT_STATEMENT_HEIGHT, maxComponentHeight),
  },
};
```

Then it creates child nodes with `parentId: id` and `extent: "parent"`. This means the components live inside the statement container as graph nodes, not just as decorative labels.

Examples:

```ts
const attributeNode: AttributeNode = {
  id: `${id}-Attribute`,
  type: "Attribute",
  data: { label: statement.Attribute },
  position: { x: 240, y: 30 },
  parentId: id,
  extent: "parent",
};
```

INA repeats this pattern for:

- Attribute
- Aim
- Direct Object
- Indirect Object
- Activation Condition
- Execution Constraint

### Internal component edges

INA also adds internal edges inside each statement:

```text
Activation Condition -> Attribute
Attribute --Deontic--> Aim
Aim -> Direct Object
Direct Object -> Indirect Object
Aim -> Execution Constraint
```

The deontic is not just a chip between words; it is the label on the Attribute -> Aim edge. That is a better graph grammar.

### Cross-statement component edges

INA stores cross-statement connections as structured records:

```ts
source_statement
source_component
target_statement
target_component
driven_by
```

Then `applyConnectionsChanges` builds graph edges like this:

```ts
builderDrivenConnectionEdge(
  id,
  connection.source_statement + "-" + connection.source_component,
  connection.target_statement + "-" + connection.target_component,
  connection.driven_by,
)
```

This is the key improvement. A connection does not merely say:

```text
Statement A -> Statement B
```

It says:

```text
Statement A / Direct Object -> Statement B / Activation Condition
Statement A / Execution Constraint -> Statement B / Attribute
Statement A / Aim -> Statement B / Activation Condition
```

The relationship is visible at the correct institutional component.

## Data model comparison

### INA Mapper

INA has an explicit connection schema:

```text
source_statement
source_component
target_statement
target_component
driven_by
```

Allowed driven connection types:

- `actor`
- `outcome`
- `sanction`

Allowed component patterns include:

- Actor-driven: Direct Object, Indirect Object, or Execution Constraint -> Attribute
- Outcome-driven: Direct Object, Indirect Object, or Execution Constraint -> Activation Condition
- Sanction-driven: Aim -> Activation Condition

This gives the frontend enough information to render component-to-component relationships without guessing.

### DIAD Mapper

Our compiler emits `map_edges`, for example:

```json
{
  "from": "rule:PBE-01",
  "label": "scoped_session_exists",
  "to": "rule:CONST-SESSION-001",
  "type": "component_condition"
}
```

This tells the mapper that `PBE-01` depends on `CONST-SESSION-001`, but it does not encode the exact component endpoint in graph terms.

The source endpoint can often be inferred from the edge label:

- If `label` is in the source rule's execution constraints, source is `Execution Condition: scoped_session_exists`.
- If `label` is in the source rule's activation conditions, source is `Activation Condition: scoped_session_exists`.

The target endpoint is harder. For a constitutive rule, the target might be:

- a constituted condition, such as `scoped_session_exists`
- a constituted entity, such as `scoped_session`
- a constitutive function, such as `exists_as_valid_session`
- the whole constitutive statement if no more specific output is available

Currently the compiled `map_edges` do not expose target-side constituted-condition nodes. They exist in `norm.constituted_conditions` and `norm.constituted_entity`, but the view does not render them as graph endpoints.

## Visual model comparison

### INA Mapper visual strengths

INA's component network is more expressive because:

- Components are nodes, not just labels.
- Internal statement grammar is graph structure.
- Deontic is an edge label.
- Cross-statement connections attach to real components.
- Parent containers preserve statement identity without hiding component structure.
- Handles are component-specific and typed by connection kind.
- The same connection model can support interaction, validation, export, metrics, and search.

### DIAD Mapper visual strengths

Our mapper already has some advantages worth keeping:

- It is generated directly from canonical YAML through the nABDICO compiler.
- It distinguishes nABDICO edge types: `A`, `B`, `I`, `C.activation`, `C.execution`, `component_condition`, `event_activation`, and `n`.
- It can render filtered scenario views from `diad-sandbox/views/*.yaml`.
- It shows workflow stage, institutional level, statement type, and IAD tags.
- It already has symbolic event-chain edges from emitted events to activation conditions.

The issue is not that our mapper lacks data. The issue is that the component-level view does not preserve component identity as graph structure.

## Gap analysis

| Area | INA Mapper | DIAD Mapper today | Gap |
| --- | --- | --- | --- |
| Statement representation | Parent container with child component nodes | One statement node with internal chips | Our chips cannot be graph endpoints |
| Internal grammar | Component edges inside statement | Flex layout of chips | Internal relations are visual, not graph semantics |
| Cross-statement links | Component-to-component | Rule-to-rule | Endpoint precision is lost |
| Connection schema | Explicit source/target component fields | `map_edges` with rule-level cross links | Need endpoint metadata |
| Handles | Per component and per connection type | One source and one target per statement | Links cannot attach to exact components |
| Deontic | Edge label between Attribute and Aim | Text chip between actor and aim | Less graph-like |
| Constitutive outputs | Can target a component if modeled | Not rendered as target components | Need constituted condition/entity nodes |
| Interaction | Editable connections, typed validation | Read-only | Fine for now, but data model should not block future editing |

## Recommended target for our mapper

We should keep both graph modes, but redefine the second mode:

1. Keep "Component Network" as the global dependency graph.
2. Replace "Component Level Network" with an INA-style nested component graph.

The target visual structure should be:

```text
+-------------------------------------------------------------+
| PBE-01  regulative  intake                                  |
|                                                             |
| [Activation Condition] -> (Actor) --may_only--> [Action]    |
|                                      |                      |
|                                      v                      |
|                                [Object]                     |
|                                      |                      |
|                                      v                      |
|                         [Execution Conditions]              |
+-------------------------------------------------------------+

Execution Condition: scoped_session_exists
  -> Constituted Condition: scoped_session_exists
     inside CONST-SESSION-001
```

For nABDICO, the internal grammar should not copy INA exactly. INA's grammar is ADICO-oriented with Attribute and Aim. Our grammar is nABDICO-oriented:

- A: actor
- B: object
- D: deontic
- I: action/aim
- C.activation: activation condition
- C.execution: execution condition
- O: consequence
- n: nesting

So our component-level graph should adapt INA's container pattern while preserving nABDICO semantics.

## Proposed DIAD component node types

Inside each statement container, render these as real React Flow child nodes:

- `activation_condition`
- `actor`
- `deontic`
- `action`
- `object`
- `execution_condition`
- `consequence`
- `constituted_condition`
- `constituted_entity`
- `nesting`

Suggested node IDs:

```text
PBE-01::activation_condition::application_submission_requested
PBE-01::actor::external_agent
PBE-01::deontic::may_only
PBE-01::action::submit
PBE-01::object::public_interface
PBE-01::execution_condition::scoped_session_exists
CONST-SESSION-001::constituted_condition::scoped_session_exists
```

Do not reuse global IDs inside the component-level view. A `public_agent` used in two rules should appear once per statement container. This is what makes the graph readable as institutional statements.

## Proposed internal edges

For regulative statements:

```text
activation_condition -> actor
actor -> deontic
deontic -> action
action -> object
action -> execution_condition
action -> consequence
statement -> nesting
```

For constitutive statements:

```text
activation_condition -> constitutive_function
constituting_property -> constitutive_function
constitutive_function -> constituted_entity
constitutive_function -> constituted_condition
constitutive_function -> execution_condition
```

This is intentionally not identical to INA. It borrows the nested component design but respects nABDICO's grammar.

## Proposed cross-statement edges

### `component_condition`

Current:

```text
rule:PBE-01 -> rule:CONST-SESSION-001
label: scoped_session_exists
```

Target:

```text
PBE-01::execution_condition::scoped_session_exists
  -> CONST-SESSION-001::constituted_condition::scoped_session_exists
```

Fallback if the target has no matching constituted condition:

```text
PBE-01::execution_condition::scoped_session_exists
  -> CONST-SESSION-001::statement
```

### `event_activation`

Current:

```text
rule:DEMO-VERIFY-IDENTITY-001 -> rule:DEMO-ACTIVATE-APPLICATION-001
label: identity_verified
```

Target:

```text
DEMO-VERIFY-IDENTITY-001::consequence::emit_identity_verified
  -> DEMO-ACTIVATE-APPLICATION-001::activation_condition::identity_verified
```

Fallback if consequence nodes are not implemented yet:

```text
DEMO-VERIFY-IDENTITY-001::action::verify_identity
  -> DEMO-ACTIVATE-APPLICATION-001::activation_condition::identity_verified
```

### Horizontal/nesting links

Current data is weak here. Some rules declare `before` or `after`, but do not name a partner rule. We should not invent rule-to-rule sequencing edges. Instead:

- Render `nesting:horizontal` inside the statement as a local node.
- Only draw statement-to-statement nesting edges when the source data names the partner.
- Keep the existing honest fallback: generic nesting hub or local nesting chip.

## Required compiler/data changes

The cleanest solution is to enrich compiler output. Avoid making the frontend infer too much from labels.

Add a new generated field, for example:

```json
"component_links_expanded": [
  {
    "type": "component_condition",
    "label": "scoped_session_exists",
    "source_rule": "PBE-01",
    "source_component": "execution_condition",
    "source_value": "scoped_session_exists",
    "target_rule": "CONST-SESSION-001",
    "target_component": "constituted_condition",
    "target_value": "scoped_session_exists"
  }
]
```

For event links:

```json
"event_links_expanded": [
  {
    "type": "event_activation",
    "label": "identity_verified",
    "source_rule": "DEMO-VERIFY-IDENTITY-001",
    "source_component": "consequence",
    "source_value": "emit_identity_verified",
    "target_rule": "DEMO-ACTIVATE-APPLICATION-001",
    "target_component": "activation_condition",
    "target_value": "identity_verified"
  }
]
```

This would let the frontend remain simple and deterministic.

## Frontend implementation plan

### Phase 1: Build the nested read-only component graph

Create a new transform, for example:

```text
map/src/lib/nestedStatementTransform.js
```

It should return:

- parent statement nodes
- child component nodes with `parentId`
- internal grammar edges
- external component-to-component edges

Create new node components:

```text
map/src/components/nestedNodes.jsx
```

Node types:

- `statementFrame`
- `activationCondition`
- `actor`
- `deontic`
- `action`
- `object`
- `executionCondition`
- `consequence`
- `constitutedCondition`
- `constitutedEntity`
- `nesting`

Create new edge types:

```text
map/src/components/nestedEdges.jsx
```

Edge kinds:

- `internal`
- `deontic`
- `component_condition`
- `event_activation`
- `nesting`

### Phase 2: Replace current Component Level Network tab

Update `map/src/components/StatementGraph.jsx` so it renders the nested graph instead of one statement node with chips.

The top-level tabs can remain:

- `Component Network`
- `Component Level Network`

But the second tab should become "INA-style nested component graph" behavior.

### Phase 3: Improve compiler output

Update `nabdico/ir/model.py` to allow new fields:

```python
component_links_expanded: list[dict[str, str]] = Field(default_factory=list)
event_links_expanded: list[dict[str, str]] = Field(default_factory=list)
```

Update `nabdico/compiler.py` and `nabdico/ir/lower.py` to produce the expanded links.

For backwards compatibility, keep `map_edges` unchanged.

### Phase 4: Add tests

Add compiler tests that assert:

- `PBE-01` links `execution_condition:scoped_session_exists` to `CONST-SESSION-001`.
- `PBE-07` links `execution_condition:valid_approval_exists_in_canonical_record` to `CONST-VALID-APPROVAL-001`.
- Demo event chain links connect emitted consequences to activation conditions.

Add frontend transform tests if a test setup is added later.

## Practical inference rules if compiler changes are deferred

If we want a quick frontend-only prototype, we can infer endpoints like this:

For `component_condition`:

1. Source rule = `e.from.replace("rule:", "")`.
2. Target rule = `e.to.replace("rule:", "")`.
3. Label = `e.label`.
4. If label is in source `guard.execution_constraints`, source component is `execution_condition`.
5. Else if label is in source `guard.activation_conditions`, source component is `activation_condition`.
6. Else source component is `statement`.
7. If label is in target `norm.constituted_conditions`, target component is `constituted_condition`.
8. Else if target `norm.constituted_entity.entity_type` plus `_exists` equals label, target component is `constituted_entity`.
9. Else target component is `statement`.

For `event_activation`:

1. Source rule = `e.from.replace("rule:", "")`.
2. Target rule = `e.to.replace("rule:", "")`.
3. Label = `e.label`.
4. Target component is `activation_condition` if label appears in target `guard.activation_conditions`.
5. Source component is `consequence` if `emit_${label}` appears in source `consequence.on_compliance.actions`.
6. Else source component is `statement`.

This is acceptable for a prototype, but the compiler should eventually own this mapping.

## Design risks and open decisions

### Risk: misleading target endpoints

If the frontend guesses that a condition maps to a constituted condition, the diagram may imply a stronger semantic relation than the source rule actually states. This is why expanded compiler metadata is preferable.

### Risk: too many component nodes

Some rules have multiple activation conditions, action classes, and execution constraints. The graph must support variable-height statement containers and stable child layout. INA handles this with fixed component positions and dynamic statement height. We should do the same.

### Open decision: how to render constitutive statements

INA's component model is built around Attribute/Aim/Object. nABDICO constitutive statements need their own layout. We should not squeeze them into regulative grammar. They need nodes for:

- constituting properties
- constitutive function
- constituted entity
- constituted conditions
- nonfulfillment effect

### Open decision: whether deontic is node or edge

INA uses deontic as an edge label. For nABDICO, either is defensible:

- Edge label: cleaner graph, closer to INA.
- Node: easier to color and inspect deontic operator as a grammar component.

Recommendation: render deontic as an edge label in the nested component graph, but keep it in node data for search/filtering.

### Open decision: read-only vs editable

INA supports interactive connection editing. Our mapper is currently read-only and generated from YAML. Recommendation: keep it read-only for now. Build the data model in a way that would support editing later, but do not add editing before the grammar semantics are settled.

## Recommended next step

Implement the nested component-level graph as a new transform while keeping `map_edges` and the global Component Network intact.

Best first milestone:

1. Parent statement frames with child component nodes.
2. Internal nABDICO grammar edges.
3. Frontend-inferred `component_condition` and `event_activation` component endpoints.
4. No compiler changes yet.
5. Validate on `simple_identity_activation_demo`, `pbe_identity_demo`, and `pbe_payment_demo`.

Best second milestone:

1. Add explicit expanded endpoint metadata to compiler output.
2. Remove or reduce frontend inference.
3. Add tests for expanded links.

## Bottom line

INA Mapper is better here because it uses a nested component graph, not because its visual styling is nicer. Our current component-level view looks like a component graph, but technically it is still a statement graph with decorative internal chips. To match INA's strength while preserving nABDICO semantics, we should make each nABDICO grammar component a real child node inside a statement container and connect cross-rule dependencies to those child nodes.

