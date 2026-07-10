function pretty(value) {
  return String(value || "")
    .replace(/_/g, " ")
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

function unique(values) {
  return [...new Set(values.filter(Boolean))];
}

function ruleSort(a, b) {
  return a.localeCompare(b, undefined, { numeric: true });
}

function roleLabel(actorClass, actorRole) {
  if (!actorRole) return pretty(actorClass);
  return `${pretty(actorRole)} (${pretty(actorClass)})`;
}

function hasCapabilityConstraint(rule) {
  const text = [
    rule.action_situation,
    ...(rule.guard?.execution_constraints || []),
    ...(rule.metrics || []),
  ]
    .join(" ")
    .toLowerCase();
  return text.includes("capability") || text.includes("permission");
}

function buildRoles(rules) {
  const roles = new Map();
  for (const rule of rules) {
    const actorClass = rule.guard?.actor_class;
    if (!actorClass) continue;
    const id = actorClass;
    if (!roles.has(id)) {
      roles.set(id, {
        id,
        label: pretty(actorClass),
        roleLabels: new Set(),
        ruleIds: new Set(),
        actions: new Set(),
      });
    }
    const role = roles.get(id);
    role.roleLabels.add(roleLabel(actorClass, rule.guard?.actor_role));
    role.ruleIds.add(rule.rule_id);
    for (const action of rule.guard?.action_classes || []) {
      role.actions.add(pretty(action));
    }
  }

  return [...roles.values()]
    .map((role) => ({
      ...role,
      roleLabels: [...role.roleLabels].sort(),
      ruleIds: [...role.ruleIds].sort(ruleSort),
      actions: [...role.actions].sort(),
    }))
    .sort((a, b) => a.label.localeCompare(b.label));
}

function buildObjects(rules) {
  const objects = new Map();
  for (const rule of rules) {
    const objectClass = rule.guard?.object_class;
    if (!objectClass) continue;
    const id = objectClass;
    if (!objects.has(id)) {
      objects.set(id, {
        id,
        label: pretty(objectClass),
        ruleIds: new Set(),
        stages: new Set(),
        situations: new Set(),
        wip: false,
      });
    }
    const object = objects.get(id);
    object.ruleIds.add(rule.rule_id);
    object.stages.add(rule.workflow_stage);
    object.situations.add(rule.action_situation);
    object.wip =
      object.wip ||
      (rule.expanded_edges || []).some(
        (edge) =>
          edge.type === "B" &&
          edge.source?.label === objectClass &&
          edge.source?.properties?.canonical_status === "in_progress",
      );
  }

  return [...objects.values()]
    .map((object) => ({
      ...object,
      ruleIds: [...object.ruleIds].sort(ruleSort),
      stages: unique([...object.stages]).map(pretty).sort(),
      situations: unique([...object.situations]).map(pretty).sort(),
    }))
    .sort((a, b) => a.label.localeCompare(b.label));
}

function buildDependencyIndex(rules) {
  const byTargetRule = new Map();
  for (const rule of rules) {
    for (const edge of rule.map_edges || []) {
      if (edge.type !== "component_condition") continue;
      const targetRuleId = String(edge.to || "").replace(/^rule:/, "");
      if (!byTargetRule.has(targetRuleId)) byTargetRule.set(targetRuleId, []);
      byTargetRule.get(targetRuleId).push({
        ruleId: rule.rule_id,
        label: pretty(edge.label),
      });
    }
  }
  return byTargetRule;
}

function moduleFromConstitutiveRule(rule, dependencyIndex) {
  const entity = rule.norm?.constituted_entity?.entity_type;
  const fallback = rule.norm?.constituted_conditions?.[0] || rule.workflow_stage || rule.rule_id;
  const usedBy = dependencyIndex.get(rule.rule_id) || [];
  return {
    id: `module:${rule.rule_id}`,
    label: pretty(entity || fallback),
    type: "Constitutive fact",
    ruleIds: [rule.rule_id],
    usedBy,
    level: pretty(rule.institutional_level),
    stage: pretty(rule.workflow_stage || rule.action_situation),
    governanceTags: rule.iad_rule_type || [],
    properties: rule.norm?.constituting_properties || [],
    appliesWhen: rule.guard?.activation_conditions || [],
    validWhen: rule.guard?.execution_constraints || [],
    consequence:
      rule.consequence?.on_nonfulfillment?.effect ||
      rule.consequence?.on_violation?.effect ||
      null,
  };
}

function permissionModule(rules) {
  const permissionRules = rules.filter(
    (rule) =>
      rule.statement_type !== "constitutive" &&
      (rule.action_situation === "data_boundary" || hasCapabilityConstraint(rule)),
  );
  if (!permissionRules.length) return null;

  return {
    id: "module:permission-verified",
    label: "Permission Verified",
    type: "Boundary module",
    ruleIds: permissionRules.map((rule) => rule.rule_id).sort(ruleSort),
    usedBy: [],
    level: "Constitutional",
    stage: "Data Boundary",
    governanceTags: unique(permissionRules.flatMap((rule) => rule.iad_rule_type || [])),
    properties: unique(permissionRules.flatMap((rule) => rule.guard?.execution_constraints || [])),
    appliesWhen: unique(permissionRules.flatMap((rule) => rule.guard?.activation_conditions || [])),
    validWhen: unique(permissionRules.flatMap((rule) => rule.guard?.execution_constraints || [])),
    consequence: unique(
      permissionRules.flatMap((rule) => rule.consequence?.on_violation?.actions || []),
    ).join(", "),
  };
}

function buildModules(rules) {
  const dependencyIndex = buildDependencyIndex(rules);
  const modules = rules
    .filter((rule) => rule.statement_type === "constitutive")
    .map((rule) => moduleFromConstitutiveRule(rule, dependencyIndex));

  const permission = permissionModule(rules);
  if (permission) modules.splice(Math.min(1, modules.length), 0, permission);

  return modules.sort((a, b) => {
    const order = ["Scoped Session", "Permission Verified", "Valid Approval"];
    const ai = order.indexOf(a.label);
    const bi = order.indexOf(b.label);
    if (ai !== -1 || bi !== -1) return (ai === -1 ? 99 : ai) - (bi === -1 ? 99 : bi);
    return a.label.localeCompare(b.label);
  });
}

function buildGovernanceSummary(rules, modules) {
  const tags = new Map();
  for (const rule of rules) {
    for (const tag of rule.iad_rule_type || []) {
      tags.set(tag, (tags.get(tag) || 0) + 1);
    }
  }
  return {
    ruleCount: rules.length,
    moduleCount: modules.length,
    constitutiveCount: rules.filter((rule) => rule.statement_type === "constitutive").length,
    tags: [...tags.entries()]
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
      .slice(0, 6)
      .map(([label, count]) => ({ label: pretty(label), count })),
  };
}

export function buildSystemNetwork(rules) {
  const modules = buildModules(rules);
  return {
    roles: buildRoles(rules),
    objects: buildObjects(rules),
    modules,
    governance: buildGovernanceSummary(rules, modules),
  };
}

export { pretty };
