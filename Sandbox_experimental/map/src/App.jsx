// App.jsx
// Three viewers over the same compiled data, switchable from the top bar:
//   - System Network: CIS-style roles, objects, and reusable coding modules.
//   - Component Level Network: each rule is one statement box (simpler view).
//   - Nested Statement Network: statement containers with component children.
// The committed data (rules.json/graph.json) is always the full compiled
// library; there is no per-demo regen anymore. A "Test structure" selector in
// the top bar (populated from views.json, an index of diad-sandbox/views/*.yaml
// manifests plus a synthetic "Full Rule Library" entry) filters the full
// library client-side — rules by membership, the component graph via
// filterGraph (a JS port of regen-data.py's old server-side _filter_graph).
import { useMemo, useState } from "react";
import allRules from "./data/rules.json";
import views from "./data/views.json";
import graph from "./data/graph.json";
import { filterGraph } from "./lib/filterGraph.js";
import SystemNetwork from "./components/SystemNetwork.jsx";
import StatementGraph from "./components/StatementGraph.jsx";
import NestedGraph from "./components/NestedGraph.jsx";

const VIEWS = [
  { id: "network", label: "System Network" },
  { id: "component", label: "Component Level Network" },
  { id: "nested", label: "Nested Statement Network" },
];

// <select> values must be strings; the synthetic "Full Rule Library" entry
// carries view_id: null in views.json.
const testStructureKey = (v) => (v.view_id == null ? "__full__" : v.view_id);

export default function App() {
  const [view, setView] = useState("network"); // active viewer tab
  const [structureKey, setStructureKey] = useState(testStructureKey(views[0]));

  const testStructure = useMemo(
    () => views.find((v) => testStructureKey(v) === structureKey) || views[0],
    [structureKey],
  );

  const wantedRuleIds = useMemo(
    () => new Set(testStructure.rule_ids),
    [testStructure],
  );

  const rules = useMemo(
    () => allRules.filter((r) => wantedRuleIds.has(r.rule_id)),
    [wantedRuleIds],
  );

  const filteredGraph = useMemo(
    () => filterGraph(graph, wantedRuleIds),
    [wantedRuleIds],
  );

  return (
    <div className="app">
      <header className="topbar">
        <div className="topbar__title">
          DIAD Rule Map
          {testStructure?.name && (
            <span className="topbar__view"> · {testStructure.name}</span>
          )}
          {testStructure?.description && (
            <span className="topbar__view-desc">{testStructure.description}</span>
          )}
        </div>
        <label className="structure-picker">
          Test structure
          <select
            value={structureKey}
            onChange={(e) => {
              setStructureKey(e.target.value);
            }}
          >
            {views.map((v) => (
              <option key={testStructureKey(v)} value={testStructureKey(v)}>
                {v.name}
              </option>
            ))}
          </select>
        </label>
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
          <SystemNetwork rules={rules} />
        ) : view === "component" ? (
          <StatementGraph rules={rules} />
        ) : (
          <NestedGraph graph={filteredGraph} layoutKey={structureKey} />
        )}
      </div>
    </div>
  );
}
