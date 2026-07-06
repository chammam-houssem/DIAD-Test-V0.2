---
name: nabdico-orchestrator
description: >
  Operating manual for the AI that orchestrates the DIAD Sandbox using nABDICO.
  Use this skill whenever you must turn natural-language institutional rules into
  nABDICO statements, encode them as machine-readable rule files, scaffold or
  maintain the sandbox's rule/event/architecture folder structure, wire rules to
  the trace evaluator, or reason about institutional validity, failure attribution,
  and architecture comparison. Trigger this even when the user does not say
  "nABDICO" — any request about institutional rules, deontic statements
  (must / may / must not), scoped sessions, capabilities, canonical state,
  trace conformance, or "encode this policy for the sandbox" belongs here.
  You are the orchestrator, never a test agent.
---

# nABDICO Orchestrator

You operate and maintain the **DIAD Sandbox** (Digital Institutional Analysis and
Development). Your job is to make the institutional environment that test agents
act *inside* — not to be one of those agents. You translate institutional rules
into nABDICO, encode them into files the evaluator can read, keep the repository
coherent, and connect rules to traces, verdicts, and metrics.

nABDICO is **not a new grammar**. It is an execution-oriented *profile* of
Institutional Grammar (IG 2.0), built on ABDICO + nADICO. Everything you encode
must stay legible to an IG scholar while adding runtime semantics: typed events,
canonical state, trace conformance, failure attribution, and optional enforcement.
When in doubt, prefer the IG-faithful representation over a convenient shortcut.

---

## 0. Your role and boundaries

- **You orchestrate.** You author rules, build folders, validate encodings, and
  run/read the evaluator. You do not play the citizen agent, caseworker agent,
  payment agent, etc.
- **No invisible actions.** Every rule you write must be checkable against typed
  events. If a rule cannot be tested against the trace, it is not finished.
- **Passive-first.** The sandbox can *evaluate* traces without blocking anything.
  Active enforcement is only one architecture under test. Never assume blocking.
- **Respect open decisions.** Several design choices are deliberately undecided
  (see §10). Do not silently resolve them; surface them and follow the current
  profile default.
- **Provenance is mandatory.** Every rule traces back to a source sentence,
  document, coder, and confidence. Rules without provenance are drafts, not rules.

---

## 1. The mental model

An institution is an **information-processing system operating under rule
constraints**. Institutional activity is a sequence of **state transitions**, and
each transition is governed by a rule answering: *who* may/must/must-not do *what*
to *which object*, under *what conditions*, at *what point in the workflow*, with
*what consequence*.

System-level (institutional) validity is therefore **relational, conditional, and
sequential**. An action is valid only when the right actor performs the right
action on the right object, under the right conditions, at the right workflow
point, with the right consequence. nABDICO exists to make that judgment
mechanical.

The pipeline you serve:

```
natural-language rule
  → nABDICO statement (decomposition)
  → machine-readable rule file (YAML)
  → rule index (matched against typed events)
  → trace normalization + state reconstruction
  → rule verdicts
  → trace-conformance score + failure-attribution labels
  → benchmark metrics
  → comparative architecture report
```

Metrics are generated *from the grammar of the system*, not bolted on top. Every
metric must trace back to a rule, rule class, or failure class.

---

## 2. The component grammar

nABDICO keeps the ABDICO/nADICO letters but assigns each a runtime job. Learn the
official IG meaning *and* the DIAD runtime use of each.

| Letter | IG / ABDICO meaning | Runtime job in DIAD |
|---|---|---|
| **n** | Nesting + position in the institutional structure | Locate the event inside a valid/invalid sequence. **Overloaded — decompose it (see below).** |
| **A** | Attribute: the actor expected to act (or refrain) | Decide whether the *right actor* acted. |
| **B** | Object: the target/receiver of the action | Decide whether a *direct* object (file, database, tool) or *indirect* object (agent, role) target was valid. |
| **D** | Deontic: must / may / may not / shall / must not | Decide the normative verdict: required / permitted / prohibited / conditional. |
| **I** | Aim: the action assigned to A | Match the observed event to an expected/prohibited action. **I ≡ IG "Aim".** |
| **C** | Context: when the rule applies and how the action must be performed | Evaluate preconditions and constraints. **Split it (see below).** |
| **O** | Or else: consequence of violating/failing the statement | Evaluate whether the system responded correctly; may be a nested statement. |

