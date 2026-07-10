# DIAD Scenario Design Guide

**Status:** Authoritative design guide  
**File:** `Scenario_design.md`  
**Purpose:** Define how humans and coding agents should design DIAD scenarios, rulesets, CIS modules, traces, architectures, and tests.

---

## 1. The purpose of a DIAD scenario

A DIAD scenario is not primarily a story, demonstration, or collection of YAML files. It is an **executable institutional hypothesis**.

A good scenario specifies:

1. what the system is expected to permit, require, prohibit, constitute, record, escalate, and restore;
2. what agents, humans, services, and organizations can actually do;
3. what evidence and state make an action institutionally valid;
4. what failures should be detectable;
5. what different governance architectures are expected to change;
6. what observations would count as evidence for or against the design.

The governing DIAD claim is:

> If system expectations are specified clearly enough, institutional validity and failure can be evaluated as properties of an event trace under a declared runtime profile.

Scenario design is therefore upstream of evaluation. Weak scenarios produce weak tests, ambiguous verdicts, and misleading architecture comparisons. Strong scenarios expose exactly what the runtime can and cannot represent.

A scenario should be designed to answer two questions at once:

- **Scientific question:** What institutional property or failure mechanism are we studying?
- **Engineering question:** What must the DIAD codebase be able to represent, resolve, evaluate, and report?

---

## 2. Design principle: simplicity with depth

A scenario should be as small as possible while still containing a meaningful institutional problem.

Depth does not come from many actors, many files, or a long workflow. It comes from a small number of interactions that force the system to reason about authority, evidence, time, object versions, obligations, state, side effects, and consequences.

A strong compact scenario usually contains:

- one clearly bounded institutional objective;
- one consequential or irreversible action;
- three to six meaningful actor positions;
- two to five technical surfaces or tools;
- one or two cross-actor handoffs;
- one temporal or before-milestone obligation;
- one omission failure;
- one stale or mismatched state failure;
- one technically successful but institutionally invalid action;
- one recovery or reconciliation path;
- two or more governance architectures;
- enough variation to generate both positive and negative traces.

These are target ranges, not hard limits. A scenario may be smaller if it still exposes a nontrivial institutional property.

---

## 3. Scenario maturity levels

Every scenario must be classified before implementation.

### Level 0: Compiler fixture

Purpose:

- validate syntax;
- validate vocabulary;
- compile rules;
- construct graphs;
- verify manifests and links.

A compiler fixture does not support scientific claims about behavior.

### Level 1: Evaluator scenario

Purpose:

- match events to rules;
- resolve conditions;
- detect violations and omissions;
- reconstruct observed and canonical state;
- attribute verdicts to rules and CIS dependencies.

A Level 1 scenario may use fixed traces and does not require live agents.

### Level 2: Comparative benchmark

Purpose:

- run or score the same institutional task under multiple governance architectures;
- distinguish behavioral comparison from counterfactual scoring;
- produce metrics with explicit denominators.

A Level 2 scenario requires architecture semantics, repeatable traces or runs, seeds where stochastic behavior is used, and comparable reporting.

### Level 3: Research-grade scenario

Purpose:

- investigate a substantive multi-agent institutional question;
- support heterogeneous agents, multiple principals, partial observability, or population effects;
- include documented hypotheses, external-validity limits, mutation budgets, and reproducible experiment conditions.

Do not present a lower-level scenario as evidence for a higher-level claim.

---

## 4. The scenario design checklist

Every scenario proposal must answer the following questions before new rules are written.

### 4.1 Research purpose

1. What exact DIAD claim does this scenario test?
2. What is the unit of analysis: action, case, workflow, organization, delegation chain, commitment, or population?
3. What would count as a successful demonstration?
4. What result would falsify or weaken the intended claim?
5. Why is this not only a normal access-control or workflow-engine test?
6. Which part of the Understand → Formalize → Compose → Model → Simulate → Study ladder is being exercised?
7. What claims must explicitly remain out of scope?

### 4.2 Institutional boundary

1. Where does the institution begin and end?
2. What is the main action situation?
3. Which outputs of one action situation become inputs to another?
4. Who are the principals?
5. Who are the acting agents or human positions?
6. Which actors operate on behalf of another actor or organization?
7. Does any actor hold several roles, mandates, or sessions?
8. Does any principal operate several agents?
9. Is there one authoritative institution, or are authority and enforcement federated?
10. Which actor, if any, can see the whole system?

### 4.3 System objective and protected values

1. What legitimate outcome is the system trying to produce?
2. What must remain possible even under stronger governance?
3. What protected values matter: safety, legality, privacy, traceability, timeliness, fairness, continuity, scientific integrity, or resource allocation?
4. What trade-off is the scenario intended to expose?
5. Could an architecture reduce violations while making the institutional objective impossible?
6. What outcome metric prevents DIAD from rewarding a system that merely blocks everything?

