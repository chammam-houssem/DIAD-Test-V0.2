// nodeTypes.jsx
// One small custom component per node-type prefix. Each renders a distinct
// shape/color (adapted from the INA mapper's "parent box + chip" idea — here
// every endpoint is its own card). Left handle = target, right handle = source,
// which suits the left-to-right layered layout in transform.js.
import { Handle, Position } from "@xyflow/react";

// Distinct accent color per node type.
export const NODE_COLOR = {
  actor_class: "#a855f7", // purple
  object_class: "#3b82f6", // blue
  object_wip: "#ef4444", // red — file currently being worked on
  action_class: "#14b8a6", // teal
  condition: "#f59e0b", // orange
  rule: "#0f172a", // slate (the pivot)
  nesting: "#9ca3af", // grey hub
};

function Ports() {
  return (
    <>
      <Handle type="target" position={Position.Left} />
      <Handle type="source" position={Position.Right} />
    </>
  );
}

function Chip({ data, color, kind, shape, wip }) {
  return (
    <div
      className={`node node--chip node--${shape}${wip ? " node--wip" : ""}`}
      style={{ borderColor: color }}
    >
      <span className="node__kind" style={{ color }}>
        {kind}
      </span>
      <span className="node__label">{data.label}</span>
      <Ports />
    </div>
  );
}

function ActorNode({ data }) {
  return <Chip data={data} color={NODE_COLOR.actor_class} kind="Actor (A)" shape="pill" />;
}
function ObjectNode({ data }) {
  // Files the system is currently working on (compiled B endpoint property
  // canonical_status: in_progress) render red.
  const wip = Boolean(data.wip);
  return (
    <Chip
      data={data}
      color={wip ? NODE_COLOR.object_wip : NODE_COLOR.object_class}
      kind={wip ? "Object (B) · in progress" : "Object (B)"}
      shape="box"
      wip={wip}
    />
  );
}
function ActionNode({ data }) {
  return <Chip data={data} color={NODE_COLOR.action_class} kind="Aim (I)" shape="box" />;
}
function ConditionNode({ data }) {
  return <Chip data={data} color={NODE_COLOR.condition} kind="Condition (C)" shape="hex" />;
}

function NestingNode({ data }) {
  // Generic hub node. The data does not name a partner rule, so render it
  // honestly as a shared nesting hub rather than implying a rule-to-rule link.
  return (
    <div className="node node--nesting">
      <span className="node__kind" style={{ color: NODE_COLOR.nesting }}>
        Nesting hub
      </span>
      <span className="node__label">{data.label}</span>
      <Ports />
    </div>
  );
}

function badgeClass(statementType) {
  return statementType === "constitutive" ? "badge badge--const" : "badge badge--reg";
}

function RuleNode({ data }) {
  return (
    <div className="node node--rule" style={{ borderColor: NODE_COLOR.rule }}>
      <div className="node__rule-head">
        <span className="node__rule-id">{data.rule_id || data.label}</span>
        {data.statement_type && (
          <span className={badgeClass(data.statement_type)}>{data.statement_type}</span>
        )}
      </div>
      <div className="node__rule-meta">
        {data.institutional_level && <span className="tag">{data.institutional_level}</span>}
        {data.workflow_stage && <span className="tag">{data.workflow_stage}</span>}
        {data.nesting && data.nesting !== "none" && (
          <span className="tag tag--nesting">nesting: {data.nesting}</span>
        )}
      </div>
      {Array.isArray(data.iad_rule_type) && data.iad_rule_type.length > 0 && (
        <div className="node__rule-iad">
          {data.iad_rule_type.map((t) => (
            <span key={t} className="tag tag--iad">
              {t}
            </span>
          ))}
        </div>
      )}
      <Ports />
    </div>
  );
}

export const nodeTypes = {
  actor_class: ActorNode,
  object_class: ObjectNode,
  action_class: ActionNode,
  condition: ConditionNode,
  rule: RuleNode,
  nesting: NestingNode,
};