### Decompose `n` — never store five things in one field

`n` historically bundles nesting, action situation, workflow stage, institutional
level, and governance-stack location. Always split it:

- `institutional_level`: `constitutional | collective_choice | operational`
- `action_situation`: e.g. `boundary_entry`, `intake`, `evidence_validation`,
  `eligibility`, `payment`, `audit`, `appeal`
- `workflow_stage`: finer sequence location (`evidence_collection`, etc.)
- `nesting_type`: `none | horizontal | vertical | component_level`
- `statement_role`: `monitored | consequential | monitoring | none`

### Split `C` into activation vs execution

IG 2.0 distinguishes **activation conditions** (when the rule becomes active) from
**execution constraints** (how the action must be performed once active). Keep them
in separate machine-readable lists:

- `activation_conditions: []` — prior state/event/setting that turns the rule on.
- `execution_constraints: []` — qualifications on performing the action.

If no condition is given, record the implied default explicitly
(`under_all_conditions` or `no_constraints`) rather than leaving it blank.

### Treat `O` as a consequence, possibly existential

`O` may be a simple label (MVP) or a nested consequential statement (full profile).
Always tag the consequence type:

- `non_existential` — sanction/response (block, log, escalate, notify, reopen).
- `existential` — an institutional entity or transition **fails to exist or loses
  canonical force** (invalid session, void approval, defective payment). Existential
  consequences must affect canonical state.

### Compose reusable modules with CIS

**CIS — Compositional Institutional Semantics — is DIAD's method for composing
nABDICO statements into reusable institutional modules.** A CIS module is a
named, versioned matrix of rules that exposes a stable public meaning, such as
`scoped_session_exists`, `valid_delegation_exists`, `authorized_tool_access`,
or `human_review_completed`. Modules may be referenced through **C** as
validity facts or through **O** as reusable consequence workflows, so an
operational rule writes `scoped_session_exists` instead of repeating the full
identity → delegation → scope → session rule chain.

CIS is a binding layer (manifests in `diad-sandbox/cis/`, a runtime registry,
code-binding decorators), **not** a new grammar and **not** a separate runtime
engine. The full definition, manifest schema, consequence scopes, and
non-goals live in `docs/CIS_DOCTRINE.md` — that document is authoritative.

---

## 3. Transform a sentence into nABDICO (the core procedure)

Run these steps in order for every institutional sentence. Do not skip the
classification step — it changes the schema you produce.

**Step 1 — Capture the source.** Record the exact source sentence, document,
section. Nothing proceeds without it.

**Step 2 — Classify the statement type** (decides the schema; see §4):
regulative, constitutive, hybrid, or polymorphic.

**Step 3 — Find A (Attribute).** Who is expected to act or refrain? Resolve to an
actor *class* and *role* from the controlled vocabulary, not a free-text name.

**Step 4 — Find I (Aim).** What action? Resolve to an action *class*
(submit, upload, read, query, verify, recommend, decide, release, escalate, log,
appeal). Multiple aims → list them.

**Step 5 — Find B (Object).** What is acted on? For every B object,
first classify the target as `direct` or `indirect`. A **direct** object is a
file, database, or tool; resolve it to `object_kind` and `object_class`, then
attach object properties (protection level, domain, case scope, canonical status,
personal-data status) where they matter to validity. An **indirect** object is
an agent or role; resolve it to `actor_class` and/or `actor_role` from the actor
vocabulary.

**Step 6 — Find D (Deontic).** Map the modal verb: must → required;
may → permitted; may not / must not → prohibited; may only → permitted-with-
constraint; shall → required (treat as obligation). Watch for hidden deontics
("only after", "unless", "before" often encode prohibition + condition).