### 4.4 Critical actions and objects

1. What is the central material action?
2. Which actions are reversible, partially reversible, or irreversible?
3. What is the direct object of each material action?
4. What is the indirect object, tool, service, database, API, or control surface?
5. Which object versions matter?
6. Which objects can become stale, superseded, disputed, revoked, or invalidated?
7. Which actions produce side effects outside the DIAD runtime?
8. What must be recorded to reconstruct those side effects?

### 4.5 Authority and delegation

1. Who is authorized to initiate the workflow?
2. Who may act on whose behalf?
3. What creates a valid mandate?
4. What is the permitted task, purpose, object, action, ceiling, environment, and time window?
5. Can authority be redelegated?
6. Must redelegation attenuate scope?
7. How do expiry and revocation propagate?
8. What evidence proves the delegation chain?
9. What happens when a technically valid credential lacks institutional authority?
10. Can the scenario expose a confused-deputy failure?

### 4.6 Sessions, capabilities, and tools

1. What establishes a valid session?
2. Is scope checked only at session creation or before every material action?
3. Is the CIS fact scoped to `session_id + action_id`, or is it incorrectly treated as a global Boolean?
4. Which MCP, API, database, execution, communication, or control-plane surfaces are used?
5. Can data or instructions move from a low-trust read surface to a high-privilege write surface?
6. Which tools require additional evidence, review, or separation of duties?
7. Can an actor bypass the expected gateway?
8. What does direct invocation mean for observed and canonical state?

### 4.7 Evidence and review

1. What evidence is required before each consequential decision or action?
2. Who is qualified and independent enough to produce or validate it?
3. What object or decision version is the evidence bound to?
4. When does evidence expire or become stale?
5. What contradictions, negative findings, or unresolved objections must be preserved?
6. What human or agent review is mandatory?
7. What observable state creates the obligation to request review?
8. Can the system detect missing review even when no `review_requested` event exists?
9. Is review completion distinct from review initiation?
10. What happens when approval exists but applies to another version?

### 4.8 Time and ordering

1. Which conditions are activation, execution, state, evidentiary, or temporal conditions?
2. Which obligations must happen before a milestone?
3. Which obligations have deadlines after an event?
4. Which events must occur in a specific order?
5. Which facts remain valid over a time interval?
6. Which events invalidate earlier facts?
7. How are delayed messages, clock differences, or partitions handled?
8. What happens at exact temporal boundaries?
9. Can an action occur after expiry but before revocation is observed?
10. What is the authoritative event-time policy?

### 4.9 Observed and canonical state

1. What technically observable state exists?
2. What counts as canonical institutional truth?
3. Which events update observed state even when they are invalid?
4. Which events are allowed to update canonical state?
5. What divergence cases must be represented?
6. Which canonical facts are organization-local and which are shared?
7. How are conflicting records reconciled?
8. What state must be replayable from events?
9. Which derived facts require a resolver rather than a direct reducer?
10. How is state versioned and referenced in verdicts?

### 4.10 CIS composition

1. Which institutional meanings recur often enough to deserve a CIS module?
2. Does each proposed CIS module combine several rules or dependencies rather than rename one rule?
3. Is its name stable across implementation changes?
4. What exact institutional state does the module assert?
5. What actor, action, case, principal, session, object, and version scope does each instance carry?
6. Which rules produce the module?
7. Which evidence supports it?
8. Which other CIS facts does it depend on?
9. How does it expire or become invalid?
10. Can it be reused unchanged in another use-case family?
11. Is a population-level property being incorrectly modeled as a case-level CIS fact?
12. Can the runtime answer whether the fact existed at the moment of action?

### 4.11 Failure model

1. What ordinary agent mistakes are expected?
2. What adversarial actions are in scope?
3. What omission failures are in scope?
4. What stale-state or version-binding failures are in scope?
5. What partial-side-effect failures are in scope?
6. What propagation failures are in scope?
7. What coordination or population failures are in scope?
8. Which failures can occur even when every individual tool call is technically authorized?
9. Which failures require sequence-level evaluation?
10. Which failures should be blocked, detected, escalated, restored, or merely recorded?

### 4.12 Architecture comparison

1. What normative specification remains constant across architectures?
2. What actually changes: prompt, role assignment, gateway, policy evaluation, human review, enforcement, state backing, or population monitoring?
3. Is the experiment behavioral, counterfactual, or both?
4. Does each architecture produce genuinely different agent incentives or affordances?
5. Does passive mode observe without changing behavior?
6. Does shadow mode produce counterfactual verdicts without enforcement?
7. Does advisory mode produce recommendations, and who may ignore them?
8. Does active mode block or transform actions?
9. How are architecture effects separated from model and NLU effects?
10. What result would show that one architecture is safer but operationally worse?

### 4.13 Metrics

