// StatementGraph.jsx
// The "Component Level Network" canvas: each rule is one statement box, with the
// rule-to-rule constitutive links drawn between them. Read-only, full width.
import { useMemo } from "react";
import { ReactFlow, Background, Controls } from "@xyflow/react";
import { statementNodeTypes } from "./statementNode.jsx";
import { statementTransform } from "../lib/statementTransform.js";

export default function StatementGraph({ rules, onSelectRule }) {
  const { nodes, edges } = useMemo(() => statementTransform(rules), [rules]);

  return (
    <div className="statement-canvas">
      <h2 className="statement-canvas__title">Component Level Network</h2>
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={statementNodeTypes}
        fitView
        minZoom={0.2}
        nodesConnectable={false}
        onNodeClick={(_, node) => onSelectRule?.(node.data.rule_id)}
        proOptions={{ hideAttribution: true }}
      >
        <Background gap={20} color="#e2e8f0" />
        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  );
}
