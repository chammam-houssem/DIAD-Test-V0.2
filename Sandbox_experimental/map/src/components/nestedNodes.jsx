// nestedNodes.jsx
// Node renderers for the Nested Statement Network: a statement container
// (React Flow parent node) and the addressable component chips nested inside
// it. Every chip is a real node with handles, so cross-rule edges attach to
// compiled component endpoints instead of the statement box.
import { Handle, NodeResizeControl, Position } from "@xyflow/react";

export function StatementContainerNode({ data }) {
  const { rule_id, statement_type, workflow_stage, deontic, institutional_level, component_count } = data;
  return (
    <div className={`nested-statement nested-statement--${statement_type}`}>
      <NodeResizeControl minWidth={720} minHeight={180} className="nested-resize" />
      <div className="nested-statement__header">
        <span className="statement__id">{rule_id}</span>
        <span className="statement__type">{statement_type}</span>
        {institutional_level && <span className="statement__stage">{institutional_level}</span>}
        {deontic && <span className="ig-deontic">{deontic.replace(/_/g, " ")}</span>}
        {workflow_stage && <span className="statement__stage">{workflow_stage}</span>}
        {component_count != null && <span className="statement__stage">{component_count} parts</span>}
      </div>
    </div>
  );
}

export function ComponentChipNode({ data }) {
  const { label, component, displayKind, icon, ref, wip } = data;
  const kindClass = `nested-chip--${(component || "").replace(/\./g, "-")}`;
  return (
    <div
      className={`nested-chip ${kindClass}${wip ? " nested-chip--wip" : ""}`}
      title={[component, ref, label].filter(Boolean).join(" | ")}
    >
      <Handle type="target" position={Position.Top} className="nested-chip__handle" />
      <span className="nested-chip__kind">{displayKind || component}</span>
      {icon && <span className="nested-chip__icon">{icon}</span>}
      <span className="nested-chip__label">{label}</span>
      <Handle type="source" position={Position.Bottom} className="nested-chip__handle" />
    </div>
  );
}

export const nestedNodeTypes = {
  statementContainer: StatementContainerNode,
  componentChip: ComponentChipNode,
};
