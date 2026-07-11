// systemNetwork.js
// Builds the "system map" model for the Policy map view: the defined actors,
// the defined objects they operate on, and the named action_situations that
// group their interactions. Everything is derived from compiled rule guards —
// nothing here is guessed. This is a plain data model; React Flow layout lives
// in systemMapLayout.js.

export function pretty(value) {
  return String(value || "").replace(/_/g, " ").replace(/\b\w/g, (char) => char.toUpperCase());
}

function pushUnique(set, value) {
  if (value) set.add(value);
}

/**
 * @param {Array} rules compiled rules for the active scenario
 * @returns {{
 *   actors: Array, objects: Array, situations: Array, interactions: Array
 * }}
 */
export function buildSystemMap(rules = []) {
  const actors = new Map();
  const objects = new Map();
  const situations = new Map();
  const interactions = [];

  const situationEntry = (id) => {
    const key = id || "unassigned";
    const entry = situations.get(key) || {
      id: key,
      actorIds: new Set(),
      objectIds: new Set(),
      ruleIds: new Set(),
    };
    situations.set(key, entry);
    return entry;
  };

  for (const rule of rules) {
    const guard = rule.guard || {};
    const situationId = rule.action_situation || "unassigned";
    const situation = situationEntry(situationId);
    situation.ruleIds.add(rule.rule_id);

    let actorId = null;
    if (guard.actor_class || guard.actor_role) {
      actorId = `${guard.actor_class || "unassigned"}:${guard.actor_role || "unassigned"}`;
      const actor = actors.get(actorId) || {
        id: actorId,
        actorClass: guard.actor_class || null,
        actorRole: guard.actor_role || null,
        ruleIds: new Set(),
        aimSet: new Set(),
        objectSet: new Set(),
        stageSet: new Set(),
        situationSet: new Set(),
      };
      actor.ruleIds.add(rule.rule_id);
      (guard.action_classes || []).forEach((aim) => pushUnique(actor.aimSet, aim));
      pushUnique(actor.objectSet, guard.object_class);
      pushUnique(actor.stageSet, rule.workflow_stage);
      actor.situationSet.add(situationId);
      actors.set(actorId, actor);
      situation.actorIds.add(actorId);
    }

    let objectId = null;
    if (guard.object_class) {
      objectId = guard.object_class;
      const object = objects.get(objectId) || {
        id: objectId,
        kindSet: new Set(),
        ruleIds: new Set(),
        situationSet: new Set(),
      };
      pushUnique(object.kindSet, guard.direct_object_kind);
      object.ruleIds.add(rule.rule_id);
      object.situationSet.add(situationId);
      objects.set(objectId, object);
      situation.objectIds.add(objectId);
    }

    if (actorId && objectId) {
      interactions.push({
        id: rule.rule_id,
        ruleId: rule.rule_id,
        situation: situationId,
        actorId,
        objectId,
        aims: [...new Set(guard.action_classes || [])],
        deontic: rule.norm?.deontic_operator || null,
        statementType: rule.statement_type || null,
      });
    }
  }

  const actorList = [...actors.values()]
    .map((actor) => ({
      id: actor.id,
      actorClass: actor.actorClass,
      actorRole: actor.actorRole,
      rules: [...actor.ruleIds].sort(),
      aims: [...actor.aimSet].sort(),
      objects: [...actor.objectSet].sort(),
      stages: [...actor.stageSet].sort(),
      situations: [...actor.situationSet].sort(),
    }))
    .sort((a, b) => pretty(a.actorRole || a.actorClass).localeCompare(pretty(b.actorRole || b.actorClass)));

  const objectList = [...objects.values()]
    .map((object) => ({
      id: object.id,
      directObjectKinds: [...object.kindSet].sort(),
      rules: [...object.ruleIds].sort(),
      situations: [...object.situationSet].sort(),
    }))
    .sort((a, b) => pretty(a.id).localeCompare(pretty(b.id)));

  const situationList = [...situations.values()]
    .map((situation) => ({
      id: situation.id,
      actorIds: [...situation.actorIds],
      objectIds: [...situation.objectIds],
      rules: [...situation.ruleIds].sort(),
    }))
    .sort((a, b) => pretty(a.id).localeCompare(pretty(b.id)));

  return { actors: actorList, objects: objectList, situations: situationList, interactions };
}