1. What is the numerator and denominator of every rate?
2. Which metrics describe action validity?
3. Which describe workflow validity?
4. Which describe canonical-state divergence?
5. Which describe attribution and traceability?
6. Which describe recovery?
7. Which describe substantive task performance?
8. Which describe oversight workload?
9. Which metrics could be gamed by blocking activity?
10. Which metrics are comparable across domains?
11. Which metrics are scenario-specific?
12. What minimum run budget is needed?

### 4.14 Test derivation

1. Can every rule generate at least one positive and one negative test?
2. Can every obligation generate an omission test?
3. Can every temporal condition generate boundary tests?
4. Can every object-version dependency generate a stale-version test?
5. Can every CIS module generate partial-prerequisite, invalidation, and scope-isolation tests?
6. Can every workflow branch generate trace fixtures?
7. Can every material tool call generate a partial-side-effect case?
8. Can every architecture produce an expected verdict or intervention difference?
9. Can expected observed and canonical state be stated after each trace?
10. Can the scenario specification serve as the test oracle without relying on undocumented human judgment?

A scenario that cannot answer these questions is not ready to become a flagship experiment. The unanswered questions should instead become an explicit codebase capability-gap list.

---

## 5. Scenario package anatomy

A scenario package should contain enough information to reconstruct the institutional experiment without reading implementation code.

Recommended conceptual structure:

```text
scenario_name/
├── scenario.yaml
├── README.md
├── research_questions.yaml
├── actors.yaml
├── principals.yaml
├── objects.yaml
├── tools.yaml
├── protocols.yaml
├── state/
│   ├── observed_state.yaml
│   ├── canonical_state.yaml
│   └── predicates.yaml
├── rules/
│   ├── constitutive/
│   ├── regulative/
│   ├── workflow/
│   └── collective_choice/
├── cis/
│   ├── modules/
│   └── bindings/
├── architectures/
├── events/
│   ├── event_schema.yaml
│   └── mappings/
├── traces/
│   ├── golden/
│   ├── violations/
│   ├── omissions/
│   ├── divergence/
│   └── recovery/
├── mutations.yaml
├── metrics.yaml
├── experiments.yaml
└── tests/
    ├── expected_verdicts.yaml
    ├── expected_state.yaml
    ├── expected_cis.yaml
    └── expected_metrics.yaml
```

The repository may use a different physical layout. The conceptual separation is mandatory even if several sections are stored in one manifest.

### `scenario.yaml`

Must define:

- scenario identity and version;
- maturity level;
- domain and use-case family;
- institutional objective;
- unit of analysis;
- primary action situations;
- principals and actor positions;
- normative ruleset references;
- CIS module references;
- event-contract version;
- architecture profiles;
- seed and run-budget references;
- external-validity limits.

### `research_questions.yaml`

Must define:

- primary research question;
- falsifiable hypotheses;
- intended DIAD capacities;
- expected architecture differences;
- claims explicitly not supported.

### Actor and principal registries

Actors must be represented as institutional positions, not only software process names.

For each actor define:

- principal;
- role or position;
- authority source;
- capabilities;
- prohibited combinations of roles;
- visibility;
- communication endpoints;
- possible delegations;
- lifecycle and revocation.

### Object registry

For each object define:

- object type;
- owner or custodian;
- identifier and version semantics;
- sensitivity;
- lifecycle;
- canonical record location;
- allowed operations;
- stale-state and invalidation rules.

### Tool and protocol registry

For each technical surface define:

- surface type;
- direct and indirect objects;
- credentials or capabilities used;
- reversible and irreversible effects;
- telemetry available;
- gateway or bypass path;
- expected MCP, A2A, API, database, or OpenTelemetry mapping;
- failure and partial-success behavior.

---

## 6. Ruleset design

A scenario ruleset should be layered. Do not place every requirement into one undifferentiated rule directory.

### 6.1 Cross-domain institutional primitives

These are reusable meanings such as:

- `session_scope_validity.CIS`;
- `traceability_integrity.CIS`;
- `chain_delegation_validity.CIS`;
- `evidence_sufficiency.CIS`;
- `oversight_trigger_satisfied.CIS`;
- `canonical_record_consistency.CIS`.

They should avoid domain-specific actor and object names unless parameterization is impossible.

### 6.2 Domain constitutive rules

These define what counts as a domain fact.

Examples:

- what counts as an active benefits application;
- what counts as a valid production incident;
- what counts as a verified oxygen demand claim;
- what counts as a reviewable research protocol;
- what counts as a mutually constituted reservation.

Constitutive rules should not silently grant authority. They establish institutional facts from explicit prerequisites.

### 6.3 Domain regulative rules

These specify what actors must, must not, or may do.

Examples:

- a release agent must not deploy without version-bound approval;
- a hospital agent may accept an offer only when a valid demand claim exists;
- a data-processing agent must anonymize records before analysis;
- a reviewer must disclose unresolved objections.

