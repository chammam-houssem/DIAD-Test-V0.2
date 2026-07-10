// statementNode.jsx
// A single rule rendered as one "statement box" with its grammar components laid
// out inside in institutional order (adapted from the INA mapper's StatementNode
// + inner chips). Activation/execution conditions are hexagon-style chips, the
// actor is a pill, aims and objects are boxes, and the deontic sits between
// actor and aim. Cross-rule links attach to per-execution-condition handles.
import { Handle, Position } from "@xyflow/react";

function Hex({ label }) {
  return <span className="ig-chip ig-chip--cond">{label}</span>;
}

export default function StatementNode({ data }) {
  const {
    rule_id,
    statement_type,
    workflow_stage,
    deontic,
    activation = [],
    actor,
    aims = [],
    objects = [],
    execution = [],
  } = data;

  return (
    <div className={`statement statement--${statement_type}`}>
      {/* incoming cross-rule link target (single unnamed handle) */}
      <Handle type="target" position={Position.Right} />

      <div className="statement__legend">
        <span className="statement__id">{rule_id}</span>
        <span className="statement__type">{statement_type}</span>
        {workflow_stage && <span className="statement__stage">{workflow_stage}</span>}
      </div>

      <div className="statement__body">
        {activation.length > 0 && (
          <div className="ig-group">
            {activation.map((c) => (
              <Hex key={c.id} label={c.label} />
            ))}
          </div>
        )}

        {actor && <span className="ig-chip ig-chip--actor">{actor.label}</span>}

        {deontic && <span className="ig-deontic">{deontic.replace(/_/g, " ")}</span>}

        {aims.length > 0 && (
          <div className="ig-group">
            {aims.map((a) => (
              <span key={a.id} className="ig-chip ig-chip--aim">
                {a.label}
              </span>
            ))}
          </div>
        )}

        {objects.length > 0 && (
          <div className="ig-group ig-group--objects">
            {objects.map((o) => (
              <span
                key={o.id}
                className={`ig-chip ig-chip--object${o.wip ? " ig-chip--wip" : ""}`}
              >
                {o.label}
              </span>
            ))}
          </div>
        )}
      </div>

      {execution.length > 0 && (
        <div className="statement__exec">
          <span className="statement__exec-label">if</span>
          {execution.map((c) => (
            <span key={c.id} className="ig-chip ig-chip--cond ig-chip--exec">
              {c.label}
            </span>
          ))}
        </div>
      )}

      {/* outgoing constitutive link leaves from the left edge toward the
          constitutional institution it depends on (single unnamed handle) */}
      <Handle type="source" position={Position.Left} className="ig-out-handle" />
    </div>
  );
}

export const statementNodeTypes = { statement: StatementNode };
