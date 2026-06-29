// edgeTypes.jsx
// A single custom edge styled by relation kind (data.kind). Centralizes the
// edge color vocabulary required by the spec. Adapted from the INA mapper's
// BaseEdge + EdgeLabelRenderer pattern; component_condition edges render their
// `label` (the cross-rule constitutive condition name).
import {
  BaseEdge,
  EdgeLabelRenderer,
  getBezierPath,
} from "@xyflow/react";

// Authoritative edge color table for this app.
export const EDGE_STYLE = {
  A: { stroke: "#a855f7", strokeWidth: 2 }, // purple
  B: { stroke: "#3b82f6", strokeWidth: 2 }, // blue
  I: { stroke: "#14b8a6", strokeWidth: 2 }, // teal
  "C.activation": { stroke: "#f59e0b", strokeWidth: 2, strokeDasharray: "6 4" }, // orange dashed
  "C.execution": { stroke: "#f59e0b", strokeWidth: 2 }, // orange solid
  component_condition: { stroke: "#ef4444", strokeWidth: 2 }, // red (labelled)
  event_activation: { stroke: "#0ea5e9", strokeWidth: 2, strokeDasharray: "4 3" }, // sky dashed (labelled)
  n: { stroke: "#9ca3af", strokeWidth: 1 }, // grey thin
};

function RelEdge({
  id,
  sourceX,
  sourceY,
  targetX,
  targetY,
  sourcePosition,
  targetPosition,
  data,
  markerEnd,
}) {
  const [edgePath, labelX, labelY] = getBezierPath({
    sourceX,
    sourceY,
    sourcePosition,
    targetX,
    targetY,
    targetPosition,
  });

  const kind = (data && data.kind) || "n";
  const style = EDGE_STYLE[kind] || EDGE_STYLE.n;
  const label = data && data.label;

  return (
    <>
      <BaseEdge id={id} path={edgePath} markerEnd={markerEnd} style={style} />
      {label && (
        <EdgeLabelRenderer>
          <div
            className="edge-label"
            style={{
              transform: `translate(-50%, -50%) translate(${labelX}px, ${labelY}px)`,
              color: style.stroke,
              borderColor: style.stroke,
            }}
          >
            {label}
          </div>
        </EdgeLabelRenderer>
      )}
    </>
  );
}

export const edgeTypes = {
  rel: RelEdge,
};