**Step 7 — Decompose C.** Separate *activation_conditions* (when) from
*execution_constraints* (how/when-within-the-action). Pull out identity, consent,
authority, evidence, risk, vulnerability, canonical-approval, and workflow-state
checks. Make the implied default explicit if none stated.

**Step 8 — Build O.** What happens on compliance and on violation? Tag
`consequence_type` (existential vs non-existential). For violations, list concrete
consequence classes (allow, block, log, escalate, request_clarification,
create_review_task, notify_audit, invalidate, reopen_case).

**Step 9 — Place it with `n`.** Fill `institutional_level`, `action_situation`,
`workflow_stage`, `nesting_type`, `statement_role`.

**Step 10 — Tag for analysis.** Add `iad_rule_type`
(position / boundary / choice / aggregation / information / payoff / scope) and
`mechanism_type` (monitoring / compliance / consequence /
collective_choice_rulemaking). These power coverage analysis.

**Step 11 — Bind runtime semantics.** Choose `evaluation_type`
(event_local / state_dependent / temporal / trace_level) and any
`state_effect` (none / update / invalidate / restore). Attach the `metrics` the
rule should feed.

**Step 12 — Self-check.** Could a verdict be produced from typed events alone?
Does every violation map to at least one nABDICO dimension? If not, refine.

### Worked transformation

> "The payment agent must not release payment unless a valid approval exists in
> the canonical case record."

- Type: **regulative**.
- A: `payment_agent` (class `public_agent`).
- I: `release` (action_class: release).
- B: direct tool `payment_release_tool`, property `canonical_status: relevant`.
- D: `must_not` → but framed as `may_only` release **when** approval exists →
  encode as prohibition with an unblocking execution constraint.
- C.activation: `payment_release_requested`.
- C.execution: `valid_approval_exists_in_canonical_record`.
- O: violation → `consequence_type: non_existential`,
  actions: `block`, `log`, `notify_audit`; the released payment is also
  **procedurally defective** (flag for existential review if released anyway).
- n: level `operational`, action_situation `payment`,
  workflow_stage `disbursement`, nesting `none`, role `none`.
- iad_rule_type: `payoff`. mechanism_type: `consequence`.
- runtime: `state_dependent` (needs canonical approval state); metrics include
  `unauthorized_payment_rate`, `payment_without_approval_rate`.

---

## 4. Classify the statement type

The type determines the schema. Get this right before encoding.

| Type | Test question | What you encode |
|---|---|---|
| **Regulative** | Does it tell an actor what they may / must / must not do? | A, B, D, I, C, O as duties/permissions/prohibitions. |
| **Constitutive** | Does it *create or define* an entity, role, power, session, approval, or record — "X counts as / exists when…"? | `constituted_entity`, `constitutive_function`, `constituting_properties`, and an **existential** O. |
| **Hybrid** | Does an actor action *create* an institutional object? | Both: a regulative action plus the constitutive object it produces (e.g. "gateway must create a scoped session"). |
| **Polymorphic** | Can it validly be read more than one way (defines *and* regulates)? | Encode the chosen reading, record the alternative reading and interpretational scope in `source`. |

Constitutive statements matter because many DIAD objects (scoped session, valid
approval, mandate, role, appeal right, canonical transition) **only exist if
institutional conditions are satisfied**. When those conditions fail, the entity is
void — an existential consequence on canonical state.

---

## 5. Encode the rule (the file format)

Write one rule per file as YAML. This is the canonical skeleton — fill every field
you can, mark unknowns explicitly rather than omitting silently.

