// nestedTransform.js
// Builds the "Nested Statement Network" from the compiler's global component
// graph (graph.json). Statement nodes become React Flow parent containers and
// every compiled component endpoint becomes an addressable child node inside
// its container (React Flow parentId subflow). Cross-rule edges attach
// directly to those component endpoints — nothing is guessed here: every node
// id, endpoint, interface, and derivation comes from compiled metadata.

const HEADER_H = 34;
const ROW_H = 30;
const PAD_X = 14;
const PAD_BOTTOM = 12;
const COL_GAP = 320;
const CONTAINER_MIN_W = 280;
const STACK_GAP = 56;

// Institutional order for component rows inside a statement container.
const COMPONENT_ORDER = [
  "C.activation",
  "A",
  "I",
  "B",
  "C.execution",
  "O.on_compliance",
  "entity",
];

const LEVEL_COLUMN = { constitutional: 0, collective_choice: 1, operational: 2 };

// Cross-rule edge styling by compiled interface/type.
const CROSS_STYLE = {
  component_condition: { stroke: "#22c55e", fill: "#15803d", bg: "#f0fdf4", dash: undefined },
  event_activation: { stroke: "#0ea5e9", fill: "#0369a1", bg: "#f0f9ff", dash: "4 3" },
};

function pretty(name) {
  return String(name).replace(/_/g, " ");
}

function chipWidth(label) {
  return Math.min(Math.max(label.length * 6.4 + 60, 150), 360);
}

// Order statements by the compiled workflow chain (event_activation edges)
// so the canvas reads top-to-bottom in institutional sequence; statements
// outside any chain keep a deterministic id order.
function orderStatements(statements, edges) {
  const ids = statements.map((s) => s.id);
  const idSet = new Set(ids);
  const succ = new Map();
  const indeg = new Map(ids.map((id) => [id, 0]));
  for (const e of edges) {
    if (e.type !== "event_activation") continue;
    const s = `rule::${e.source.rule_id}`;
    const t = `rule::${e.target.rule_id}`;
    if (!idSet.has(s) || !idSet.has(t)) continue;
    if (!succ.has(s)) succ.set(s, []);
    succ.get(s).push(t);
    indeg.set(t, indeg.get(t) + 1);
  }
  const queue = ids.filter((id) => indeg.get(id) === 0).sort();
  const out = [];
  while (queue.length) {
    const id = queue.shift();
    out.push(id);
    for (const t of succ.get(id) || []) {
      indeg.set(t, indeg.get(t) - 1);
      if (indeg.get(t) === 0) {
        queue.push(t);
        queue.sort();
      }
    }
  }
  for (const id of ids) if (!out.includes(id)) out.push(id);
  const rank = new Map(out.map((id, i) => [id, i]));
  return [...statements].sort((a, b) => rank.get(a.id) - rank.get(b.id));
}

/**
 * @param {{nodes: Array, edges: Array}} graph parsed graph.json
 * @returns {{nodes: Array, edges: Array}} React Flow graph with nested containers
 */
export function nestedTransform(graph) {
  const statements = graph.nodes.filter((n) => n.kind === "rule");
  const components = graph.nodes.filter((n) => n.kind === "component");

  const childrenByRule = new Map();
  for (const c of components) {
    if (!childrenByRule.has(c.parent)) childrenByRule.set(c.parent, []);
    childrenByRule.get(c.parent).push(c);
  }

  const nodes = [];
  const columnY = new Map(); // column index -> running y offset

  const sortedStatements = orderStatements(statements, graph.edges);
  for (const stmt of sortedStatements) {
    const children = (childrenByRule.get(stmt.id) || []).slice().sort((a, b) => {
      const ka = COMPONENT_ORDER.indexOf(a.component);
      const kb = COMPONENT_ORDER.indexOf(b.component);
      if (ka !== kb) return ka - kb;
      return a.id.localeCompare(b.id);
    });

    const width = Math.max(
      CONTAINER_MIN_W,
      ...children.map((c) => chipWidth(pretty(c.label)) + 2 * PAD_X)
    );
    const height = HEADER_H + children.length * ROW_H + PAD_BOTTOM;

    const col = LEVEL_COLUMN[stmt.data?.institutional_level] ?? 2;
    const x = col * (CONTAINER_MIN_W + COL_GAP);
    const y = columnY.get(col) ?? 0;
    columnY.set(col, y + height + STACK_GAP);

    nodes.push({
      id: stmt.id,
      type: "statementContainer",
      position: { x, y },
      style: { width, height },
      data: {
        rule_id: stmt.rule_id,
        statement_type: stmt.data?.statement_type,
        workflow_stage: stmt.data?.workflow_stage,
        deontic: stmt.data?.deontic_operator,
      },
    });

    children.forEach((c, i) => {
      nodes.push({
        id: c.id,
        type: "componentChip",
        parentId: stmt.id,
        extent: "parent",
        draggable: false,
        position: { x: PAD_X, y: HEADER_H + i * ROW_H },
        style: { width: chipWidth(pretty(c.label)) },
        data: {
          label: pretty(c.label),
          component: c.component,
          ref: c.ref || null,
          wip: c.data?.properties?.canonical_status === "in_progress",
        },
      });
    });
  }

  // Cross-rule edges attach to compiled component endpoints (child node ids).
  const edges = [];
  for (const e of graph.edges) {
    const style = CROSS_STYLE[e.type];
    if (!style) continue;
    edges.push({
      id: e.edge_id,
      source: e.source.id,
      target: e.target.id,
      type: "smoothstep",
      label: e.label ? pretty(e.label) : undefined,
      labelStyle: { fontSize: 10, fill: style.fill },
      labelBgStyle: { fill: style.bg },
      style: { stroke: style.stroke, strokeWidth: 2, strokeDasharray: style.dash },
      markerEnd: { type: "arrowclosed", color: style.stroke },
      data: { interface: e.interface, derivation: e.derivation },
    });
  }

  return { nodes, edges };
}
