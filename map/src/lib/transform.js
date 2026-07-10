// transform.js
// Converts an array of CompiledRule objects (the compiler's JSON output) into
// React Flow { nodes, edges }. Nodes are the unique from/to endpoints found in
// every rule's `map_edges`; a node's type is the prefix before the first colon.
// Edges map directly from `map_edges`. Positions come from a deterministic
// layered layout so the graph is stable across reloads (a node-id keyed map of
// prior positions can be passed in to preserve a user's manual drag — the
// position-preservation idea adapted from the INA mapper store).

// Column index per node type. Activation vs execution conditions are split into
// separate columns based on edge direction so the graph reads left-to-right.
const COLUMN = {
  actor_class: 0,
  condition_activation: 1,
  rule: 2,
  action_class: 3,
  object_class: 3,
  condition_execution: 4,
  nesting: 5,
};

const COL_WIDTH = 300;
const ROW_HEIGHT = 110;

// Map a raw map_edges `type` to our edge-style kind (the edgeTypes color table).
// All edges render through one custom edge component keyed by `data.kind`.
export const EDGE_KIND = {
  A: "A",
  B: "B",
  I: "I",
  "C.activation": "C.activation",
  "C.execution": "C.execution",
  component_condition: "component_condition",
  event_activation: "event_activation",
  n: "n",
};

function prettify(name) {
  return name.replace(/_/g, " ");
}

function splitId(id) {
  const idx = id.indexOf(":");
  return { prefix: id.slice(0, idx), name: id.slice(idx + 1) };
}

// Derive the nesting label (e.g. "horizontal", "component_level") for a rule
// from its `n` edge target, if any. Returns null when the rule has no nesting.
function nestingLabelFor(rule) {
  const nEdge = (rule.map_edges || []).find((e) => e.type === "n");
  if (!nEdge) return null;
  return splitId(nEdge.to).name; // e.g. "nesting:horizontal" -> "horizontal"
}

/**
 * Build React Flow nodes + edges from compiled rules.
 * @param {Array} rules  parsed rules.json
 * @param {Map<string,{x:number,y:number}>} [prevPositions] optional prior positions by node id
 */
// Object-class node ids whose compiled B endpoint marks the file as being
// worked on (properties.canonical_status === "in_progress"). Read from the
// compiler's expanded_edges endpoint metadata — never guessed from labels.
export function workInProgressObjectIds(rules) {
  const ids = new Set();
  for (const r of rules) {
    for (const e of r.expanded_edges || []) {
      if (e.type !== "B") continue;
      if (e.source?.properties?.canonical_status === "in_progress") {
        ids.add(`object_class:${e.source.label}`);
      }
    }
  }
  return ids;
}

export function transform(rules, prevPositions) {
  // Index rule metadata by their node id ("rule:<id>") for node enrichment.
  const ruleById = new Map();
  for (const r of rules) ruleById.set(`rule:${r.rule_id}`, r);
  const wipObjects = workInProgressObjectIds(rules);

  // 1. Collect unique node ids and classify condition role from edge direction.
  const seen = new Map(); // id -> { prefix, name, role }
  const ensure = (id) => {
    if (!seen.has(id)) {
      const { prefix, name } = splitId(id);
      seen.set(id, { id, prefix, name, role: prefix });
    }
    return seen.get(id);
  };

  const rawEdges = [];
  for (const r of rules) {
    for (const e of r.map_edges || []) {
      const fromNode = ensure(e.from);
      const toNode = ensure(e.to);
      // Activation conditions are sources into a rule; execution conditions are
      // targets out of a rule. Tag the condition node so layout can split them.
      if (e.type === "C.activation" && fromNode.prefix === "condition") {
        fromNode.role = "condition_activation";
      }
      if (e.type === "C.execution" && toNode.prefix === "condition") {
        toNode.role = "condition_execution";
      }
      rawEdges.push(e);
    }
  }

  // 2. Lay out nodes in columns, stacked & vertically centered within each column.
  const byColumn = new Map();
  for (const node of seen.values()) {
    const col = COLUMN[node.role] ?? COLUMN[node.prefix] ?? 2;
    if (!byColumn.has(col)) byColumn.set(col, []);
    byColumn.get(col).push(node);
  }

  const nodes = [];
  for (const [col, list] of byColumn) {
    list.sort((a, b) => a.id.localeCompare(b.id)); // deterministic ordering
    const n = list.length;
    list.forEach((node, i) => {
      const fallback = {
        x: col * COL_WIDTH,
        y: (i - (n - 1) / 2) * ROW_HEIGHT,
      };
      const position =
        (prevPositions && prevPositions.get(node.id)) || fallback;

      const data = { label: prettify(node.name), prefix: node.prefix };
      if (node.prefix === "object_class" && wipObjects.has(node.id)) {
        data.wip = true;
      }
      if (node.prefix === "rule") {
        const rule = ruleById.get(node.id);
        if (rule) {
          data.rule_id = rule.rule_id;
          data.statement_type = rule.statement_type;
          data.institutional_level = rule.institutional_level;
          data.workflow_stage = rule.workflow_stage;
          data.iad_rule_type = rule.iad_rule_type || [];
          data.nesting = nestingLabelFor(rule);
        }
      }

      nodes.push({
        id: node.id,
        type: node.prefix, // matches keys in nodeTypes.jsx
        position,
        data,
      });
    });
  }

  // 3. Build edges directly from map_edges (deduped by from/to/type).
  const edgeSeen = new Set();
  const edges = [];
  for (const e of rawEdges) {
    const id = `${e.from}->${e.to}:${e.type}`;
    if (edgeSeen.has(id)) continue;
    edgeSeen.add(id);
    edges.push({
      id,
      source: e.from,
      target: e.to,
      type: "rel", // single custom edge styled by data.kind
      data: { kind: EDGE_KIND[e.type] || e.type, label: e.label || null },
    });
  }

  return { nodes, edges };
}

/**
 * Set of node ids touched by a single rule's map_edges (the rule node plus all
 * its endpoints). Used to highlight one rule's subgraph and dim the rest.
 */
export function relatedIds(rules, ruleId) {
  const rule = rules.find((r) => r.rule_id === ruleId);
  const ids = new Set();
  if (!rule) return ids;
  ids.add(`rule:${ruleId}`);
  for (const e of rule.map_edges || []) {
    ids.add(e.from);
    ids.add(e.to);
  }
  return ids;
}