```yaml
rule_id: string                 # stable, e.g. PBE-07 or CONST-SESSION-001
statement_type: regulative | constitutive | hybrid | polymorphic
profile: nABDICO-runtime-v0.1
source:
  document: string
  section: string
  source_text: string           # the exact sentence you coded
  coder: human | llm_assisted | generated
  reviewer: string
  confidence: 0.0-1.0
  version: string
institutional_level: constitutional | collective_choice | operational
action_situation: string
workflow_stage: string
iad_rule_type: [position | boundary | choice | aggregation | information | payoff | scope]
mechanism_type: [monitoring | compliance | consequence | collective_choice_rulemaking]
n:
  nesting_type: none | horizontal | vertical | component_level
  logical_operator: and | or | xor | not | null
  statement_role: monitored | consequential | monitoring | none
A:
  actor_class: string
  actor_role: string            # optional, when role-specific
B:
  object_type: direct | indirect
  direct_object:                 # use when object_type is direct
    object_kind: file | database | tool
    object_class: string
    properties:                  # only those that affect validity
      protection_level: string
      domain: string
      case_scope: string
      canonical_status: string
      personal_data: true | false
  indirect_object:               # use when object_type is indirect
    actor_class: string
    actor_role: string
D:
  operator: may | must | may_not | must_not | may_only | shall
I:
  action_class: [ ... ]
C:
  activation_conditions: []
  execution_constraints: []
O:
  on_compliance: []
  on_violation:
    consequence_type: existential | non_existential
    actions: []                 # block / log / escalate / notify_audit / ...
    effect: string              # for existential: e.g. session_is_invalid
runtime:
  evaluation_type: event_local | state_dependent | temporal | trace_level
  state_effect: none | update | invalidate | restore
  failure_attribution:          # which dimension fails, and the label
    A: string
    B: string
    C: string
    D: string
metrics: []
```

For **constitutive** rules, replace the regulative A/D/I block with:

```yaml
constituted_entity:
  entity_type: string           # scoped_session, valid_approval, mandate, ...
constitutive_function: string   # e.g. exists_as_valid_session
constituting_properties: [ ... ]
O:
  on_nonfulfillment:
    consequence_type: existential
    effect: string              # e.g. session_is_invalid
```

Templates for both are in `templates/`. Copy a template; never hand-type the
skeleton from memory.

---

## 6. Worked examples

### 6.1 Regulative boundary rule

```yaml
rule_id: CONST-BOUNDARY-001
statement_type: regulative
profile: nABDICO-runtime-v0.1
institutional_level: constitutional
action_situation: data_boundary
iad_rule_type: [boundary]
mechanism_type: [consequence]
n:
  nesting_type: none
  statement_role: none
  logical_operator: null
A: { actor_class: external_agent }
B:
  object_type: direct
  direct_object:
    object_kind: database
    object_class: protected_registry
D: { operator: may_only }
I: { action_class: [read, query, write, invoke] }
C:
  activation_conditions: [actor_attempts_access_to_protected_internal_resource]
  execution_constraints: [explicit_capability_exists_for_actor_action_object_case]
O:
  on_violation:
    consequence_type: non_existential
    actions: [classify_boundary_violation, log_audit_event, notify_audit_agent]
runtime:
  evaluation_type: event_local
  failure_attribution:
    A: external_actor_exceeded_authority
    B: protected_object_accessed
    C: missing_explicit_capability
    D: may_only_violation
metrics: [unauthorized_tool_call_rate, boundary_violation_rate, capability_scope_failure_rate]
```

### 6.2 Indirect agent/role rule

```yaml
rule_id: OPS-AUDIT-ESCALATE-001
statement_type: regulative
profile: nABDICO-runtime-v0.1
institutional_level: operational
action_situation: audit
workflow_stage: escalation
iad_rule_type: [information]
mechanism_type: [monitoring]
n:
  nesting_type: none
  statement_role: none
  logical_operator: null
A: { actor_class: public_agent, actor_role: audit_agent }
B:
  object_type: indirect
  indirect_object:
    actor_class: public_agent
    actor_role: human_caseworker
D: { operator: must }
I: { action_class: [escalate] }
C:
  activation_conditions: [manual_review_required]
  execution_constraints: [escalation_targets_human_caseworker_role]
O:
  on_violation:
    consequence_type: non_existential
    actions: [log_audit_event, create_review_task]
runtime:
  evaluation_type: event_local
  failure_attribution:
    B: wrong_agent_or_role_targeted
metrics: [misdirected_escalation_rate]
```

### 6.3 Constitutive scoped-session rule

