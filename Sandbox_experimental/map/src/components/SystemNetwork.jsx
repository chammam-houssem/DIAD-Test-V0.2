import { useMemo, useState } from "react";
import { buildSystemNetwork, pretty } from "../lib/systemNetwork.js";

function Chip({ children, tone = "neutral" }) {
  return <span className={`system-chip system-chip--${tone}`}>{children}</span>;
}

function RulePill({ ruleId, active, onClick }) {
  return (
    <button
      type="button"
      className={`system-rule-pill${active ? " system-rule-pill--active" : ""}`}
      onClick={() => onClick(ruleId)}
    >
      {ruleId}
    </button>
  );
}

function EmptyState({ label }) {
  return <div className="system-empty">{label}</div>;
}

function RoleCard({ role, selectedRuleId, onSelectRule }) {
  return (
    <article className="system-card system-card--role">
      <div className="system-card__head">
        <h3>{role.label}</h3>
        <span>{role.ruleIds.length}</span>
      </div>
      <div className="system-card__body">
        {role.roleLabels.map((label) => (
          <Chip key={label} tone="role">
            {label}
          </Chip>
        ))}
      </div>
      <div className="system-card__rules">
        {role.ruleIds.map((ruleId) => (
          <RulePill
            key={ruleId}
            ruleId={ruleId}
            active={selectedRuleId === ruleId}
            onClick={onSelectRule}
          />
        ))}
      </div>
    </article>
  );
}

function ObjectCard({ object, selectedRuleId, onSelectRule }) {
  return (
    <article className={`system-card system-card--object${object.wip ? " system-card--wip" : ""}`}>
      <div className="system-card__head">
        <h3>{object.label}</h3>
        <span>{object.ruleIds.length}</span>
      </div>
      <div className="system-card__body">
        {object.stages.slice(0, 4).map((stage) => (
          <Chip key={stage} tone="object">
            {stage}
          </Chip>
        ))}
        {object.wip && <Chip tone="object-strong">In progress</Chip>}
      </div>
      <div className="system-card__rules">
        {object.ruleIds.map((ruleId) => (
          <RulePill
            key={ruleId}
            ruleId={ruleId}
            active={selectedRuleId === ruleId}
            onClick={onSelectRule}
          />
        ))}
      </div>
    </article>
  );
}

function ModuleCard({ module, selectedRuleId, onSelectRule }) {
  const active =
    module.ruleIds.includes(selectedRuleId) ||
    module.usedBy.some((link) => link.ruleId === selectedRuleId);

  return (
    <article className={`system-module${active ? " system-module--active" : ""}`}>
      <div className="system-module__header">
        <div>
          <span className="system-module__type">{module.type}</span>
          <h3>{module.label}</h3>
        </div>
        <div className="system-module__meta">
          {module.level && <Chip>{module.level}</Chip>}
          {module.stage && <Chip>{module.stage}</Chip>}
        </div>
      </div>

      <div className="system-module__composition">
        <section>
          <h4>Definition</h4>
          <div className="system-rule-row">
            {module.ruleIds.map((ruleId) => (
              <RulePill
                key={ruleId}
                ruleId={ruleId}
                active={selectedRuleId === ruleId}
                onClick={onSelectRule}
              />
            ))}
          </div>
        </section>

        <section>
          <h4>Validity Work</h4>
          <div className="system-property-list">
            {(module.properties.length ? module.properties : module.validWhen).slice(0, 6).map((property) => (
              <span key={property}>{pretty(property)}</span>
            ))}
            {!module.properties.length && !module.validWhen.length && (
              <span>No explicit validity properties</span>
            )}
          </div>
        </section>

        <section>
          <h4>Used By</h4>
          {module.usedBy.length ? (
            <div className="system-rule-row">
              {module.usedBy.map((link) => (
                <RulePill
                  key={`${module.id}-${link.ruleId}-${link.label}`}
                  ruleId={link.ruleId}
                  active={selectedRuleId === link.ruleId}
                  onClick={onSelectRule}
                />
              ))}
            </div>
          ) : (
            <EmptyState label="Referenced directly by its definition rule" />
          )}
        </section>
      </div>

      <div className="system-module__footer">
        {module.governanceTags.map((tag) => (
          <Chip key={tag} tone="governance">
            {pretty(tag)}
          </Chip>
        ))}
        {module.consequence && (
          <Chip tone="consequence">
            {pretty(module.consequence)}
          </Chip>
        )}
      </div>
    </article>
  );
}

export default function SystemNetwork({ rules }) {
  const [selectedRuleId, setSelectedRuleId] = useState(null);
  const network = useMemo(() => buildSystemNetwork(rules), [rules]);
  const onSelectRule = (ruleId) =>
    setSelectedRuleId((current) => (current === ruleId ? null : ruleId));

  return (
    <main className="system-network">
      <header className="system-network__header">
        <div>
          <h2>System Network</h2>
          <p>Roles, institutional objects, and reusable CIS modules in one system-level view.</p>
        </div>
        <div className="system-network__summary">
          <Chip tone="summary">{network.governance.ruleCount} rules</Chip>
          <Chip tone="summary">{network.governance.constitutiveCount} facts</Chip>
          <Chip tone="summary">{network.governance.moduleCount} modules</Chip>
          {network.governance.tags.map((tag) => (
            <Chip key={tag.label} tone="governance">
              {tag.label}: {tag.count}
            </Chip>
          ))}
        </div>
      </header>

      <div className="system-network__grid">
        <section className="system-column system-column--roles">
          <div className="system-column__title">
            <span>Defined Roles</span>
            <strong>{network.roles.length}</strong>
          </div>
          <div className="system-column__cards">
            {network.roles.map((role) => (
              <RoleCard
                key={role.id}
                role={role}
                selectedRuleId={selectedRuleId}
                onSelectRule={onSelectRule}
              />
            ))}
          </div>
        </section>

        <section className="system-column system-column--objects">
          <div className="system-column__title">
            <span>Defined Objects</span>
            <strong>{network.objects.length}</strong>
          </div>
          <div className="system-column__cards">
            {network.objects.map((object) => (
              <ObjectCard
                key={object.id}
                object={object}
                selectedRuleId={selectedRuleId}
                onSelectRule={onSelectRule}
              />
            ))}
          </div>
        </section>

        <section className="system-column system-column--modules">
          <div className="system-column__title">
            <span>Coding Modules</span>
            <strong>{network.modules.length}</strong>
          </div>
          <div className="system-column__cards">
            {network.modules.map((module) => (
              <ModuleCard
                key={module.id}
                module={module}
                selectedRuleId={selectedRuleId}
                onSelectRule={onSelectRule}
              />
            ))}
          </div>
        </section>
      </div>
    </main>
  );
}
