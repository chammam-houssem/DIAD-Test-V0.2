// NestedGraph.jsx
// The "Nested Statement Network" canvas: statement containers with draggable
// component child nodes (React Flow subflow), cross-rule edges attached to
// compiled component endpoints. Visual layout is local-only; rules stay read-only.
import { useEffect, useMemo, useState } from "react";
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useEdgesState,
  useNodesState,
} from "@xyflow/react";
import { nestedNodeTypes } from "./nestedNodes.jsx";
import { nestedTransform } from "../lib/nestedTransform.js";
import {
  clearLayout,
  loadLayout,
  mergeLayout,
  saveLayout,
} from "../lib/layoutPersistence.js";

const EDGE_FILTERS = [
  ["component_condition", "Dependencies"],
  ["event_activation", "Event chains"],
  ["internal", "Internal links"],
];

function nodeText(node) {
  const data = node.data || {};
  return [
    node.id,
    data.rule_id,
    data.label,
    data.component,
    data.ref,
    data.statement_type,
    data.institutional_level,
    data.workflow_stage,
  ]
    .filter(Boolean)
    .join(" ")
    .toLowerCase();
}

function ruleNodeId(node) {
  if (!node) return null;
  if (node.type === "statementContainer") return node.id;
  return node.parentId || null;
}

function Inspector({ node, onClose }) {
  if (!node) {
    return (
      <aside className="nested-inspector">
        <div className="nested-inspector__head">
          <div className="nested-inspector__eyebrow">Inspector</div>
          {onClose && <button type="button" className="linkish" onClick={onClose}>Close</button>}
        </div>
        <h3>Select a statement or component</h3>
        <p>Click a rectangle or chip to see its compiled metadata and linked rules.</p>
      </aside>
    );
  }

  const data = node.data || {};
  const links = data.links || [];
  return (
    <aside className="nested-inspector">
      <div className="nested-inspector__head">
        <div className="nested-inspector__eyebrow">
          {node.type === "statementContainer" ? "Statement" : "Component"}
        </div>
        {onClose && <button type="button" className="linkish" onClick={onClose}>Close</button>}
      </div>
      <h3>{data.rule_id || data.label || node.id}</h3>
      <dl>
        {data.label && (
          <>
            <dt>Label</dt>
            <dd>{data.label}</dd>
          </>
        )}
        {data.component && (
          <>
            <dt>Kind</dt>
            <dd>{data.displayKind || data.component}</dd>
          </>
        )}
        {data.ref && (
          <>
            <dt>Reference</dt>
            <dd>{data.ref}</dd>
          </>
        )}
        {data.statement_type && (
          <>
            <dt>Type</dt>
            <dd>{data.statement_type}</dd>
          </>
        )}
        {data.institutional_level && (
          <>
            <dt>Level</dt>
            <dd>{data.institutional_level}</dd>
          </>
        )}
        {data.workflow_stage && (
          <>
            <dt>Workflow</dt>
            <dd>{data.workflow_stage}</dd>
          </>
        )}
        {data.deontic && (
          <>
            <dt>Deontic</dt>
            <dd>{String(data.deontic).replace(/_/g, " ")}</dd>
          </>
        )}
        {data.derivation?.mode && (
          <>
            <dt>Derivation</dt>
            <dd>{data.derivation.mode}</dd>
          </>
        )}
      </dl>
      {links.length > 0 && (
        <div className="nested-inspector__links">
          <h4>Linked rules</h4>
          {links.map((link) => (
            <span key={`${link.type}-${link.node_id}-${link.side}`} className="nested-link-pill">
              {link.side === "source" ? "to" : "from"} {link.rule_id || link.node_id}
            </span>
          ))}
        </div>
      )}
    </aside>
  );
}