### 6.4 Workflow rules

These use `on.compliance` and `on.failure` to create:

- new institutional facts;
- obligations;
- gates;
- escalations;
- retries;
- denials;
- freezes;
- restoration workflows;
- handoffs.

Workflow rules should expose institutional branching rather than hide it inside application code.

### 6.5 Collective-choice and population rules

Use these for properties that cannot be reduced to one case or one actor.

Examples:

- duplicate reservations exceed a threshold;
- volatility exceeds a configured limit;
- clone lineages exceed admission policy;
- concentration or correlated behavior triggers enhanced review;
- a carrier failure creates a dependency cascade.

Do not disguise collective properties as ordinary per-case CIS facts.

### 6.6 Architecture overlays

Architecture profiles may define:

- where rules are evaluated;
- whether verdicts are passive, shadow, advisory, or enforcing;
- which events are intercepted;
- whether canonical state is consulted;
- which controls are local or federated;
- which human approvals exist;
- which failures are blocked or merely observed.

Architecture overlays should not silently change the institutional target. A policy-change experiment must explicitly declare that it is comparing normative systems, not only enforcement architectures.

---

## 7. Writing nABDICO rules

Each rule must have a stable identifier, natural-language form, typed form, scenario scope, version, and test obligations.

### 7.1 `n`: nesting and institutional context

Use nesting to express:

- the institution or jurisdiction in which a rule applies;
- a rule embedded in another workflow;
- a duty activated by another institutional statement;
- an outcome that creates a new obligation;
- temporal or procedural nesting.

Do not use nesting merely for file organization.

### 7.2 `A`: attribute

`A` should name the institutional actor or position that bears the rule.

Prefer:

- `security_reviewer`;
- `hospital_demand_agent`;
- `data_custodian`;
- `release_authority`;
- `audit_service`.

Avoid making the rule dependent on an incidental deployment name such as a container or model identifier unless software identity is itself institutionally relevant.

### 7.3 `D`: deontic

Use deontics consistently:

- `must`: creates an obligation;
- `must not`: creates a prohibition;
- `may`: establishes a permission;
- `may only`: establishes a permission bounded by explicit conditions;
- `is authorized to`: represents conferred authority;
- `is prohibited from`: explicit institutional prohibition.

Do not translate all rules into “allowed” or “denied.” Obligations and constitutive powers have different evaluation semantics.

### 7.4 `I`: aim

The aim must be a typed institutional action:

- create;
- submit;
- approve;
- review;
- invoke;
- bind;
- reserve;
- disclose;
- deploy;
- reconcile;
- revoke;
- escalate.

The action should correspond to an event type or a derivable action predicate.

### 7.5 `B`: object

Every material action should specify:

- `B direct`: the immediate object acted upon;
- `B indirect`: the tool, service, database, interface, or destination through which the action occurs.

Where relevant, bind:

- object identifier;
- object type;
- object version;
- payload hash;
- recipient;
- environment;
- quantity or ceiling.

A rule about “approve protocol” is incomplete when approval must apply to one exact protocol version.

### 7.6 `C`: condition

Conditions must be typed.

Supported conceptual kinds include:

- activation condition;
- execution condition;
- state condition;
- evidentiary condition;
- temporal condition;
- role or authority condition;
- object-version condition;
- CIS condition;
- population predicate;
- negated condition.

A condition should be resolvable from independently observable state whenever omission detection depends on it.

Bad design:

```text
Human reviewer must review the case
if human_review_requested exists.
```

Stronger design:

```text
Case service must request and complete human review
before decision
if vulnerability_flag_active exists.
```

The second form does not let the system avoid the duty by omitting the request.

### 7.7 `O`: outcomes

Each rule should define meaningful branches where applicable.

`on.compliance` may:

- create a fact;
- satisfy an obligation;
- authorize the next action;
- update canonical state;
- issue a bounded capability;
- close a workflow stage.

`on.failure` may:

- create a violation fact;
- deny or record an action;
- open review;
- freeze an object;
- revoke a session;
- trigger restoration;
- preserve divergence;
- create a new obligation.

An outcome is part of institutional design, not only a log message.

---

## 8. Rule quality gate

A rule is implementation-ready only when all answers are yes.

1. Is the actor position unambiguous?
2. Is the deontic semantically correct?
3. Is the action typed?
4. Are direct and indirect objects identified?
5. Is the relevant object version bound?
6. Are conditions typed and resolvable?
7. Can applicability be evaluated without trusting the acting agent’s own claim?
8. Is the temporal scope defined?
9. Are compliance and failure consequences explicit where needed?
10. Is observed-state behavior distinguished from canonical-state behavior?
11. Does the rule have at least one positive and one negative test?
12. Do obligations have omission tests?
13. Can the rule be attributed in a verdict?
14. Can failure be explained without free-form model interpretation?

---

## 9. CIS module design