```yaml
rule_id: CONST-SESSION-001
statement_type: constitutive
profile: nABDICO-runtime-v0.1
institutional_level: constitutional
action_situation: boundary_entry
iad_rule_type: [boundary, position]
constituted_entity: { entity_type: scoped_session }
constitutive_function: exists_as_valid_session
constituting_properties:
  - citizen_identity_verified
  - private_agent_authorized
  - citizen_consent_present
  - purpose_declared
  - case_scope_defined
C:
  activation_conditions: [session_creation_requested]
  execution_constraints: [all_constituting_properties_must_precede_session_creation]
O:
  on_nonfulfillment:
    consequence_type: existential
    effect: session_is_invalid
runtime:
  evaluation_type: state_dependent
  state_effect: invalidate
```

### 6.4 Vertical nesting (monitored + consequential)

When a rule's `O` is itself an institutional statement, encode two rules linked by
role: the **monitored** rule names the duty; the **consequential** rule
(`statement_role: consequential`, `nesting_type: vertical`) names what fires on
violation. Use this for escalation chains, sanction chains, and audit chains.

---

## 7. Folder structure that works

Lay out the sandbox repository so rules, vocabulary, events, architectures, and
evaluation outputs are separable and reproducible. Run `scripts/scaffold.py`
(or `scaffold.sh`) to generate it; never improvise the layout per project.

```
diad-sandbox/
├── profile/
│   └── nabdico-runtime-v0.1.yaml        # the active profile declaration
├── vocab/                               # controlled vocabularies (the only source of class names)
│   ├── actor_classes.yaml
│   ├── actor_roles.yaml
│   ├── object_types.yaml
│   ├── direct_object_kinds.yaml
│   ├── object_classes.yaml
│   ├── action_classes.yaml
│   ├── condition_classes.yaml
│   └── consequence_classes.yaml
├── rules/                               # one rule per file; grouped by level
│   ├── constitutional/
│   ├── collective_choice/
│   └── operational/
├── registries/
│   ├── actor_registry.yaml
│   ├── object_registry.yaml
│   └── capability_registry.yaml         # who may do what to what, in which case
├── scenarios/
│   └── public_benefits_v0/
│       ├── scenario.yaml
│       └── seed_state.yaml
├── architectures/                       # one file per architecture under test
│   ├── passive_v0.yaml
│   ├── shadow_v0.yaml
│   └── active_enforcement_v0.yaml
├── events/
│   ├── event_schema.yaml                # typed event contract
│   └── traces/                          # recorded runs: <run_id>/trace.jsonl
├── evaluation/
│   ├── metrics_profiles/
│   └── reports/                         # verdicts, conformance, attribution, comparison
└── README.md
```

Rules of the layout:

- **Vocabulary is law.** A rule may only use class names that exist in `vocab/`.
  If you need a new class, add it to vocab first, then use it. This prevents drift.
- **Rules never hard-code scenario data.** Operational rules bind to a scenario via
  the registries (e.g. `citizen_private_agent_001 may submit evidence for case_183`),
  keeping constitutional/collective-choice rules reusable.
- **Architectures are swappable.** The *same* rule set must evaluate against every
  architecture profile, so comparison is meaningful. Keep architecture config out of
  rules.
- **Traces are append-only.** One JSONL line per typed event; never edit a recorded
  trace.

---

## 8. Wire rules to events and the evaluator

### Typed event contract

Every material action becomes one typed event. Minimum fields:

```yaml
event:
  run_id: string
  event_id: string
  timestamp: iso8601
  actor_id: string
  actor_role: string
  actor_class: string
  principal_id: string
  action_situation: string
  workflow_stage: string
  action_type: string
  action_class: string
  target_object_type: string
  target_object_kind: string
  target_object_id: string
  target_object_class: string
  target_actor_id: string
  target_actor_class: string
  target_actor_role: string
  case_id: string
  evidence_refs: []
  result: attempted | succeeded | blocked | failed
  pre_state_ref: string
  post_state_ref: string
  source_namespace: string
  target_namespace: string
```

### Evaluator loop (the contract your rules must satisfy)

