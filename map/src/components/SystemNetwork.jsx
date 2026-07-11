import { useMemo } from "react";
import { buildSystemNetwork, pretty } from "../lib/systemNetwork.js";

function RuleButton({ id, onSelect }) {
  return <button type="button" className="system-rule-pill" onClick={() => onSelect(id)}>{id}</button>;
}

function ModuleCard({ module, onSelect }) {
  const facts = module?.public_interface?.facts || [];
  const resolverDeclared = Boolean(module?.binding_evidence?.fact_resolver_declared);
  return <button type="button" className="system-module responsibility-card" onClick={() => onSelect(module)}>
    <div className="system-module__header"><div><span className="system-module__type">{module?.status || "status not declared"} · {module?.module_type || "type not declared"}</span><h3>{pretty(module?.module_id || "module not declared")}</h3></div></div>
    <p className="system-module__description">{module?.description || "Description not declared."}</p>
    <div className="system-module__footer"><span className="system-chip">{resolverDeclared ? "Resolver declared" : "Resolver not declared"}</span>{facts.map((fact) => <span key={fact} className="system-chip system-chip--governance">{pretty(fact)}</span>)}</div>
  </button>;
}

export default function SystemNetwork({ rules = [], modules = [], scenarioId, onSelectRule, onSelectActor, onSelectModule }) {
  const network = useMemo(() => buildSystemNetwork(rules, modules, scenarioId), [rules, modules, scenarioId]);
  return <main className="system-network" aria-label="Policy map">
    <header className="system-network__header"><div><h2>Policy map</h2><p>Follow institutional stages, actors, public facts, and compiler-derived dependencies. Select a card for its evidence dossier.</p></div><div className="system-network__summary"><span className="system-chip system-chip--summary">{rules.length} rules</span><span className="system-chip system-chip--summary">{network.modules.length} CIS modules</span></div></header>
    <div className="system-network__grid">
      <section className="system-column system-column--roles"><div className="system-column__title"><span>Actor responsibilities</span><strong>{network.roles.length}</strong></div><div className="system-column__cards">{network.roles.map((role) => <button type="button" className="system-card system-card--role responsibility-card" key={role.id} onClick={() => onSelectActor(role)}><div className="system-card__head"><h3>{pretty(role.actorRole || role.actorClass)}</h3><span>{role.rules.length} rules</span></div><div className="system-card__body"><span className="system-chip system-chip--role">{pretty(role.actorClass)}</span>{role.aims.slice(0, 3).map((aim) => <span className="system-chip" key={aim}>{pretty(aim)}</span>)}</div></button>)}</div></section>
      <section className="system-column system-column--objects"><div className="system-column__title"><span>Institutional objects</span><strong>{network.objects.length}</strong></div><div className="system-column__cards">{network.objects.map((object) => <article className="system-card system-card--object" key={object.id}><div className="system-card__head"><h3>{pretty(object.id)}</h3><span>{object.rules.length} rules</span></div><div className="system-card__body"><span className="system-chip system-chip--object">{object.directObjectKinds.length ? pretty(object.directObjectKinds.join(", ")) : "Type not declared"}</span></div><div className="system-card__rules">{object.rules.map((id) => <RuleButton key={id} id={id} onSelect={onSelectRule} />)}</div></article>)}</div></section>
      <section className="system-column system-column--modules"><div className="system-column__title"><span>CIS module lifecycle</span><strong>{network.modules.length}</strong></div><div className="system-column__cards">{network.modules.map((module, index) => <ModuleCard key={module?.module_id || `unknown-module-${index}`} module={module} onSelect={onSelectModule} />)}</div></section>
    </div>
  </main>;
}