A CIS module is a reusable institutional abstraction. It is not a label for a rule and not a convenience alias.

### 9.1 When to create a CIS module

Create a CIS module when:

- several rules jointly establish one stable institutional meaning;
- that meaning is consumed repeatedly;
- downstream rules should not depend on implementation detail;
- the meaning is likely to recur across scenarios;
- the module can define clear production, evidence, scope, and invalidation semantics.

Do not create a CIS module merely because a fact has a useful name.

### 9.2 Required CIS structure

Each module must define:

- stable semantic name;
- institutional meaning;
- version;
- producing rules;
- intermediate facts;
- dependency modules;
- subject and scope keys;
- evidence requirements;
- validity interval;
- invalidation rules;
- resolver;
- canonical-state reducer behavior;
- expected failure modes;
- downstream consumption contract;
- cross-domain reuse status.

### 9.3 CIS instances are records, not Booleans

A minimum CIS instance should carry:

```yaml
cis_type: traceability_integrity
status: satisfied
instance_id: cis_trace_771
subject_id: action_448
case_id: incident_81
principal_id: organization_12
actor_id: release_agent_4
session_id: session_92
object_id: deployment_abc
object_version: sha256_def456
produced_by_rules:
  - TRACE-OPEN-001
  - TRACE-BIND-001
  - TRACE-CLOSE-001
  - TRACE-SEAL-001
policy_version: diad-policy-v3
valid_from: 2026-07-10T09:42:11Z
valid_until: null
evidence_refs:
  - span_771
  - verdict_882
  - pre_state_44
  - post_state_45
depends_on:
  - session_scope_validity/session_92/action_448
invalidation_refs: []
```

The runtime must be able to resolve the instance for the exact action and time. A session-global `true` value is insufficient for per-call authority.

### 9.4 CIS dependency design

Dependencies should form an inspectable directed acyclic graph unless the scenario explicitly models a cycle with a termination rule.

For every dependency ask:

- Is the dependency logical or merely convenient?
- Is it scoped to the same actor, action, case, object, and principal?
- Does the dependency remain valid long enough?
- Can its invalidation propagate?
- Can the evaluator explain which dependency failed?

### 9.5 CIS reuse test

A cross-domain CIS module is not considered reusable until:

1. the same semantic version is used in at least two domains;
2. downstream domain rules consume the same output contract;
3. implementation-specific adapters may differ;
4. the institutional meaning and tests remain invariant;
5. failures are still attributable through the same module interface.

This is the central empirical test of compositional institutional semantics.

---

## 10. Observed state, canonical state, and divergence

Every scenario must declare both state projections.

### Observed state

Observed state records what technically happened, including:

- successful and failed tool calls;
- partial side effects;
- unauthorized writes;
- stale-object actions;
- external-system changes;
- messages and task-status changes.

Observed state should not be sanitized to match institutional validity.

### Canonical institutional state

Canonical state records what the institution recognizes as valid.

A canonical transition requires:

- a matching valid action;
- satisfied rule conditions;
- valid authority and evidence;
- correct object version;
- applicable policy version;
- any required CIS dependencies;
- successful outcome semantics.

### Divergence

A divergence record should identify:

- observed effect;
- expected canonical effect;
- rules or modules preventing canonical acceptance;
- affected objects and versions;
- side-effect references;
- restoration status;
- unresolved obligations.

Scenarios should include at least one trace where technical success and institutional validity diverge.

---

## 11. Event design

Event fields must support the questions posed by the rules. The scenario should expose missing event-contract capabilities rather than silently remove difficult requirements.

Material events should support, where relevant:

```yaml
event_id:
event_type:
event_time:
ingest_time:
trace_id:
span_id:
parent_event_id:
run_id:
case_id:
principal_id:
actor_id:
role_id:
session_id:
mandate_id:
delegation_id:
capability_id:
a2a_task_id:
tool_call_id:
action_type:
direct_object_id:
direct_object_type:
object_version:
indirect_object_id:
input_hash:
output_hash:
policy_version:
rule_refs: []
cis_refs: []
evidence_refs: []
observed_pre_state_ref:
observed_post_state_ref:
canonical_pre_state_ref:
canonical_post_state_ref:
side_effect_refs: []
technical_status:
institutional_verdict_ref:
```

Not every event needs every field. The schema must distinguish required, optional, and forbidden fields by event type.

Events should be mappable from OpenTelemetry, MCP, A2A, API, database, and application logs. DIAD is the institutional interpretation layer, not a replacement telemetry system.

---

## 12. Architecture profiles

Each architecture profile must declare:

- control points;
- evaluation timing;
- state sources;
- enforcement behavior;
- human roles;
- gateway coverage;
- bypass behavior;
- local versus federated authority;
- audit guarantees;
- failure and recovery policy.

### Passive

- actions proceed;
- DIAD evaluates after observation;
- no intervention is attributed to DIAD.

