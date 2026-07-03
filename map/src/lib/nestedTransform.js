// nestedTransform.js
// Builds the "Nested Statement Network" from the compiler's global component
// graph (graph.json). Statement nodes become React Flow parent containers and
// every compiled component endpoint becomes an addressable child node inside
// its container (React Flow parentId subflow). Cross-rule edges attach
// directly to those component endpoints — nothing is guessed here: every node
// id, endpoint, interface, and derivation comes from compiled metadata.

const HEADER_H = 50;
const CHIP_H = 64;
const PAD_X = 18;
const LANE_TOP = 92;
const ROW_GAP = 82;
const COL_GAP = 220;
const CONTAINER_W = 880;
const CONTAINER_MIN_H = 600;
const STACK_GAP = 140;

// Institutional order for component rows inside a statement container.
const COMPONENT_ORDER = [
  "C.activation",
  "C.execution",
  "A",
  "D",
  "I",
  "B",
  "O.on_compliance",
  "O.on_failure",
  "entity",
];

const LEVEL_COLUMN = { constitutional: 0, collective_choice: 1, operational: 2 };

// Cross-rule edge styling by compiled interface/type.
const CROSS_STYLE = {
  component_condition: { stroke: "#22c55e", fill: "#15803d", bg: "#f0fdf4", dash: undefined },
  event_activation: { stroke: "#0ea5e9", fill: "#0369a1", bg: "#f0f9ff", dash: "4 3" },
};
const INTERNAL_STYLE = { stroke: "#94a3b8", fill: "#475569", bg: "#f8fafc", dash: "3 4" };

function pretty(name) {
  return String(name).replace(/_/g, " ");
}

function chipWidth(label, component) {
  if (component === "C.activation" || component === "C.execution") return 330;
  if (component === "O.on_compliance" || component === "O.on_failure") return 280;
  if (component === "B" || component === "entity") return 320;
  return Math.min(Math.max(label.length * 6.2 + 88, 190), 300);
}

function componentRank(component) {
  const rank = COMPONENT_ORDER.indexOf(component);
  return rank === -1 ? COMPONENT_ORDER.length : rank;
}

function layoutMetrics(counts) {
  const conditionRows = Math.max(
    counts.get("C.activation") || 0,
    counts.get("C.execution") || 0,
    1
  );
  const aimRows = Math.max(counts.get("I") || 0, 1);
  const objectRows = Math.max(counts.get("B") || 0, counts.get("entity") || 0, 1);
  const actorY = LANE_TOP + conditionRows * ROW_GAP + 56;
  const deonticY = actorY + 72;
  const aimY = deonticY + 72;
  const objectY = aimY + aimRows * ROW_GAP + 42;
  const outcomeY = objectY + objectRows * ROW_GAP + 74;
  const height = Math.max(CONTAINER_MIN_H, outcomeY + CHIP_H + 70);
  return { actorY, deonticY, aimY, objectY, outcomeY, height };
}

function componentLane(component, metrics) {
  if (component === "C.activation") return { x: 52, y: LANE_TOP };
  if (component === "C.execution") return { x: 498, y: LANE_TOP };
  if (component === "A") return { x: 290, y: metrics.actorY };
  if (component === "D") return { x: 305, y: metrics.deonticY };
  if (component === "I") return { x: 290, y: metrics.aimY };
  if (component === "B") return { x: 280, y: metrics.objectY };
  if (component === "O.on_compliance") return { x: 130, y: metrics.outcomeY };
  if (component === "O.on_failure") return { x: 500, y: metrics.outcomeY };
  if (component === "entity") return { x: 280, y: metrics.objectY };
  return { x: PAD_X, y: metrics.aimY };
}

function componentPosition(component, indexInLane, metrics) {
  const lane = componentLane(component, metrics);
  return {
    x: lane.x,
    y: lane.y + indexInLane * ROW_GAP,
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

function objectIcon(label, ref) {
  const text = `${label || ""} ${ref || ""}`.toLowerCase();
  if (text.includes("spreadsheet") || text.includes("table") || text.includes("csv")) return "SHEET";
  if (text.includes("registry") || text.includes("database")) return "DATA";
  return "FILE";
}

function visualNode(stmt, component, label) {
  return {
    id: `visual::${stmt.id}::${component}`,
    component,
    data: { visual: true },
    kind: "component",
    label,
    parent: stmt.id,
    ref: null,
    rule_id: stmt.rule_id,
  };
}

function completeDecisionSlots(stmt, children) {
  const slots = [...children];
  const has = (component) => slots.some((child) => child.component === component);

  if (stmt.data?.deontic_operator && !has("D")) {
    slots.push(visualNode(stmt, "D", stmt.data.deontic_operator));
  }
  if (!has("O.on_compliance")) {
    slots.push(visualNode(stmt, "O.on_compliance", "compliance path"));
  }
  if (!has("O.on_failure")) {
    slots.push(visualNode(stmt, "O.on_failure", "violation / failure path"));
  }
  return slots;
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
  const columnY = new Map(); // column index -> running y offset

  const sortedStatements = orderStatements(statements, graph.edges);
  for (const stmt of sortedStatements) {
    const children = completeDecisionSlots(stmt, childrenByRule.get(stmt.id) || []).sort((a, b) => {
      const ka = componentRank(a.component);
      const kb = componentRank(b.component);
      if (ka !== kb) return ka - kb;
      return a.id.localeCompare(b.id);
    });

    const laneCounts = new Map();
    let maxLaneCount = 1;
    for (const child of children) {
      const count = (laneCounts.get(child.component) || 0) + 1;
      laneCounts.set(child.component, count);
      maxLaneCount = Math.max(maxLaneCount, count);
    }
    const metrics = layoutMetrics(laneCounts);
    const width = CONTAINER_W;
    const height = metrics.height;

    const col = LEVEL_COLUMN[stmt.data?.institutional_level] ?? 2;
    const x = col * (CONTAINER_W + COL_GAP);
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
        institutional_level: stmt.data?.institutional_level,
        workflow_stage: stmt.data?.workflow_stage,
        deontic: stmt.data?.deontic_operator,
        component_count: children.length,
      },
    });

    const seenInLane = new Map();
    children.forEach((c, i) => {
      const indexInLane = seenInLane.get(c.component) || 0;
      seenInLane.set(c.component, indexInLane + 1);
      const linked = linksByNode.get(c.id) || [];
      const parentStatement = statementById.get(c.parent);
      nodes.push({
        id: c.id,
        type: "componentChip",
        parentId: stmt.id,
        extent: "parent",
        position: componentPosition(c.component, indexInLane, metrics),
        style: { width: chipWidth(pretty(c.label), c.component) },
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
          icon: c.component === "B" || c.component === "entity" ? objectIcon(c.label, c.ref) : null,
          visual: Boolean(c.data?.visual),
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

    const actor = first("A") || first("entity") || first("I") || first("B");
    for (const condition of [...all("C.activation"), ...all("C.execution")]) {
      addInternal(condition, actor, "condition-merge");
    }
    addInternal(first("A"), first("D"));
    addInternal(first("D") || first("A"), first("I"));
    addInternal(first("I"), first("B") || first("entity"));
    const finalMain = first("B") || first("entity") || first("I");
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
