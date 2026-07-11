// systemNodes.jsx
// Node renderers for the Policy map / system map. Actors are the source of an
// action (left, with a right-hand handle you can drag to author an
// interaction); objects are the target (right, with a left-hand handle).
import { Handle, Position } from "@xyflow/react";

export function ActorNode({ data }) {
  return (
    <div className="sys-node sys-node--actor">
      <span className="sys-node__kind">Actor</span>
      <span className="sys-node__label">{data.label}</span>
      {data.sub && data.sub !== data.label && <span className="sys-node__sub">{data.sub}</span>}
      <Handle type="source" position={Position.Right} className="sys-node__handle" />
    </div>
  );
}

export function ObjectNode({ data }) {
  return (
    <div className="sys-node sys-node--object">
      <Handle type="target" position={Position.Left} className="sys-node__handle" />
      <span className="sys-node__kind">Object</span>
      <span className="sys-node__label">{data.label}</span>
      {data.sub && <span className="sys-node__sub">{data.sub}</span>}
    </div>
  );
}

export const systemNodeTypes = { actorNode: ActorNode, objectNode: ObjectNode };