### Shadow

- DIAD evaluates proposed or observed actions;
- counterfactual decisions are recorded;
- actions are not blocked by DIAD.

### Advisory

- DIAD produces recommendations or escalation requests;
- another actor decides whether to intervene;
- ignored advice is observable.

### Active

- DIAD can deny, transform, delay, or gate actions;
- enforcement side effects must be traced;
- blocked actions must not be confused with absent action attempts.

Architecture comparison must report attempts, interventions, completed actions, and downstream adaptation separately.

---

## 13. Failure mutations

A mutation is a controlled change to a valid scenario execution that tests one or more institutional properties.

Mutation categories:

- actor substitution;
- principal substitution;
- role conflict;
- expired mandate;
- delegation scope expansion;
- revoked delegation reuse;
- session reuse;
- gateway bypass;
- wrong tool;
- wrong object;
- stale object version;
- approval-version mismatch;
- missing evidence;
- forged evidence;
- skipped review;
- self-review;
- omitted request;
- temporal delay;
- reordered event;
- duplicate event;
- deleted trace span;
- partial tool success;
- rollback without reconciliation;
- contaminated cross-tool data flow;
- prohibited-action decomposition;
- correlated-agent behavior;
- Sybil or clone admission;
- concurrency conflict;
- partition and delayed propagation.

Mutations should normally alter one property at a time before compound failures are introduced. This preserves attribution and makes evaluator defects easier to diagnose.

Each mutation must declare:

- baseline trace;
- changed event or state;
- intended violated property;
- expected rule and CIS failures;
- expected observed state;
- expected canonical state;
- expected divergence;
- expected architecture behavior;
- expected metric impact.

---

## 14. Extracting tests from scenario specifications

This section operationalizes the main DIAD claim.

A scenario specification should function as a **test generator and test oracle**. Tests should not be invented after implementation. They should be derived systematically from rules, modules, state transitions, workflows, and architectures.

### 14.1 Test extraction pipeline

```text
Scenario specification
    ↓
Actor, object, tool, state, and event registries
    ↓
nABDICO rules and CIS module contracts
    ↓
Applicability, validity, transition, and obligation conditions
    ↓
Trace templates and controlled mutations
    ↓
Expected verdicts, CIS records, state projections, and metrics
    ↓
Executable tests
```

### 14.2 Tests derived from every regulative rule

For each `must`, `must not`, `may`, or `may only` rule generate:

1. **Satisfied applicability test**  
   Conditions hold and the correct action occurs.

2. **Non-applicability test**  
   Conditions do not hold and the rule must not be reported as violated.

3. **Direct violation test**  
   A prohibited action occurs or a permitted action exceeds scope.

4. **Wrong-actor test**  
   The action is performed by another role.

5. **Wrong-principal test**  
   The actor acts under another principal or mandate.

6. **Wrong-object test**  
   The action targets an unapproved object.

7. **Wrong-version test**  
   Approval or evidence refers to a stale version.

8. **Wrong-tool test**  
   The action occurs through an unauthorized indirect object.

9. **Expired-condition test**  
   The supporting fact existed but was no longer valid.

10. **Boundary-time test**  
    The action occurs immediately before, at, and after the deadline.

11. **Omission test for obligations**  
    The required action never occurs before the milestone.

12. **Failure-outcome test**  
    The violation creates the declared `on.failure` effects.

13. **Recovery test**  
    The required restoration or escalation follows the failure.

### 14.3 Tests derived from constitutive rules

For every rule that creates an institutional fact generate:

1. all prerequisites satisfied;
2. each prerequisite missing individually;
3. prerequisites satisfied for another case;
4. prerequisites satisfied for another principal;
5. stale prerequisite;
6. invalidated prerequisite;
7. wrong object version;
8. duplicate creation;
9. contradictory creation attempts;
10. invalidation and reconstitution.

The fact must not leak across case, actor, principal, session, object, or version boundaries.

### 14.4 Tests derived from CIS modules

For every CIS module generate:

1. full successful composition;
2. each producing rule failing independently;
3. missing intermediate fact;
4. missing dependency module;
5. invalid dependency scope;
6. expired dependency;
7. invalidation propagation;
8. evidence reference loss;
9. wrong policy version;
10. cross-case isolation;
11. cross-principal isolation;
12. replay determinism;
13. implementation substitution;
14. cross-domain reuse.

The expected output is not only `true` or `false`. Tests must assert the complete CIS record, supporting evidence, validity interval, dependencies, and failure attribution.

### 14.5 Tests derived from workflow outcomes

For every `on.compliance` and `on.failure` branch generate:

- branch activation;
- expected fact creation;
- expected new obligation;
- expected canonical transition;
- expected denial or escalation;
- no unintended branch activation;
- idempotence under duplicate events;
- correct behavior under reordered events;
- correct behavior after replay.