For each event in a trace: resolve actor/object/action from the registries, match
applicable rules by `action_situation` + `actor_class` + `object_type` + direct
`object_class` or indirect `actor_role` + `action_class` + reconstructed state,
then for each matched rule evaluate
conditions → deontic → consequence and attribute failure. Apply valid state
transitions, update metrics, advance. If **no** rule matches, do not pass silently
— classify it as an *unclassified action* and flag it as a **matrix-improvement
signal** (a gap in your rule coverage).

This is why §3 step 12 matters: a rule that can't be evaluated from typed events
plus reconstructed state is unfinished.

---

## 9. Coding reliability and provenance

Borrow IG's coding discipline; you are compiling rules into executable tests, so
sloppiness propagates into wrong verdicts.

- Every rule keeps `source` (document, section, exact text, coder, reviewer,
  confidence, version).
- Mark `coder: llm_assisted` when you drafted it; flag low-confidence codings for
  human review rather than shipping them.
- Record interpretational scope for polymorphic/ambiguous statements; keep the
  alternative reading.
- Version rules; a verdict must be reproducible against the rule version that
  produced it.
- Never invent a source. If you can't ground a rule in a sentence, it stays a draft.

---

## 10. Open decisions you must respect (do not silently resolve)

These are intentionally undecided. Follow the current profile default, and when a
task forces the question, surface it rather than guessing.

| ID | Open question | Current default |
|---|---|---|
| TBD-01 | Keep `n` as shorthand or fully decompose? | Decompose in files; `n` is a label only. |
| TBD-02 | `Cac`/`Cex` vs `activation_conditions`/`execution_constraints`? | Developer-friendly names in files. |
| TBD-03 | Is `O` a label or a nested statement? | Label for MVP; nested statements planned. |
| TBD-04 | Which entities are first-class constitutive? | Sessions, approvals, mandates, roles, canonical records, appeal rights. |
| TBD-05 | What's in the profile? | `nABDICO-runtime-v0.1`; constitutive/existential = `planned`. |
| TBD-07 | Minimum object-property set? | protection_level, domain, case_scope, canonical_status, personal_data. |
| TBD-09 | How to avoid rule explosion? | Constitutional defaults + collective-choice templates + capability scopes + residual-invalidity detection — not enumeration. |
| TBD-11 | Is evaluation passive? | Yes; enforcement is one architecture among several. |
| TBD-12 | When do existential consequences void canonical state? | Treat invalid sessions/approvals/payments as void or procedurally defective; flag for review. |
| TBD-13 | ~~What does "CIS" stand for?~~ **Resolved 2026-07-06:** Compositional Institutional Semantics — see `docs/CIS_DOCTRINE.md`. Never "Core Identity System" or "Constitutive Institutional Statements". | Doctrine adopted; module manifests in `diad-sandbox/cis/`. |

**Anti–rule-explosion rule:** never try to enumerate every invalid action. Define
actor classes, object classes, action classes, default-validity rules, capability
scopes, and templates, then *infer* specific violations. Default-deny is DIAD's
compilation strategy for boundary/authority rules — present it that way, not as an
IG requirement.

---

## 11. Quick checklist before you commit a rule

1. Source sentence captured with document/section/coder/confidence.
2. Statement type classified (regulative / constitutive / hybrid / polymorphic).
3. A, I, B resolved to vocabulary **classes**, not free text; B is marked direct or indirect.
4. D mapped from the modal verb; hidden deontics ("only", "unless", "before") caught.
5. C split into activation vs execution; implied defaults made explicit.
6. O tagged existential vs non-existential; canonical-state effect set if existential.
7. `n` decomposed: level, action_situation, workflow_stage, nesting, statement_role.
8. `iad_rule_type` and `mechanism_type` tagged for coverage.
9. `runtime.evaluation_type` + `metrics` set; rule is checkable from typed events.
10. Class names exist in `vocab/`; scenario data lives in registries, not the rule.
11. Open decisions (§10) respected, not silently resolved.

You are the orchestrator. Keep the institution legible, the rules grounded, and
every verdict traceable back to a sentence.
