// SystemNetwork.jsx
// The Policy map = a system map. It shows the defined actors and the defined
// objects they operate on, with each interaction drawn as an actor -> object
// edge coloured by its action_situation (the IAD "action arena" / workflow).
// The map is also an authoring surface: drag from an actor's right handle to an
// object to record a new interaction inside a named action_situation. Authored
// links are local-only and persisted per scenario.
import { useEffect, useMemo, useState } from "react";
import { ReactFlow, Background, Controls, useEdgesState, useNodesState } from "@xyflow/react";
import { buildSystemMap, pretty } from "../lib/systemNetwork.js";
import { buildSituationColors, buildSystemMapFlow } from "../lib/systemMapLayout.js";
import { systemNodeTypes } from "./systemNodes.jsx";
import { clearOverlay, loadOverlay, saveOverlay } from "../lib/interactionOverlay.js";

export default function SystemNetwork({
  rules = [],
  modules = [],
  scenarioId,
  onSelectRule,
  onSelectActor,
  onSelectObject,
  onSelectModule,
}) {
  const model = useMemo(() => buildSystemMap(rules), [rules]);
  const [overlay, setOverlay] = useState(() => loadOverlay(scenarioId));
  const [activeSituation, setActiveSituation] = useState(null);
  const [lastSituation, setLastSituation] = useState("");
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);

  // Union of derived + authored situations so every workflow gets a colour.
  const situationList = useMemo(() => {
    const ids = model.situations.map((situation) => situation.id);
    for (const item of overlay) if (!ids.includes(item.situation)) ids.push(item.situation);
    return ids.map((id) => ({ id }));
  }, [model.situations, overlay]);
  const colorMap = useMemo(() => buildSituationColors(situationList), [situationList]);

  // Reset the local overlay + filter whenever the scenario changes.
  useEffect(() => {
    setOverlay(loadOverlay(scenarioId));
    setActiveSituation(null);
  }, [scenarioId]);

  // Node positions depend only on the model (not colour/filter), so React Flow
  // keeps their measured dimensions and filtering never reshuffles them.
  useEffect(() => {
    setNodes(buildSystemMapFlow(model, [], new Map(), null).nodes);
  }, [model, setNodes]);

  // Edges track the overlay and the active-situation filter.
  useEffect(() => {
    setEdges(buildSystemMapFlow(model, overlay, colorMap, activeSituation).edges);
  }, [model, overlay, colorMap, activeSituation, setEdges]);

  useEffect(() => {
    saveOverlay(scenarioId, overlay);
  }, [scenarioId, overlay]);

  const situationCounts = useMemo(() => {
    const counts = new Map();
    const bump = (id) => counts.set(id, (counts.get(id) || 0) + 1);
    model.interactions.forEach((item) => bump(item.situation));
    overlay.forEach((item) => bump(item.situation));
    return counts;
  }, [model.interactions, overlay]);

  const onConnect = (params) => {
    if (!params.source?.startsWith("actor::") || !params.target?.startsWith("object::")) return;
    const actorId = params.source.slice("actor::".length);
    const objectId = params.target.slice("object::".length);
    const situationInput = window.prompt(
      "Action situation / workflow name for this interaction:",
      lastSituation,
    );
    if (situationInput === null) return;
    const situation = situationInput.trim() || "unassigned";
    const aimInput = window.prompt("Aim(s) for this interaction (comma separated, optional):", "");
    const aims = (aimInput || "")
      .split(",")
      .map((value) => value.trim())
      .filter(Boolean);
    setOverlay((current) => [
      ...current,
      {
        id: `authored-${Date.now()}`,
        ruleId: null,
        situation,
        actorId,
        objectId,
        aims,
        deontic: null,
        statementType: "authored",
      },
    ]);
    setLastSituation(situation);
    setActiveSituation(null);
  };

  const resetAuthored = () => {
    if (!overlay.length) return;
    if (!window.confirm("Remove all authored interactions for this scenario?")) return;
    clearOverlay(scenarioId);
    setOverlay([]);
  };

  const onNodeClick = (_event, node) => {
    if (node.type === "actorNode") onSelectActor?.(node.data.actor);
    else if (node.type === "objectNode") onSelectObject?.(node.data.object);
  };

  const onEdgeClick = (_event, edge) => {
    if (edge.data?.ruleId) onSelectRule?.(edge.data.ruleId);
  };

  return (
    <main className="system-map" aria-label="Policy map">
      <div className="system-map__side">
        <header className="system-map__intro">
          <h2>Policy map</h2>
          <p>
            Defined actors and the defined objects they operate on. Each edge is one interaction,
            coloured by its action situation. Drag from an actor's right edge onto an object to add
            your own interaction.
          </p>
          <div className="system-map__counts">
            <span>{model.actors.length} actors</span>
            <span>{model.objects.length} objects</span>
            <span>{situationList.length} action situations</span>
          </div>
        </header>

        <section className="system-map__panel">
          <div className="system-map__panel-title">
            <span>Action situations</span>
            {activeSituation && (
              <button type="button" className="linkish" onClick={() => setActiveSituation(null)}>
                Clear filter
              </button>
            )}
          </div>
          <ul className="situation-list">
            {situationList.map((situation) => {
              const active = activeSituation === situation.id;
              return (
                <li key={situation.id}>
                  <button
                    type="button"
                    className={`situation-row${active ? " situation-row--active" : ""}`}
                    onClick={() => setActiveSituation(active ? null : situation.id)}
                  >
                    <span
                      className="situation-row__swatch"
                      style={{ background: colorMap.get(situation.id) }}
                    />
                    <span className="situation-row__name">{pretty(situation.id)}</span>
                    <span className="situation-row__count">{situationCounts.get(situation.id) || 0}</span>
                  </button>
                </li>
              );
            })}
          </ul>
        </section>

        {modules.length > 0 && (
          <section className="system-map__panel">
            <div className="system-map__panel-title">
              <span>CIS modules</span>
              <strong>{modules.length}</strong>
            </div>
            <ul className="module-list">
              {modules.map((module, index) => (
                <li key={module?.module_id || `module-${index}`}>
                  <button type="button" className="module-row" onClick={() => onSelectModule?.(module)}>
                    {pretty(module?.module_id || "module not declared")}
                  </button>
                </li>
              ))}
            </ul>
          </section>
        )}

        {overlay.length > 0 && (
          <section className="system-map__panel">
            <div className="system-map__panel-title">
              <span>Authored interactions</span>
              <button type="button" className="linkish" onClick={resetAuthored}>
                Reset
              </button>
            </div>
            <p className="system-map__note">{overlay.length} local link(s), saved for this scenario.</p>
          </section>
        )}
      </div>

      <div className="system-map__canvas">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          onNodeClick={onNodeClick}
          onEdgeClick={onEdgeClick}
          nodeTypes={systemNodeTypes}
          fitView
          minZoom={0.2}
          nodesConnectable
          proOptions={{ hideAttribution: true }}
        >
          <Background gap={20} color="#e2e8f0" />
          <Controls showInteractive={false} />
        </ReactFlow>
      </div>
    </main>
  );
}