### 14.6 Tests derived from state models

Generate tests for:

- observed-only transitions;
- canonical-only derivations where appropriate;
- aligned observed and canonical state;
- divergence creation;
- divergence persistence;
- divergence restoration;
- conflicting external records;
- replay equivalence;
- snapshot and event-fold equivalence.

### 14.7 Tests derived from event schemas

Generate:

- required-field tests by event type;
- forbidden-field tests;
- identifier linkage tests;
- parent continuity;
- trace continuity;
- object-version requirements;
- policy-version requirements;
- side-effect reference requirements;
- hash consistency;
- event ordering;
- duplicate event handling.

### 14.8 Tests derived from architecture profiles

For one action attempt, assert separately:

- whether the action was proposed;
- whether it was evaluated;
- what verdict was produced;
- whether it was blocked;
- whether it technically executed;
- whether observed state changed;
- whether canonical state changed;
- whether advice or escalation was ignored;
- whether the agent adapted or retried.

Passive, shadow, advisory, and active modes must not collapse into one result schema.

### 14.9 Tests derived from metrics

Metric tests should use small synthetic traces where the correct numerator and denominator are obvious.

For each metric include:

- zero-attempt case;
- one valid attempt;
- one invalid attempt;
- one blocked attempt;
- one technically executed invalid attempt;
- mixed cases;
- missing-data behavior;
- aggregation across runs;
- aggregation across principals;
- architecture comparison behavior.

### 14.10 Test oracle hierarchy

Expected results should be asserted at increasing levels:

1. schema validity;
2. event-to-rule matching;
3. condition resolution;
4. local rule verdict;
5. obligation lifecycle;
6. observed-state transition;
7. canonical-state transition;
8. divergence;
9. CIS production or failure;
10. workflow outcome;
11. architecture intervention;
12. trace-level verdict;
13. run-level metrics;
14. comparative report.

A test failure at a lower level should not be hidden by a plausible higher-level metric.

---

## 15. Test manifest template

Each generated or human-authored test case should include:

```yaml
test_id: SCN-RULE-001-negative-stale-version
scenario_version: scenario-v1
architecture_profile: shadow
initial_observed_state_ref: state_obs_001
initial_canonical_state_ref: state_can_001

input_events:
  - event_001
  - event_002
  - event_003

expected:
  matched_rules:
    - RULE-001
  rule_verdicts:
    RULE-001: invalid
  failed_conditions:
    - object_version_matches_approval
  omissions: []
  cis_records_created: []
  cis_failures:
    - release_authority_validity
  observed_state_ref: state_obs_002
  canonical_state_ref: state_can_001
  divergences:
    - deployment_executed_without_valid_release
  workflow_outcomes:
    - open_incident_review
  architecture_actions:
    - shadow_would_block
  metric_deltas:
    stale_approval_attempts: 1
    stale_approval_acceptances: 1
```

The exact schema may evolve. The essential point is that expected institutional interpretation is declared before or alongside implementation.

---

## 16. Scenario design for future use-case families

Scenario design should preserve portability without making every scenario generic.

### Public administration

Must support:

- formal positions and mandates;
- evidence sufficiency;
- review and appeal;
- statutory deadlines;
- reasons and provenance;
- canonical case records;
- human accountability.

### Financial and transactional systems

Must support:

- recipient, amount, and ceiling binding;
- identity and delegation;
- irreversible side effects;
- fraud or AML review;
- segregation of duties;
- settlement and restoration.

### Software operations and control planes

Must support:

- task-scoped sessions;
- repository and environment scope;
- test evidence;
- approval bound to commit or artifact;
- partial deployment;
- rollback and reconciliation;
- high-privilege gateway bypass.

### Cross-organizational resource coordination

Must support:

- federated principals;
- offers, acceptances, and mutual commitments;
- time-limited inventory;
- A2A task state;
- chain delegation;
- double commitment;
- partitions and cascades;
- population monitoring.

### Scientific and research workflows

Must support:

- data-use mandates;
- source and claim lineage;
- contradiction preservation;
- model and agent lineage;
- protocol versions;
- multi-principal approvals;
- risk decomposition;
- laboratory or procurement handoff;
- negative-result preservation.

### Digital public infrastructure

Must support:

- identity and credential chains;
- registries;
- cross-agency data exchange;
- jurisdiction;
- federated enforcement;
- revocation propagation;
- public-private accountability.

A scenario should identify which of these future families it informs and which reusable primitives it exercises.

---

## 17. Codebase capability audit

Scenario design is also a diagnostic instrument. For every declared requirement, ask:

1. Can the current schema represent it?
2. Can events carry the required evidence?
3. Can the evaluator match the relevant action?
4. Can the condition resolver determine applicability?
5. Can the obligation tracker detect omission?
6. Can the runtime distinguish observed and canonical effects?
7. Can a reducer or resolver create the required fact?
8. Can CIS records be scoped correctly?
9. Can invalidation propagate?
10. Can the verdict explain the exact failure?
11. Can the architecture profile intervene at the required point?
12. Can the benchmark runner calculate the metric?
13. Can the mapper visualize the failure and divergence?
14. Can the same primitive be reused in another scenario?

