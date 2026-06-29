// statementTransform.js
// Builds the "Component Level Network" — a simpler, statement-centric view.
// Each rule becomes ONE box (like the INA mapper's F0/F1/F2 statement boxes)
// with its grammar components laid out inside in institutional order. The only
// cross-box edges are the rule-to-rule `component_condition` links.
//
// Components are derived entirely from each rule's map_edges; the deontic word
// comes from norm.deontic_operator.

const COL_LEFT_X = 0; // constitutional institutions (the "components")
const COL_RIGHT_X = 860; // operational rules that reference them
const V_GAP = 250;

function pretty(id) {
  const name = id.includes(":") ? id.slice(id.indexOf(":") + 1) : id;
  return name.replace(/_/g, " ");
}

// Pull the grammar components for one rule out of its map_edges.
function componentsOf(rule) {
  const edges = rule.map_edges || [];
  const ruleId = `rule:${rule.rule_id}`;
  const activation = [];
  const execution = [];
  const aims = [];
  const objects = [];
  let actor = null;

  for (const e of edges) {
    if (e.type === "A" && e.to === ruleId) actor = e.from;
    else if (e.type === "I" && e.from === ruleId) aims.push(e.to);
    else if (e.type === "B" && e.from === ruleId) objects.push(e.to);
    else if (e.type === "C.activation" && e.to === ruleId) activation.push(e.from);
    else if (e.type === "C.execution" && e.from === ruleId) execution.push(e.to);
  }

  return {
    actor: actor ? { id: actor, label: pretty(actor) } : null,
    aims: aims.map((id) => ({ id, label: pretty(id) })),
    objects: objects.map((id) => ({ id, label: pretty(id) })),
    activation: activation.map((id) => ({ id, label: pretty(id) })),
    execution: execution.map((id) => ({ id, label: pretty(id) })),
  };
}

/**
 * @param {Array} rules parsed rules.json
 * @returns {{nodes: Array, edges: Array}} React Flow graph for the statement view
 */
export function statementTransform(rules) {
  const nodes = [];
  let leftRow = 0;
  let rightRow = 0;

  for (const rule of rules) {
    const isConstitutional = rule.institutional_level === "constitutional";
    const x = isConstitutional ? COL_LEFT_X : COL_RIGHT_X;
    const y = (isConstitutional ? leftRow++ : rightRow++) * V_GAP;

    nodes.push({
      id: `rule:${rule.rule_id}`,
      type: "statement",
      position: { x, y },
      data: {
        rule_id: rule.rule_id,
        statement_type: rule.statement_type,
        institutional_level: rule.institutional_level,
        workflow_stage: rule.workflow_stage,
        deontic: rule.norm?.deontic_operator || null,
        ...componentsOf(rule),
      },
    });
  }

  // Cross-rule constitutive links (component_condition). The edge leaves the
  // source rule from the handle of the matching execution constraint (so it
  // appears to flow out of that condition, as in the reference screenshot).
  const edges = [];
  const seen = new Set();
  for (const rule of rules) {
    for (const e of rule.map_edges || []) {
      if (e.type !== "component_condition") continue;
      const id = `${e.from}->${e.to}`;
      if (seen.has(id)) continue;
      seen.add(id);
      edges.push({
        id,
        source: e.from,
        target: e.to,
        type: "smoothstep",
        label: e.label || undefined,
        labelStyle: { fontSize: 10, fill: "#15803d" },
        labelBgStyle: { fill: "#f0fdf4" },
        style: { stroke: "#22c55e", strokeWidth: 2 },
        markerEnd: { type: "arrowclosed", color: "#22c55e" },
      });
    }
  }

  return { nodes, edges };
}
