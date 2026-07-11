// nestedTransform.js
// Builds the "Nested Statement Network" from the compiler's global component
// graph (graph.json). Statement nodes become React Flow parent containers and
// every compiled component endpoint becomes an addressable child node inside
// its container (React Flow parentId subflow). Cross-rule edges attach
// directly to those component endpoints — nothing is guessed here: every node
// id, endpoint, interface, and derivation comes from compiled metadata.

// A statement reads left-to-right as a sentence: Actor · Deontic · Aim ·
// Conditions · Object · Or-else. Each grammar role is a column; multiple
// components in the same role stack vertically within that column. Statements
// are stacked top-to-bottom in workflow order.
const LANE_TOP = 60;
const ROW_GAP = 84;
const COL_W = 214;
const CHIP_W = 190;
const PAD_L = 22;
const PAD_R = 28;
const CONTAINER_MIN_H = 132;
const STACK_GAP = 56;

// Institutional order for components inside a statement (also the tie-break
// order when several share a column).
const COMPONENT_ORDER = [
  "A",
  "D",
  "I",
  "C.activation",
  "C.execution",
  "B",
  "O.on_compliance",
  "O.on_failure",
  "entity",
];

// Left-to-right column for each grammar role.
const COLUMN_INDEX = {
  A: 0,
  D: 1,
  I: 2,
  "C.activation": 3,
  "C.execution": 3,
  B: 4,
  entity: 4,
  "O.on_compliance": 5,
  "O.on_failure": 5,
};

function columnIndex(component) {
  return COLUMN_INDEX[component] ?? 2;
}

// Cross-rule edge styling by compiled interface/type.
const CROSS_STYLE = {
  component_condition: { stroke: "#22c55e", fill: "#15803d", bg: "#f0fdf4", dash: undefined },
  event_activation: { stroke: "#0ea5e9", fill: "#0369a1", bg: "#f0f9ff", dash: "4 3" },
};
const INTERNAL_STYLE = { stroke: "#94a3b8", fill: "#475569", bg: "#f8fafc", dash: "3 4" };

function pretty(name) {
  return String(name).replace(/_/g, " ");
}

function chipWidth(label) {
  return Math.min(Math.max(label.length * 6.2 + 44, 150), CHIP_W);
}

function componentRank(component) {
  const rank = COMPONENT_ORDER.indexOf(component);
  return rank === -1 ? COMPONENT_ORDER.length : rank;
}

// Container box size from how many components land in each column.
function layoutMetrics(columnCounts) {
  let maxRows = 1;
  let maxCol = 0;
  for (const [col, count] of columnCounts) {
    maxRows = Math.max(maxRows, count);
    maxCol = Math.max(maxCol, col);
  }
  const width = PAD_L + maxCol * COL_W + CHIP_W + PAD_R;
  const height = Math.max(CONTAINER_MIN_H, LANE_TOP + maxRows * ROW_GAP + 20);
  return { width, height };
}

function componentPosition(component, indexInColumn) {
  return {
    x: PAD_L + columnIndex(component) * COL_W,
    y: LANE_TOP + indexInColumn * ROW_GAP,
  };
}

function displayKind(component) {
  if (component === "A") return "Actor";
  if (component === "D") return "Deontic";
  if (component === "I") return "Aim";
  if (component === "B") return "Object";
  if (component === "C.activation") return "Activation_Condition";
  if (component === "C.execution") return "Verification_Condition";
  if (component === "O.on_compliance") return "On_Compliance";
  if (component === "O.on_failure") return "On_Failure";
  if (component === "entity") return "Object";
  return component;
}

