// EdgeLegend.jsx
// Small floating key explaining the edge color vocabulary, so the graph is
// readable without prior knowledge of the relation types.
import { EDGE_STYLE } from "./edgeTypes.jsx";

const ITEMS = [
  ["A", "Actor → rule"],
  ["B", "rule → Object"],
  ["I", "rule → Aim/action"],
  ["C.activation", "Condition → rule (activation)"],
  ["C.execution", "rule → Condition (execution)"],
  ["component_condition", "rule → rule (constitutive)"],
  ["event_activation", "rule → rule (emit → activation)"],
  ["n", "rule → nesting hub"],
];

export default function EdgeLegend() {
  return (
    <div className="legend">
      <div className="legend__title">Edges</div>
      {ITEMS.map(([kind, desc]) => {
        const s = EDGE_STYLE[kind];
        return (
          <div className="legend__row" key={kind}>
            <svg width="34" height="10" aria-hidden>
              <line
                x1="1"
                y1="5"
                x2="33"
                y2="5"
                stroke={s.stroke}
                strokeWidth={s.strokeWidth}
                strokeDasharray={s.strokeDasharray}
              />
            </svg>
            <span className="legend__kind">{kind}</span>
            <span className="legend__desc">{desc}</span>
          </div>
        );
      })}
    </div>
  );
}
