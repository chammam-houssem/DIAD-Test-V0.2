// RuleGraph.jsx
// Read-only React Flow canvas rendering the full component network. When a rule
// is selected, nodes/edges outside that rule's subgraph are dimmed (no editing).
import { useMemo } from "react";
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  MarkerType,
} from "@xyflow/react";
import { nodeTypes, NODE_COLOR } from "./nodeTypes.jsx";
import { edgeTypes, EDGE_STYLE } from "./edgeTypes.jsx";
import { relatedIds } from "../lib/transform.js";

export default function RuleGraph({ rules, nodes, edges, selectedRuleId }) {
  const focus = useMemo(
    () => (selectedRuleId ? relatedIds(rules, selectedRuleId) : null),
    [rules, selectedRuleId],
  );

  const displayNodes = useMemo(
    () =>
      nodes.map((n) => {
        const dimmed = focus && !focus.has(n.id);
        return { ...n, style: { ...n.style, opacity: dimmed ? 0.12 : 1 } };
      }),
    [nodes, focus],
  );

  const displayEdges = useMemo(
    () =>
      edges.map((e) => {
        const inFocus = !focus || (focus.has(e.source) && focus.has(e.target));
        const stroke = (EDGE_STYLE[e.data?.kind] || EDGE_STYLE.n).stroke;
        return {
          ...e,
          style: { opacity: inFocus ? 1 : 0.08 },
          markerEnd: { type: MarkerType.ArrowClosed, color: stroke },
        };
      }),
    [edges, focus],
  );

  return (
    <ReactFlow
      nodes={displayNodes}
      edges={displayEdges}
      nodeTypes={nodeTypes}
      edgeTypes={edgeTypes}
      fitView
      minZoom={0.2}
      nodesConnectable={false}
      nodesDraggable
      proOptions={{ hideAttribution: true }}
    >
      <Background gap={20} color="#e2e8f0" />
      <Controls showInteractive={false} />
      <MiniMap
        pannable
        zoomable
        nodeColor={(n) => NODE_COLOR[n.type] || "#cbd5e1"}
      />
    </ReactFlow>
  );
}