function objectKind(component) {
  const kind = component.data?.properties?.direct_object_kind;
  // Only badge a declared kind; an undeclared one is left off the chip (the
  // dossier still reports it) so the chip stays a single clean line.
  return kind ? pretty(kind) : null;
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
  const statementById = new Map(statements.map((stmt) => [stmt.id, stmt]));

  const childrenByRule = new Map();
  for (const c of components) {
    if (!childrenByRule.has(c.parent)) childrenByRule.set(c.parent, []);
    childrenByRule.get(c.parent).push(c);
  }

  const linksByNode = new Map();
  for (const e of graph.edges) {
    if (!CROSS_STYLE[e.type]) continue;
    for (const [side, endpoint, other] of [
      ["source", e.source, e.target],
      ["target", e.target, e.source],
    ]) {
      if (!linksByNode.has(endpoint.id)) linksByNode.set(endpoint.id, []);
      linksByNode.get(endpoint.id).push({
        side,
        type: e.type,
        label: e.label ? pretty(e.label) : "",
        rule_id: other.rule_id || null,
        node_id: other.id,
      });
    }
  }

  const nodes = [];
  const internalEdges = [];
  let stackY = 0; // running y offset for the single top-to-bottom stack

  const sortedStatements = orderStatements(statements, graph.edges);
  for (const stmt of sortedStatements) {
    const children = [...(childrenByRule.get(stmt.id) || [])].sort((a, b) => {
      const ka = componentRank(a.component);
      const kb = componentRank(b.component);
      if (ka !== kb) return ka - kb;
      return a.id.localeCompare(b.id);
    });

    const columnCounts = new Map();
    for (const child of children) {
      const col = columnIndex(child.component);
      columnCounts.set(col, (columnCounts.get(col) || 0) + 1);
    }
    const metrics = layoutMetrics(columnCounts);
    const width = metrics.width;
    const height = metrics.height;

    const x = 0;
    const y = stackY;
    stackY += height + STACK_GAP;

    nodes.push({
      id: stmt.id,
      type: "statementContainer",
      position: { x, y },
      style: { width, height },
      data: {
        rule_id: stmt.rule_id,
        statement_type: stmt.data?.statement_type,
        institutional_level: stmt.data?.institutional_level,
        workflow_stage: stmt.data?.workflow_stage,
        deontic: stmt.data?.deontic_operator,
        component_count: children.length,
      },
    });

    const seenInColumn = new Map();
    children.forEach((c) => {
      const col = columnIndex(c.component);
      const indexInColumn = seenInColumn.get(col) || 0;
      seenInColumn.set(col, indexInColumn + 1);
      const linked = linksByNode.get(c.id) || [];
      const parentStatement = statementById.get(c.parent);
      nodes.push({
        id: c.id,
        type: "componentChip",
        parentId: stmt.id,
        extent: "parent",
        position: componentPosition(c.component, indexInColumn),
        style: { width: chipWidth(pretty(c.label)) },
        data: {
          label: pretty(c.label),
          component: c.component,
          displayKind: displayKind(c.component),
          ref: c.ref || null,
          rule_id: stmt.rule_id,
          statement_type: parentStatement?.data?.statement_type || null,
          institutional_level: parentStatement?.data?.institutional_level || null,
          workflow_stage: parentStatement?.data?.workflow_stage || null,
          derivation: c.data?.derivation || null,
          links: linked,
          icon: c.component === "B" || c.component === "entity" ? objectKind(c) : null,
          visual: false,
          wip: c.data?.properties?.canonical_status === "in_progress",
        },
      });
    });

    const byComponent = new Map();
    for (const child of children) {
      if (!byComponent.has(child.component)) byComponent.set(child.component, []);
      byComponent.get(child.component).push(child);
    }
    const first = (component) => byComponent.get(component)?.[0];
    const all = (component) => byComponent.get(component) || [];
    const addInternal = (source, target, kind = "internal") => {
      if (!source || !target) return;
      internalEdges.push({
        id: `${kind}::${source.id}->${target.id}`,
        source: source.id,
        target: target.id,
        type: "smoothstep",
        style: {
          stroke: INTERNAL_STYLE.stroke,
          strokeWidth: 1.4,
          strokeDasharray: INTERNAL_STYLE.dash,
        },
        markerEnd: { type: "arrowclosed", color: INTERNAL_STYLE.stroke },
        data: {
          kind: "internal",
          sourceRule: stmt.rule_id,
          targetRule: stmt.rule_id,
        },
      });
    };

    addInternal(first("A"), first("D"));
    addInternal(first("D") || first("A"), first("I"));
    const conditions = [...all("C.activation"), ...all("C.execution")];
    const conditionSource = first("I") || first("D") || first("A");
    for (const condition of conditions) addInternal(conditionSource, condition, "condition-entry");
    const object = first("B") || first("entity");
    if (conditions.length) {
      for (const condition of conditions) addInternal(condition, object, "condition-merge");
    } else {
      addInternal(conditionSource, object);
    }
    const finalMain = object || conditionSource;
    addInternal(finalMain, first("O.on_compliance"), "outcome-compliance");
    addInternal(finalMain, first("O.on_failure"), "outcome-failure");
  }

  // Cross-rule edges attach to compiled component endpoints (child node ids).
  const edges = [...internalEdges];
  for (const e of graph.edges) {
    const style = CROSS_STYLE[e.type];
    if (!style) continue;
    edges.push({
      id: e.edge_id,
      source: e.source.id,
      target: e.target.id,
      type: "smoothstep",
      label: e.label ? pretty(e.label) : undefined,
      labelStyle: { fontSize: 10, fontWeight: 700, fill: style.fill },
      labelBgStyle: { fill: style.bg, fillOpacity: 0.96 },
      labelBgPadding: [5, 3],
      style: { stroke: style.stroke, strokeWidth: 2, strokeDasharray: style.dash },
      markerEnd: { type: "arrowclosed", color: style.stroke },
      data: {
        kind: e.type,
        interface: e.interface,
        derivation: e.derivation,
        sourceRule: e.source.rule_id || null,
        targetRule: e.target.rule_id || null,
      },
    });
  }

  return { nodes, edges };
}
