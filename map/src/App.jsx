import { useMemo, useState } from "react";
import bundle from "./data/mapper-bundle/v0.2/bundle.json";
import { filterGraph } from "./lib/filterGraph.js";
import ScenarioHome from "./components/ScenarioHome.jsx";
import SystemNetwork from "./components/SystemNetwork.jsx";
import StatementGraph from "./components/StatementGraph.jsx";
import NestedGraph from "./components/NestedGraph.jsx";
import RuleDossier from "./components/RuleDossier.jsx";
import ViewErrorBoundary from "./components/ViewErrorBoundary.jsx";

const VIEWS = [
  { id: "home", label: "Research home" },
  { id: "policy", label: "Policy map" },
  { id: "statement", label: "Statement network" },
  { id: "nested", label: "Nested statements" },
];

const EMPTY_SELECTION = { rule: null, actor: null, module: null, object: null };

export default function App() {
  const [view, setView] = useState("home");
  const [scenarioId, setScenarioId] = useState(bundle.scenarios[0]?.scenario_id || "__full__");
  const [selection, setSelection] = useState(EMPTY_SELECTION);
  const [showDossier, setShowDossier] = useState(true);
  const scenario = bundle.scenarios.find((item) => item.scenario_id === scenarioId);
  const ruleIds = useMemo(() => new Set(scenario?.rule_ids || bundle.policy.rules.map((rule) => rule.rule_id)), [scenario]);
  const rules = useMemo(() => bundle.policy.rules.filter((rule) => ruleIds.has(rule.rule_id)), [ruleIds]);
  const graph = useMemo(() => filterGraph(bundle.institutional_graph, ruleIds), [ruleIds]);
  const selectRule = (id) => setSelection({ ...EMPTY_SELECTION, rule: bundle.policy.rules.find((rule) => rule.rule_id === id) || null });
  // From the research home: open the scenario in the Policy map.
  const openScenario = (id) => { setScenarioId(id); setSelection(EMPTY_SELECTION); setView("policy"); };
  // From the top-bar picker: swap scenarios but stay in the current view.
  const changeScenario = (id) => { setScenarioId(id); setSelection(EMPTY_SELECTION); };
  const isMap = view !== "home";
  const dossierVisible = isMap && showDossier;

  return <div className="app">
    <header className="topbar"><div className="topbar__title">DIAD Policy Evidence Studio <span className="topbar__view">· mapper-bundle/v0.2</span></div>
      <nav className="tabs" aria-label="Workspace views">{VIEWS.map((item) => <button key={item.id} className={`tab${view === item.id ? " tab--active" : ""}`} onClick={() => setView(item.id)}>{item.label}</button>)}</nav>
      <label className="structure-picker">Scenario<select value={scenarioId} onChange={(event) => changeScenario(event.target.value)}>{bundle.scenarios.map((item) => <option key={item.scenario_id} value={item.scenario_id}>{item.scenario_id}</option>)}</select></label>
      {isMap && <button type="button" className={`toggle${showDossier ? " toggle--on" : ""}`} aria-pressed={showDossier} onClick={() => setShowDossier((value) => !value)}>{showDossier ? "Hide dossier" : "Show dossier"}</button>}
    </header>
    {view === "home" ? <ScenarioHome scenarios={bundle.scenarios} manifest={bundle.manifest} onOpen={openScenario} /> : <div className="app__body app__body--workspace">
      <section className="workspace-main"><ViewErrorBoundary resetKey={`${view}:${scenarioId}`} onRecover={() => setView("home")}>{view === "policy" ? <SystemNetwork rules={rules} modules={bundle.cis?.modules || []} scenarioId={scenarioId} onSelectRule={selectRule} onSelectActor={(actor) => setSelection({ ...EMPTY_SELECTION, actor })} onSelectObject={(object) => setSelection({ ...EMPTY_SELECTION, object })} onSelectModule={(module) => setSelection({ ...EMPTY_SELECTION, module })} /> : view === "statement" ? <StatementGraph rules={rules} onSelectRule={selectRule} /> : <NestedGraph graph={graph} layoutKey={scenarioId} onSelectRule={selectRule} />}</ViewErrorBoundary></section>
      {dossierVisible && <RuleDossier rule={selection.rule} actor={selection.actor} module={selection.module} object={selection.object} scenarios={bundle.scenarios} onSelectRule={selectRule} />}
    </div>}
  </div>;
}
