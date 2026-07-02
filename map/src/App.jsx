// App.jsx
// Two viewers over the same compiled data, switchable from the top bar:
//   - Component Network: every component is a node (full relation graph).
//   - Component Level Network: each rule is one statement box (simpler view).
// Static data loaded once from the compiler's JSON; state is the active view and
// (for the network view) the selected rule (useState — no state library).
import { useMemo, useState } from "react";
import rules from "./data/rules.json";
import viewMeta from "./data/view.json";
import graph from "./data/graph.json";
import { transform } from "./lib/transform.js";
import RuleList from "./components/RuleList.jsx";
import RuleGraph from "./components/RuleGraph.jsx";
import StatementGraph from "./components/StatementGraph.jsx";
import NestedGraph from "./components/NestedGraph.jsx";
import EdgeLegend from "./components/EdgeLegend.jsx";

const VIEWS = [
  { id: "network", label: "Component Network" },
  { id: "component", label: "Component Level Network" },
  { id: "nested", label: "Nested Statement Network" },
];

export default function App() {
  const [view, setView] = useState("network"); // active viewer tab
  const [selectedRuleId, setSelectedRuleId] = useState(null);
  const { nodes, edges } = useMemo(() => transform(rules), []);

  return (
    <div className="app">
      <header className="topbar">
        <div className="topbar__title">
          DIAD Rule Map
          {viewMeta?.name && (
            <span className="topbar__view"> · {viewMeta.name}</span>
          )}
          {viewMeta?.description && (
            <span className="topbar__view-desc">{viewMeta.description}</span>
          )}
        </div>
        <nav className="tabs">
          {VIEWS.map((v) => (
            <button
              key={v.id}
              className={`tab${view === v.id ? " tab--active" : ""}`}
              onClick={() => setView(v.id)}
            >
              {v.label}
            </button>
          ))}
        </nav>
      </header>

      <div className="app__body">
        {view === "network" ? (
          <>
            <RuleList
              rules={rules}
              selectedRuleId={selectedRuleId}
              onSelect={setSelectedRuleId}
            />
            <main className="canvas">
              <RuleGraph
                rules={rules}
                nodes={nodes}
                edges={edges}
                selectedRuleId={selectedRuleId}
              />
              <EdgeLegend />
            </main>
          </>
        ) : view === "component" ? (
          <StatementGraph rules={rules} />
        ) : (
          <NestedGraph graph={graph} />
        )}
      </div>
    </div>
  );
}
