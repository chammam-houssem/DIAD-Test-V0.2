// nestedNodes.jsx
// Node renderers for the Nested Statement Network: a statement container
// (React Flow parent node) and the addressable component chips nested inside
// it. Every chip is a real node with handles, so cross-rule edges attach to
// compiled component endpoints instead of the statement box.
import { Handle, Position } from "@xyflow/react";

export function StatementContainerNode({ data }) {
  const { rule_id, statement_type, workflow_stage, deontic } = data;
  return (
    <div className={`nested-statement nested-statement--${statement_type}`}>
      <div className="nested-statement__header">
        <span className="statement__id">{rule_id}</span>
        <span className="statement__type">{statement_type}</span>
        {deontic && <span className="ig-deontic">{deontic.replace(/_/g, " ")}</span>}
        {workflow_stage && <span className="statement__stage">{workflow_stage}</span>}
      </div>
    </div>
  );
}

export function ComponentChipNode({ data }) {
  const { label, component, wip } = data;
  const kindClass = `nested-chip--${(component || "").replace(/\./g, "-")}`;
  return (
    <div className={`nested-chip ${kindClass}${wip ? " nested-chip--wip" : ""}`}>
      <Handle type="target" position={Position.Left} className="nested-chip__handle" />
      <span className="nested-chip__kind">{component}</span>
      <span className="nested-chip__label">{label}</span>
      <Handle type="source" position={Position.Right} className="nested-chip__handle" />
    </div>
  );
}

export const nestedNodeTypes = {
  statementContainer: StatementContainerNode,
  componentChip: ComponentChipNode,
};
