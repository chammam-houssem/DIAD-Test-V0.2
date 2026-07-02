// NestedGraph.jsx
// The "Nested Statement Network" canvas: statement containers with component
// child nodes (React Flow subflow), cross-rule edges attached to compiled
// component endpoints. Read-only; built entirely from graph.json.
import { useMemo } from "react";
import { ReactFlow, Background, Controls } from "@xyflow/react";
import { nestedNodeTypes } from "./nestedNodes.jsx";
import { nestedTransform } from "../lib/nestedTransform.js";

export default function NestedGraph({ graph }) {
  const { nodes, edges } = useMemo(() => nestedTransform(graph), [graph]);

  return (
    <div className="statement-canvas">
      <h2 className="statement-canvas__title">Nested Statement Network</h2>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nestedNodeTypes}
        fitView
        minZoom={0.15}
        nodesConnectable={false}
        proOptions={{ hideAttribution: true }}
      >
        <Background gap={20} color="#e2e8f0" />
        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  );
}