export default function NestedGraph({ graph, layoutKey = "__full__", onSelectRule }) {
  const transformed = useMemo(() => nestedTransform(graph), [graph]);
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges] = useEdgesState(transformed.edges);
  const [flow, setFlow] = useState(null);
  const [selectedNode, setSelectedNode] = useState(null);
  const [showInspector, setShowInspector] = useState(false);
  const [query, setQuery] = useState("");
  const [edgeFilters, setEdgeFilters] = useState({
    component_condition: true,
    event_activation: true,
    internal: true,
  });

  useEffect(() => {
    setNodes(mergeLayout(transformed.nodes, loadLayout(layoutKey)));
    setEdges(transformed.edges);
    setSelectedNode(null);
  }, [layoutKey, setEdges, setNodes, transformed.edges, transformed.nodes]);

  useEffect(() => {
    if (!nodes.length) return;
    const id = window.setTimeout(() => saveLayout(layoutKey, nodes), 250);
    return () => window.clearTimeout(id);
  }, [layoutKey, nodes]);

  const selectedRule = ruleNodeId(selectedNode);
  const matchingIds = useMemo(() => {
    const text = query.trim().toLowerCase();
    if (!text) return null;
    return new Set(nodes.filter((node) => nodeText(node).includes(text)).map((node) => node.id));
  }, [nodes, query]);

  const displayNodes = useMemo(
    () =>
      nodes.map((node) => {
        const matches = !matchingIds || matchingIds.has(node.id);
        const selected = selectedNode?.id === node.id;
        const sameRule = selectedRule && ruleNodeId(node) === selectedRule;
        const dimmed = (matchingIds && !matches) || (selectedRule && !sameRule);
        return {
          ...node,
          className: [
            node.className,
            selected ? "nested-node--selected" : "",
            matches && matchingIds ? "nested-node--match" : "",
          ]
            .filter(Boolean)
            .join(" "),
          style: {
            ...node.style,
            opacity: dimmed ? 0.22 : 1,
          },
        };
      }),
    [matchingIds, nodes, selectedNode, selectedRule],
  );

  const displayEdges = useMemo(
    () =>
      edges
        .filter((edge) => edgeFilters[edge.data?.kind || "internal"] !== false)
        .map((edge) => {
          const inSelectedRule =
            !selectedRule ||
            edge.data?.sourceRule === selectedNode?.data?.rule_id ||
            edge.data?.targetRule === selectedNode?.data?.rule_id ||
            edge.source === selectedNode?.id ||
            edge.target === selectedNode?.id;
          return {
            ...edge,
            animated: selectedNode && (edge.source === selectedNode.id || edge.target === selectedNode.id),
            style: {
              ...edge.style,
              opacity: inSelectedRule ? 1 : 0.12,
            },
          };
        }),
    [edgeFilters, edges, selectedNode, selectedRule],
  );

  const resetLayout = () => {
    clearLayout(layoutKey);
    setNodes(transformed.nodes);
    setSelectedNode(null);
    window.setTimeout(() => flow?.fitView({ padding: 0.18, duration: 250 }), 0);
  };

  const clearSaved = () => {
    clearLayout(layoutKey);
  };

  const fitView = () => flow?.fitView({ padding: 0.16, duration: 250 });

  const selectNode = (node) => {
    setSelectedNode(node);
    if (node) setShowInspector(true);
    onSelectRule?.(node?.data?.rule_id);
  };

  return (
    <div className={`nested-workspace${showInspector ? "" : " nested-workspace--solo"}`}>
      <section className="statement-canvas statement-canvas--nested">
        <div className="nested-toolbar">
          <div className="nested-toolbar__title">
            <h2>Nested Statement Network</h2>
            <span>{nodes.filter((node) => node.type === "statementContainer").length} statements</span>
          </div>
          <input
            className="nested-search"
            type="search"
            placeholder="Search rule, component, object..."
            value={query}
            onChange={(event) => setQuery(event.target.value)}
          />
          <div className="nested-filters">
            {EDGE_FILTERS.map(([key, label]) => (
              <label key={key} className="nested-toggle">
                <input
                  type="checkbox"
                  checked={edgeFilters[key]}
                  onChange={(event) =>
                    setEdgeFilters((current) => ({ ...current, [key]: event.target.checked }))
                  }
                />
                {label}
              </label>
            ))}
          </div>
          <div className="nested-actions">
            <button type="button" onClick={resetLayout}>Reset layout</button>
            <button type="button" onClick={fitView}>Fit view</button>
            <button type="button" onClick={clearSaved}>Clear saved positions</button>
            <button
              type="button"
              className={showInspector ? "is-on" : ""}
              aria-pressed={showInspector}
              onClick={() => setShowInspector((value) => !value)}
            >
              {showInspector ? "Hide inspector" : "Show inspector"}
            </button>
          </div>
        </div>
        <div className="nested-flow">
        <ReactFlow
          nodes={displayNodes}
          edges={displayEdges}
          onNodesChange={onNodesChange}
          onNodeClick={(_, node) => selectNode(node)}
          onPaneClick={() => setSelectedNode(null)}
          onSelectionChange={({ nodes: selected }) => setSelectedNode(selected[0] || null)}
          onInit={setFlow}
          nodeTypes={nestedNodeTypes}
          fitView
          minZoom={0.1}
          nodesConnectable={false}
          nodesDraggable
          elementsSelectable
          proOptions={{ hideAttribution: true }}
        >
          <Background gap={20} color="#e2e8f0" />
          <Controls showInteractive={false} />
          <MiniMap pannable zoomable nodeColor={(node) => (node.type === "statementContainer" ? "#dbeafe" : "#ffffff")} />
        </ReactFlow>
        </div>
      </section>
      {showInspector && <Inspector node={selectedNode} onClose={() => setShowInspector(false)} />}
    </div>
  );
}
