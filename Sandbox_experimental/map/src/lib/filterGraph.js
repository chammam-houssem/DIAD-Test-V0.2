// filterGraph.js
// Restrict the global component graph (graph.json) to a selected test
// structure's rules. JS port of `_filter_graph` in map/regen-data.py — keep
// this logic in sync with that function; it existed there only because the
// old pipeline filtered server-side per demo, but the graph shape and the
// filtering rule (rule-owned endpoints must ALL belong to the selection;
// referenced global vocabulary nodes are kept regardless) are unchanged.
//
// Keeps: edges whose rule-owned endpoints are all in `wanted`; nodes owned by
// `wanted` rules, plus global (non-rule-owned) nodes still referenced by a
// kept edge; gaps belonging to `wanted` rules.
export function filterGraph(graph, wantedRuleIds) {
  const wanted =
    wantedRuleIds instanceof Set ? wantedRuleIds : new Set(wantedRuleIds);

  const edges = (graph.edges || []).filter((edge) =>
    [edge.source, edge.target].every(
      (endpoint) => !endpoint?.rule_id || wanted.has(endpoint.rule_id),
    ),
  );

  const referenced = new Set();
  for (const edge of edges) {
    referenced.add(edge.source.id);
    referenced.add(edge.target.id);
  }

  const nodes = (graph.nodes || []).filter(
    (node) =>
      (node.rule_id && wanted.has(node.rule_id)) ||
      (!node.rule_id && referenced.has(node.id)),
  );

  const gaps = (graph.gaps || []).filter((gap) => wanted.has(gap.rule_id));

  return { ...graph, nodes, edges, gaps };
}
