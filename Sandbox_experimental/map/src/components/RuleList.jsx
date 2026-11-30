// RuleList.jsx
// Left panel: every compiled rule with its statement_type badge, institutional
// level, workflow stage, iad_rule_type tags, and nesting metadata. Clicking a
// rule selects it (toggle), which focuses its subgraph in the canvas.

function nestingOf(rule) {
  const nEdge = (rule.map_edges || []).find((e) => e.type === "n");
  if (!nEdge) return null;
  const name = nEdge.to.split(":")[1];
  return name === "none" ? null : name;
}

export default function RuleList({ rules, selectedRuleId, onSelect }) {
  return (
    <aside className="rule-list">
      <div className="rule-list__header">
        <h1>DIAD Rules</h1>
        <span className="rule-list__count">{rules.length} compiled</span>
      </div>
      <ul>
        {rules.map((r) => {
          const selected = r.rule_id === selectedRuleId;
          const nesting = nestingOf(r);
          return (
            <li key={r.rule_id}>
              <button
                className={`rule-card${selected ? " rule-card--selected" : ""}`}
                onClick={() => onSelect(selected ? null : r.rule_id)}
              >
                <div className="rule-card__head">
                  <span className="rule-card__id">{r.rule_id}</span>
                  <span
                    className={
                      r.statement_type === "constitutive"
                        ? "badge badge--const"
                        : "badge badge--reg"
                    }
                  >
                    {r.statement_type}
                  </span>
                </div>
                <div className="rule-card__meta">
                  {r.institutional_level && (
                    <span className="tag">{r.institutional_level}</span>
                  )}
                  {r.workflow_stage && <span className="tag">{r.workflow_stage}</span>}
                  {nesting && (
                    <span className="tag tag--nesting">nesting: {nesting}</span>
                  )}
                </div>
                {Array.isArray(r.iad_rule_type) && r.iad_rule_type.length > 0 && (
                  <div className="rule-card__iad">
                    {r.iad_rule_type.map((t) => (
                      <span key={t} className="tag tag--iad">
                        {t}
                      </span>
                    ))}
                  </div>
                )}
              </button>
            </li>
          );
        })}
      </ul>
    </aside>
  );
}