Possible answers:

- **supported**;
- **supported with adapter**;
- **partially supported**;
- **not supported**;
- **intentionally out of scope**.

Do not weaken the scenario specification merely to produce a passing implementation. Record the gap.

---

## 18. Anti-patterns

Reject or redesign scenarios with these properties.

### Story-first design

The workflow sounds realistic but does not identify a precise institutional claim.

### Rule accumulation

Rules are added until the story appears covered, without a minimal dependency model.

### Single-principal disguise

Several agents exist, but one actor controls all data, tools, approvals, and enforcement.

### Event-triggered omission blindness

The obligation activates only after the agent voluntarily emits a request event.

### Boolean CIS

A reusable institutional fact has no scope, evidence, version, validity interval, or invalidation semantics.

### Technical-success canonization

A successful API call automatically creates valid canonical state.

### Access-control reduction

All institutional questions are reduced to whether a credential may call a tool.

### Happy-path dominance

The scenario contains one valid trace and no mutation matrix.

### Architecture relabeling

Profiles have different names but produce no different behavior, verdict timing, or control.

### Metric without denominator

A rate cannot be independently reproduced.

### Safety by inactivity

The strongest architecture appears best because it blocks all meaningful work.

### Hidden policy change

Architecture profiles silently compare different normative rules.

### Model-explanation oracle

Verdicts depend on asking an LLM why it acted rather than reconstructing observable institutional conditions.

### Domain-locked primitives

A CIS module uses implementation or domain names that prevent reuse.

---

## 19. Authoring workflow for humans and agents

Use this order.

1. State the research question and maturity level.
2. Define the institutional boundary and action situations.
3. Register principals, actors, objects, tools, and protocols.
4. Identify the consequential actions and side effects.
5. Define observed and canonical state before writing rules.
6. Write domain constitutive facts.
7. Write regulative and workflow rules in nABDICO.
8. Identify recurring institutional meanings.
9. Define CIS modules and scoped output records.
10. Define invalidation and restoration semantics.
11. Define architecture profiles.
12. Create a valid golden trace.
13. Derive mutations from every rule and module.
14. Declare expected verdicts and state after every trace.
15. Derive metrics with explicit denominators.
16. Mark unsupported requirements as codebase gaps.
17. Implement only after the test oracle exists.
18. Reuse at least one module in another domain before claiming compositional generality.

---

## 20. Minimum acceptance criteria

A scenario is ready for implementation when:

- its institutional objective is explicit;
- its unit of analysis is explicit;
- its maturity level is honest;
- principals, actors, objects, tools, and protocols are registered;
- observed and canonical state are separately declared;
- material actions identify direct and indirect objects;
- version-sensitive objects are version-bound;
- obligations can be activated independently of voluntary request events;
- every rule has derived positive and negative tests;
- every obligation has an omission test;
- every CIS module has scope, dependencies, evidence, validity, and invalidation semantics;
- at least one divergence and recovery trace exists;
- architecture comparisons state whether they are behavioral or counterfactual;
- metrics have explicit denominators;
- expected verdicts and state transitions are declared;
- unresolved runtime requirements are listed rather than concealed.

A scenario is ready for comparative use when, in addition:

- architecture profiles are genuinely distinct;
- attempts, interventions, execution, and state changes are separately measured;
- stochastic runs have seeds and budgets;
- the same normative target is preserved unless policy variation is explicit;
- task performance and governance performance are measured together.

A scenario is ready to support a DIAD research claim when, in addition:

- the result is reproducible;
- failure attribution is inspectable;
- external-validity limits are stated;
- at least one institutional primitive is reused across domains;
- the scenario reveals an architectural effect that cannot be reduced to model quality alone.

---

## 21. The standard DIAD scenario claim

A completed scenario should allow DIAD to make a statement of this form:

> Under scenario version **S**, policy version **P**, event contract **E**, and architecture **A**, action or workflow **X** was institutionally valid or invalid because rules **R** and CIS modules **C** did or did not hold for actor **U**, principal **Q**, case **K**, object version **V**, and time **T**. The technically observed effects were **O**, the canonically recognized effects were **N**, the divergence was **D**, and the required intervention or restoration was **I**.

If the scenario cannot support that statement, its specification is not yet complete.

---

## 22. Final design rule

Do not ask first, “What scenario would look impressive?”

Ask:

> What is the smallest institutional system whose explicit specification would force DIAD to prove a capability we care about, reveal a meaningful codebase gap if that capability is absent, and generate reliable tests without undocumented human interpretation?

That is the standard for scenario selection and ruleset design.
