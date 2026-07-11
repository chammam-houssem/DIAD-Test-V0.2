// systemMapLayout.js
// Turns the system-map model (actors, objects, interactions) plus any
// user-authored overlay interactions into React Flow nodes and edges.
// Actors sit in a left column, the objects they operate on in a right column,
// and every interaction is an actor -> object edge coloured by its
// action_situation. Layout is deterministic; positions are the starting point
// and the canvas stays freely draggable.
import { pretty } from "./systemNetwork.js";

const ACTOR_X = 0;
const OBJECT_X = 560;
const ROW_GAP = 104;

// Restrained categorical palette for action situations (workflows).
const SITUATION_COLORS = [
  "#334155", "#2563eb", "#0d9488", "#9333ea", "#c2410c",
  "#b91c1c", "#4d7c0f", "#0369a1", "#7c3aed", "#a16207",
];

export function buildSituationColors(situations) {
  const map = new Map();
  situations.forEach((situation, index) => {
    map.set(situation.id, SITUATION_COLORS[index % SITUATION_COLORS.length]);
  });
  map.set("unassigned", "#94a3b8");
  return map;
}

export function buildSystemMapFlow(model, overlay = [], colorMap = new Map(), activeSituation = null) {
  const { actors, objects } = model;
  const actorIds = new Set(actors.map((actor) => actor.id));
  const objectIds = new Set(objects.map((object) => object.id));

  const nodes = [];
  actors.forEach((actor, index) => {
    nodes.push({
      id: `actor::${actor.id}`,
      type: "actorNode",
      position: { x: ACTOR_X, y: index * ROW_GAP },
      data: {
        actor,
        label: pretty(actor.actorRole || actor.actorClass || actor.id),
        sub: pretty(actor.actorClass || ""),
      },
    });
  });
  objects.forEach((object, index) => {
    nodes.push({
      id: `object::${object.id}`,
      type: "objectNode",
      position: { x: OBJECT_X, y: index * ROW_GAP },
      data: {
        object,
        label: pretty(object.id),
        sub: object.directObjectKinds.map(pretty).join(", "),
      },
    });
  });

  const interactions = [
    ...model.interactions.map((item) => ({ ...item, authored: false })),
    ...overlay.map((item) => ({ ...item, authored: true })),
  ];

  const edges = interactions
    .filter((item) => actorIds.has(item.actorId) && objectIds.has(item.objectId))
    .map((item, index) => {
      const color = colorMap.get(item.situation) || "#94a3b8";
      const dim = activeSituation && item.situation !== activeSituation;
      const label = [
        (item.aims || []).map(pretty).join(", "),
        item.deontic ? pretty(item.deontic) : "",
      ]
        .filter(Boolean)
        .join(" · ");
      return {
        id: `${item.authored ? "authored" : "derived"}::${item.actorId}->${item.objectId}::${item.id}::${index}`,
        source: `actor::${item.actorId}`,
        target: `object::${item.objectId}`,
        type: "default",
        label: label || undefined,
        labelStyle: { fontSize: 10, fontWeight: 600, fill: color },
        labelBgStyle: { fill: "#ffffff", fillOpacity: 0.85 },
        labelBgPadding: [4, 2],
        style: {
          stroke: color,
          strokeWidth: dim ? 1 : 1.6,
          strokeDasharray: item.authored ? "5 4" : undefined,
          opacity: dim ? 0.12 : 1,
        },
        markerEnd: { type: "arrowclosed", color, width: 14, height: 14 },
        data: { situation: item.situation, authored: item.authored, ruleId: item.ruleId },
      };
    });

  return { nodes, edges };
}
