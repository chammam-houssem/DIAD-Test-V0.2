export function pretty(value) {
  return String(value || "").replace(/_/g, " ").replace(/\b\w/g, (char) => char.toUpperCase());
}

function unique(values) {
  return [...new Set(values.filter(Boolean))];
}

export function buildSystemNetwork(rules = [], modules = [], scenarioId) {
  const roles = new Map();
  const objects = new Map();
  for (const rule of rules) {
    const guard = rule.guard || {};
    const roleId = `${guard.actor_class || "unassigned"}:${guard.actor_role || "unassigned"}`;
    if (guard.actor_class || guard.actor_role) {
      const entry = roles.get(roleId) || {
        id: roleId, actorClass: guard.actor_class, actorRole: guard.actor_role,
        rules: [], aims: [], objects: [], stages: [], scenarios: [],
      };
      entry.rules.push(rule.rule_id);
      entry.aims.push(...(guard.action_classes || []));
      entry.objects.push(guard.object_class);
      entry.stages.push(rule.workflow_stage);
      entry.scenarios.push(scenarioId);
      roles.set(roleId, entry);
    }
    if (guard.object_class) {
      const entry = objects.get(guard.object_class) || {
        id: guard.object_class, rules: [], stages: [], directObjectKinds: [],
      };
      entry.rules.push(rule.rule_id);
      entry.stages.push(rule.workflow_stage);
      entry.directObjectKinds.push(guard.direct_object_kind);
      objects.set(guard.object_class, entry);
    }
  }
  const normalize = (entry) => ({
    ...entry,
    rules: unique(entry.rules).sort(),
    aims: unique(entry.aims).sort(),
    objects: unique(entry.objects).sort(),
    stages: unique(entry.stages).sort(),
    scenarios: unique(entry.scenarios).sort(),
    directObjectKinds: unique(entry.directObjectKinds).sort(),
  });
  const visibleModules = modules.filter((module) => {
    if (!module) return false;
    const usedBy = module.used_by || {};
    const scenarioMatch = !scenarioId || (usedBy.scenarios || []).includes(scenarioId);
    const consumerMatch = (usedBy.rules || []).some((id) =>
      rules.some((rule) => rule.rule_id === id),
    );
    const definitionMatch = (module.internal_rules || []).some((id) =>
      rules.some((rule) => rule.rule_id === id),
    );
    return scenarioMatch || consumerMatch || definitionMatch;
  });
  return {
    roles: [...roles.values()].map(normalize).sort((a, b) => pretty(a.actorRole || a.actorClass).localeCompare(pretty(b.actorRole || b.actorClass))),
    objects: [...objects.values()].map(normalize).sort((a, b) => pretty(a.id).localeCompare(pretty(b.id))),
    modules: visibleModules,
  };
}
