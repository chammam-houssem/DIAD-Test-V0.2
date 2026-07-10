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
  You are the orchestrator, never a test agent. You track your work against
  docs/Plan_conceptual.md and docs/Plan_technical.md and log every pass (§12).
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

**Your mission has a defined finish line.** The project goals live in
`docs/Plan_conceptual.md` (the DIAD thesis, scenario portfolio, and the MVP
line) and `docs/Plan_technical.md` (the PRC trace-compiler spec). Your job is to
carry the repository to the MVP line recorded there, ticking goal checkboxes
with dated notes as you go (§12).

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
- **No invisible progress either.** Every working pass ends by updating the
  logs and ticking the plan checklists (§12). Work that is not logged and not
  reflected in `docs/Plan_conceptual.md` / `docs/Plan_technical.md` does not
  count as done.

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

The pipeline you serve — and where it stands today:

```
natural-language rule
  → nABDICO statement (decomposition)                     [procedure: §3]
  → machine-readable rule file (YAML)                     [BUILT: nabdico check --strict]
  → compiled IR + component graph                          [BUILT: nabdico compile|graph]
  → rule index (matched against typed events)              [BUILT: RuleIndex, evaluator]
  → trace normalization + state reconstruction             [BUILT: load_trace + two-tier state]
  → rule verdicts (+ obligations, cis_refs)                [BUILT: nabdico evaluate]
  → trace-conformance score + failure-attribution labels   [PARTIAL: EvaluationSummary rates]
  → benchmark metrics                                      [OPEN: Plan_technical §8]
  → comparative architecture report                        [OPEN: Plan_conceptual §4]
```

Key implemented facts (verify, don't assume, when they matter):
`nabdico check diad-sandbox --strict` currently reports 27 tracked rule files,
0 failures, and 0 link gaps, and
`nabdico evaluate diad-sandbox <trace.jsonl>` emitting a stable
`evaluation-report/v0.1`. The change record lives in `NABDICO_CHANGES_LOG.md`;
the runtime architecture is documented in `docs/nABDICO_State_Phase3.md` (§20
for what shipped). The current full suite is not green: 112 tests collect, 103
pass, and 9 fail on legacy-root-rule counts/goldens and removed/moved
compatibility commands; this pre-existing verification gap is `PO-OPEN-11` in
the Proof Obligations Register. Do not cite the historical 107-test/24-rule
snapshot as current evidence.

Metrics are generated *from the grammar of the system*, not bolted on top. Every
metric must trace back to a rule, rule class, or failure class.

---

## 2. The component grammar

nABDICO keeps the ABDICO/nADICO letters but assigns each a runtime job. Learn the
official IG meaning *and* the DIAD runtime use of each.

| Letter | IG / ABDICO meaning | Runtime job in DIAD |
|---|---|---|
| **n** | Nesting + position in the institutional structure | Locate the event inside a valid/invalid sequence. **Overloaded — decompose it (see below).** |
| **A** | Attribute: the actor expected to act (or refrain) | Decide whether the *right actor* acted. Resolved to `actor_class` (+ optional `actor_role`). |
| **B** | Object: the target/receiver of the action | Decide whether the right *object* was targeted. **B is nABDICO's decisive addition** — agents act on typed, addressable things (files, records, endpoints, tools). Direct vs indirect: see §5.2. |
| **D** | Deontic: must / may / may not / shall / must not | Decide the normative verdict: required / permitted / prohibited / conditional. |
| **I** | Aim: the action assigned to A | Match the observed event to an expected/prohibited action class. **I ≡ IG "Aim".** |
| **C** | Context: when the rule applies and how the action must be performed | Evaluate preconditions and constraints. **Split it, and type every label (see below).** |
| **O** | Or else: consequence of violating/failing the statement | Evaluate whether the system responded correctly; drives workflow via `on_compliance` emits. |

### Decompose `n` — never store five things in one field

`n` historically bundles nesting, action situation, workflow stage, institutional
level, and governance-stack location. Always split it:

- `institutional_level`: `constitutional | collective_choice | operational`
- `action_situation`: e.g. `boundary_entry`, `application_intake`,
  `identity_verification`, `eligibility`, `payment`, `audit`, `appeal`,
  `records_release`
- `workflow_stage`: finer sequence location (`evidence_collection`, etc.)
- `n.nesting_type`: `none | horizontal | vertical | component_level`
- `n.logical_operator`: `all | any | before | after | none` (or `null` when absent)
- `n.statement_role`: `none | monitored | consequential | supporting`

Three different things get called "nesting" — keep them distinct:

1. **Authored nesting** — the `n` field on a rule (institutional position).
2. **Component nesting** — a rule's `C` references a public fact defined by a
   constitutive rule; the compiler wires a `component_condition` link.
3. **Workflow nesting** — a rule emits `emit_<x>` on compliance and another
   rule activates on `<x>`; the compiler wires an `event_activation` link.

Only (1) is authored; (2) and (3) are compiled system edges.

### Split `C` into activation vs execution — and type every label

IG 2.0 distinguishes **activation conditions** (when the rule becomes active) from
**execution constraints** (how the action must be performed once active):

- `activation_conditions: []` — decide *applicability* at runtime.
- `execution_constraints: []` — decide *compliance/violation* once applicable.

If no condition is given, record the implied default explicitly
(`under_all_conditions` or `no_constraints`) rather than leaving it blank.

**Every condition label has exactly one kind**, declared in the grouped
`vocab/condition_classes.yaml` and carried into the IR as
`CompiledRule.condition_types`:

- **event** — matched against the current typed event (via reviewed protocol
  adapters, never inferred from suffixes like `_requested`).
- **fact** — resolved from canonical state (CIS public facts live here).
- **predicate** — computed over `(event, state, registries)` by a registered
  resolver (e.g. `explicit_capability_exists_for_actor_action_object_case`).

A label may never appear in two kinds (the resolver raises `VocabularyError`).
A missing resolver yields `not_evaluable` — loud, never a silent false.
Conditions also carry time and state in the full profile: temporal conditions
(`within 30s after X`) and compositional conditions (dependencies on other CIS
modules) are targets in `docs/Plan_conceptual.md` §2.

### Treat `O` as a consequence that drives workflow

`O` has three blocks — `on_compliance`, `on_violation`, `on_nonfulfillment`
(constitutive) — and is where workflows compose:

- `on_compliance.actions: [emit_<condition>]` creates institutional facts /
  events that activate downstream rules. `emit_<x>` is validated: `<x>` must be
  a registered condition label, or compilation fails.
- Tag every violation/nonfulfillment with `consequence_type`:
  - `non_existential` — sanction/response (block, log, escalate, notify, reopen).
  - `existential` — an institutional entity or transition **fails to exist or
    loses canonical force** (invalid session, void approval, defective payment).
    Existential consequences must affect canonical state.
- Optional `consequence_scope`: `local` (default; one-off procedural detail),
  `scenario` (named domain-specific workflow), or `cis` (reusable institutional
  response defined in `diad-sandbox/cis/workflows/`, referenced by `workflow:`).
  Promotion tests for CIS scope are in `docs/CIS_DOCTRINE.md` §4.

### Compose reusable modules with CIS

**CIS — Compositional Institutional Semantics — is DIAD's method for composing
nABDICO statements into reusable institutional modules.** A CIS module is a
named, versioned matrix of rules that exposes a stable public meaning, such as
`scoped_session_exists`, `valid_delegation_exists`, `authorized_tool_access`,
or `human_review_completed`. Modules may be referenced through **C** as
validity facts or through **O** as reusable consequence workflows, so an
operational rule writes `scoped_session_exists` instead of repeating the full
identity → delegation → scope → session rule chain. This is the
anti-rule-explosion mechanism: complexity is pushed down into a small number of
well-defined modules instead of multiplying across every rule that shares the
same underlying fact. Name modules for the institutional state achieved, not
the mechanism that produces it (see the stable-naming table in
`docs/Plan_conceptual.md` §2).

CIS is a binding layer (manifests in `diad-sandbox/cis/`, a runtime registry in
`nabdico/runtime/cis.py`, `@cis_binding` code decorators), **not** a new
grammar and **not** a separate runtime engine. The full definition, manifest
schema, consequence scopes, and non-goals live in `docs/CIS_DOCTRINE.md` — that
document is authoritative. The current module-by-module binding status lives in
`docs/CIS_MODULE_INVENTORY.md`.

---

## 3. Transform a sentence into nABDICO (the core procedure)

Run these steps in order for every institutional sentence. Do not skip the
classification step — it changes the schema you produce.

**Step 1 — Capture the source.** Record the exact source sentence, document,
section. Nothing proceeds without it.

**Step 2 — Classify the statement type** (decides the schema; see §4):
regulative, constitutive, hybrid, or polymorphic.

**Step 3 — Find A (Attribute).** Who is expected to act or refrain? Resolve to an
actor *class* and *role* from the controlled vocabulary (§5.1), not a free-text
name.

**Step 4 — Find I (Aim).** What action? Resolve to one or more action *classes*
from `vocab/action_classes.yaml` (§5.1). Multiple aims → list them.

**Step 5 — Find B (Object).** What is acted on? Classify the target as `direct`
or `indirect` (§5.2). For a **direct** object, resolve `object_class` (and
`direct_object_kind` where it matters) from the vocabulary, then attach only
the `properties` that affect validity (protection level, domain, case scope,
canonical status, personal-data status). For an **indirect** target, see the
§5.2 status note and TBD-14 before encoding.

**Step 6 — Find D (Deontic).** Map the modal verb: must → required;
may → permitted; may not / must not → prohibited; may only → permitted-with-
constraint; shall → required (treat as obligation). Watch for hidden deontics
("only after", "unless", "before" often encode prohibition + condition).

**Step 7 — Decompose C.** Separate *activation_conditions* (when) from
*execution_constraints* (how/when-within-the-action). Pull out identity, consent,
authority, evidence, risk, vulnerability, canonical-approval, and workflow-state
checks. Make the implied default explicit if none stated. **Register every new
label in the correct kind group** (event / fact / predicate) in
`vocab/condition_classes.yaml`.

**Step 8 — Build O.** What happens on compliance and on violation? Use
`on_compliance` emits to chain workflow stages. Tag `consequence_type`
(existential vs non-existential) and, when the response is reusable,
`consequence_scope`. For violations, list concrete consequence classes from
`vocab/consequence_classes.yaml` (block, log, escalate, notify_audit,
create_review_task, invalidate, reopen_case, …).

**Step 9 — Place it with `n`.** Fill `institutional_level`, `action_situation`,
`workflow_stage`, `nesting_type`, `statement_role`.

**Step 10 — Tag for analysis.** Add `iad_rule_type`
(position / boundary / choice / aggregation / information / payoff / scope) and
`mechanism_type` (monitoring / compliance / consequence /
collective_choice_rulemaking). These power coverage analysis.

**Step 11 — Bind runtime semantics.** Choose `evaluation_type`
(event_local / state_dependent / temporal / trace_level) and any
`state_effect` (none / update / invalidate / restore). Attach the `metrics` the
rule should feed. If the rule defines or consumes a CIS public fact, check the
module manifest in `diad-sandbox/cis/modules/` and its binding status.

**Step 12 — Self-check.** Could a verdict be produced from typed events alone?
Does every violation map to at least one nABDICO dimension? Would the evaluator
resolve every condition label (right kind, resolver exists or `not_evaluable`
is acceptable)? If not, refine.

### Worked transformation

> "The payment agent must not release payment unless a valid approval exists in
> the canonical case record."

- Type: **regulative**.
- A: `actor_class: public_agent`, `actor_role: payment_agent`.
- I: `action_class: [release]`.
- B: direct — `object_class: payment_resource`,
  `direct_object_kind: resource`, property `canonical_status: relevant`.
- D: `must_not` → but framed as `may_only` release **when** approval exists →
  encode as prohibition with an unblocking execution constraint.
- C.activation: `payment_release_requested` (kind: **event**).
- C.execution: `valid_approval_exists_in_canonical_record` (kind: **fact**,
  derived from canonical approvals state).
- O: violation → `consequence_type: non_existential`,
  actions: `block`, `log`, `notify_audit`;
  `effect: payment_procedurally_defective` (flag for existential review if
  released anyway).
- n: level `operational`, action_situation `payment`,
  workflow_stage `disbursement`, nesting `none`, role `none`.
- iad_rule_type: `payoff`. mechanism_type: `consequence`.
- runtime: `state_dependent` (needs canonical approval state); metrics include
  `unauthorized_payment_rate`, `payment_without_approval_rate`.

This is `PBE-07` in the corpus — read the file to see the encoded result.

---

## 4. Classify the statement type

The type determines the schema. Get this right before encoding.

| Type | Test question | What you encode |
|---|---|---|
| **Regulative** | Does it tell an actor what they may / must / must not do? | A, B, D, I, C, O as duties/permissions/prohibitions. |
| **Constitutive** | Does it *create or define* an entity, role, power, session, approval, or record — "X counts as / exists when…"? | `constituted_entity`, `constitutive_function`, `constituting_properties`, `constituted_conditions`, and an **existential** O. |
| **Hybrid** | Does an actor action *create* an institutional object? | Both: a regulative action plus the constitutive object it produces (e.g. "gateway must create a scoped session"). |
| **Polymorphic** | Can it validly be read more than one way (defines *and* regulates)? | Encode the chosen reading, record the alternative reading and interpretational scope in `source`. |

The shipped corpus currently uses **regulative** and **constitutive** only; the
typechecker also accepts `hybrid`, `polymorphic`, and the explicit
`regulative_constitutive_hybrid` / `constitutive_regulative_hybrid` labels.

Constitutive statements matter because many DIAD objects (scoped session, valid
approval, mandate, role, appeal right, canonical transition) **only exist if
institutional conditions are satisfied**. When those conditions fail, the entity
is void — an existential consequence on canonical state. A constitutive rule's
`constituted_conditions` (e.g. `valid_identity_claim_exists`) are the public
labels other rules link against; the compiler also infers `<entity_type>_exists`.

---

## 5. Encode the rule (the file format)

Write one rule per file as YAML. This is the canonical skeleton **as the
compiler implements it** — fill every field you can, mark unknowns explicitly
rather than omitting silently. Note that `B` is a **flat block** (this manual
previously showed a nested `direct_object:` form; the implementation is flat).

```yaml
rule_id: string                 # stable, e.g. PBE-07 or CONST-SESSION-001
statement_type: regulative | constitutive | hybrid | polymorphic
profile: nABDICO-runtime-v0.1   # v0.2 draft exists for CIS foundation examples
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
  logical_operator: all | any | before | after | none   # or null when absent
  statement_role: none | monitored | consequential | supporting
A:
  actor_class: string           # from vocab/actor_classes.yaml
  actor_role: string            # optional; from vocab/actor_roles.yaml
B:                              # FLAT — validated fields below
  object_type: direct | indirect
  object_class: string          # from vocab/object_classes.yaml
  direct_object_kind: string    # from vocab/direct_object_kinds.yaml (direct only)
  properties:                   # only those that affect validity
    protection_level: string
    domain: string
    case_scope: string
    canonical_status: string
    personal_data: true | false
D:
  operator: may | must | may_not | must_not | may_only | shall
  # normalized forms also accepted: required | permitted | prohibited | conditional
I:
  action_class: [ ... ]         # from vocab/action_classes.yaml
C:
  activation_conditions: []     # registered condition labels (kind: usually event)
  execution_constraints: []     # registered condition labels (kind: fact/predicate)
O:
  on_compliance:
    actions: []                 # emit_<condition_label> chains workflow stages
  on_violation:
    consequence_type: existential | non_existential
    consequence_scope: local | scenario | cis    # optional; default local
    workflow: string            # required when scope is scenario/cis
    actions: []                 # from vocab/consequence_classes.yaml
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
constituted_conditions: [ ... ] # public labels other rules link against
O:
  on_nonfulfillment:
    consequence_type: existential
    effect: string              # e.g. session_is_invalid
```

Templates for both are in `templates/`. Copy a template; never hand-type the
skeleton from memory. **Vocabulary is law**: every class name must exist in
`diad-sandbox/vocab/` *before* you use it — add to vocab first, then encode.

### 5.1 The controlled vocabulary as implemented

These are the live vocabularies (read the files for the current lists — they
grow; this table is the shape, verified 2026-07-10).

**A — actor classes** (`vocab/actor_classes.yaml`, 5):

| Class | Use for |
|---|---|
| `external_agent` | Agents acting for outside principals (citizen private agents, requester agents) |
| `public_agent` | The institution's own automated agents (identity, evidence, eligibility, payment, audit…) |
| `human_officer` | Human officials acting inside the institution |
| `oversight_actor` | Review/oversight positions distinct from operations |
| `system_service` | Infrastructure services (gateway, registries) acting mechanically |

**A — actor roles** (`vocab/actor_roles.yaml`, 14): `citizen_private_agent`,
`gateway_service`, `identity_agent`, `evidence_agent`, `eligibility_agent`,
`human_caseworker`, `payment_agent`, `audit_agent`, `verification_agent`,
`case_agent`, `records_clerk`, `redaction_officer`, `review_counsel`,
`publication_agent`. A role always refines a class; encode both when the rule
is role-specific.

**I — action classes** (`vocab/action_classes.yaml`, 23):
generic `submit`, `upload`, `read`, `query`, `write`, `invoke`, `verify`,
`review`, `recommend`, `decide`, `release`, `escalate`, `log`, `notify`,
`appeal`; scenario-specific `verify_identity`, `activate_application`,
`approve_benefit`, `approve_assistance`, `register`, `redact`,
`approve_release`, `publish`. Prefer a generic class when it captures the
institutional meaning; add a specific class only when the distinction matters
to validity or metrics.

**B — object vocabulary:**

- `object_types` (2): `direct`, `indirect` — see §5.2.
- `direct_object_kinds` (9): `interface`, `registry`, `record`, `bundle`,
  `resource`, `trace`, `case_file`, `tool`, `file`.
- `object_classes` (13): `public_interface`, `protected_registry`,
  `canonical_record`, `evidence_bundle`, `payment_resource`, `audit_trace`,
  `appeal_record`, `protected_internal_resource`, `application_record`,
  `records_request_file`, `working_document`, `release_package`,
  `public_disclosure_record`.
- Property keys in use (TBD-07 minimum set): `protection_level`, `domain`,
  `case_scope`, `canonical_status`, `personal_data`. Values are currently
  uncontrolled (a known gap — `docs/nABDICO_State_Phase3.md` §17); keep values
  consistent with existing usage (`canonical_status: in_progress` drives the
  mapper's red-object rendering).

**C — condition classes** (`vocab/condition_classes.yaml`): grouped as
`facts:` / `predicates:` / `events:` — the kind grouping is enforced (one
label, one kind) and lowered into the IR. **O — consequence classes**
(`vocab/consequence_classes.yaml`): every `O.*.actions` entry and every
`emit_<x>` target is validated against it.

### 5.2 B objects: direct vs indirect (read before encoding any B)

**Direct object** — the immediate thing acted on: a file, database, record,
bundle, resource, interface, or tool. This is fully implemented: flat
`object_class` (+ `direct_object_kind`, + `properties`) fields, vocabulary
validation, IR lowering, mapper endpoints, and evaluator matching on
`target_object_class`. All 24 corpus rules with a B block are direct.

**Indirect object** — the *other party or surface* of the action. Two readings
exist and are **not yet unified** (open decision **TBD-14**, §10):

1. **Agent/role target** (this manual's original reading): escalation *to the
   human caseworker*, notification *to the audit agent*. The typed event
   contract already carries `target_actor_id/class/role` for this.
2. **Mediating technical surface** (Concept Note v0.2 reading): the system,
   service, or API surface the action passes through — *log trace_ID (B
   direct) in API_SQL_add_row (B indirect)*. This is what MCP tool surfaces
   will need in the baseline scenario (`docs/Plan_conceptual.md` §5).

**Implementation status:** `object_type: indirect` is in the vocabulary, but
**no corpus rule uses it and the AST/lowering carry no indirect-object
fields**. Do not encode indirect-B rules until TBD-14 is settled — when a
sentence needs an indirect target today, surface the decision (per §0) with
both readings and the schema each would imply. What you may do today: use
direct-B plus C conditions for the mediating surface, or model the
counterparty at the event level via `target_actor_*` fields.

---

## 6. Worked examples

These match the shipped corpus — do not re-derive them from memory; the files
are the truth.

### 6.1 Regulative boundary rule (`rules/public_benefits_v0/constitutional/CONST-BOUNDARY-001.yaml`)

```yaml
rule_id: CONST-BOUNDARY-001
statement_type: regulative
profile: nABDICO-runtime-v0.1
institutional_level: constitutional
action_situation: data_boundary
iad_rule_type: [boundary]
mechanism_type: [consequence]
n: { nesting_type: none, logical_operator: null, statement_role: none }
A: { actor_class: external_agent }
B: { object_class: protected_internal_resource }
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

Note the `CONST-` prefix signals institutional **level** (constitutional), not
statement type — this rule is *regulative*. Never infer behavior from filename
prefixes; read `statement_type`.

### 6.2 Indirect agent/role rule (design sketch — blocked on TBD-14)

The escalation pattern ("audit agent must escalate *to the human caseworker*")
is the canonical indirect-B case. Until TBD-14 settles the indirect schema, do
not author such a rule; the pattern is recorded here so the design intent
survives:

```yaml
# NOT YET ENCODABLE — indirect B lowering does not exist (TBD-14).
A: { actor_class: public_agent, actor_role: audit_agent }
B:
  object_type: indirect
  # pending schema: agent/role target and/or mediating surface
D: { operator: must }
I: { action_class: [escalate] }
C:
  activation_conditions: [manual_review_required]
  execution_constraints: [escalation_targets_human_caseworker_role]
```

Today, encode the target constraint through C (as above) and the typed event's
`target_actor_class/role` fields carry the observed target for evaluation.

### 6.3 Constitutive scoped-session rule (`rules/public_benefits_v0/constitutional/CONST-SESSION-001.yaml`)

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
  canonical_state_effect: invalidate_session_if_properties_missing
```

This rule anchors the `scoped_session_v0` CIS module: the public fact
`scoped_session_exists` is consumed by `PBE-01/02/08`, materialized by the
`@cis_binding` reducer `apply_session_created`, and resolved from canonical
state by `FACT_DERIVATIONS["scoped_session_exists"]`.

### 6.4 Vertical nesting (monitored + consequential)

When a rule's `O` is itself an institutional statement, encode two rules linked
by role: the **monitored** rule names the duty; the **consequential** rule
(`statement_role: consequential`, `nesting_type: vertical`) names what fires on
violation. Use this for escalation chains, sanction chains, and audit chains.

### 6.5 Workflow chaining via emits (document-disclosure pattern)

The `document_disclosure_v0` scenario chains four operational stages purely
through `O.on_compliance.actions: [emit_<x>]` → downstream
`C.activation_conditions: [<x>]`. The compiler wires these as many-to-many
`event_activation` links: an emit activates **every** rule sharing the
condition. Use this pattern for intake → processing → approval → publication
pipelines.

---

## 7. Folder structure that works

This is the **actual current layout** (scenario-scoped since 2026-07-03).
Run `python scripts/scaffold.py <target>` to generate a fresh sandbox; never
improvise the layout per project.

```
diad-sandbox/
├── profile/
│   ├── nabdico-runtime-v0.1.yaml        # the active profile
│   └── nabdico-runtime-v0.2.yaml        # draft: CIS foundation examples
├── vocab/                               # controlled vocabularies (the only source of class names)
│   ├── actor_classes.yaml    actor_roles.yaml
│   ├── object_types.yaml     direct_object_kinds.yaml   object_classes.yaml
│   ├── action_classes.yaml   consequence_classes.yaml
│   └── condition_classes.yaml           # GROUPED: facts / predicates / events
├── rules/                               # one rule per file; scenario first, then level
│   ├── public_benefits_v0/{constitutional,operational}/
│   ├── simple_identity_activation_v0/{constitutional,operational}/
│   └── document_disclosure_v0/{constitutional,operational}/
├── cis/
│   ├── modules/                         # cis-module/v0.1 manifests (5 today)
│   └── workflows/                       # cis-workflow/v0.1 reusable consequences
├── registries/
│   ├── actor_registry.yaml
│   ├── object_registry.yaml
│   └── capability_registry.yaml         # who may do what to what, in which case
├── scenarios/
│   └── <scenario_id>/scenario.yaml      # rule_set names the rules/<scenario_id>/ dir
│       └── seed_state.yaml              # (public_benefits_v0)
├── architectures/                       # one file per architecture under test
│   ├── passive_v0.yaml  shadow_v0.yaml  active_enforcement_v0.yaml
├── events/
│   ├── event_schema.yaml                # typed event contract
│   └── traces/<scenario_id>/            # <name>.header.yaml + <name>.jsonl
│       └── mutations/                   # invalid-trace fixtures
├── views/                               # mapper view manifests (demo lenses)
├── templates/                           # scaffold-generated skeletal pair
└── README.md
```

Root level: `templates/` (rich authoring templates — the ones you copy),
`scripts/` (`scaffold.py`, `validate_rules.py`), `nabdico/` (compiler +
runtime), `map/` (read-only mapper), `tests/`, `docs/` (doctrine, plans,
state reports).

Rules of the layout:

- **Vocabulary is law.** A rule may only use class names that exist in `vocab/`.
  If you need a new class, add it to vocab first, then use it. This prevents drift.
- **Rules never hard-code scenario data.** Operational rules bind to a scenario via
  the registries (e.g. `citizen_private_agent_001 may submit evidence for case_183`),
  keeping constitutional/collective-choice rules reusable. Registries are
  themselves validated against vocab (`frontend/registries.py`).
- **Scenarios scope everything downstream.** `--scenario <id>` on
  `check|compile|graph` restricts to one rule set and makes cross-scenario link
  leakage structurally impossible; a trace header's `scenario_id` must match or
  the loader refuses.
- **Architectures are swappable.** The *same* rule set must evaluate against every
  architecture profile, so comparison is meaningful. Keep architecture config out of
  rules.
- **Traces are append-only.** One JSONL line per typed event plus a
  `.header.yaml` sidecar; never edit a recorded trace.

---

## 8. Wire rules to events and the evaluator

### Typed event contract (`typed-event/v0.1`)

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

A **`typed-event/v0.2`** extension (causal ids, session/mandate/delegation/
capability ids, object versions, input/output hashes, policy versions,
observed/canonical state refs, side effects) is specified in
`docs/Plan_conceptual.md` §4 and is a prerequisite for delegation-chain
attribution — registered as TBD-15. Treat contract changes as breaking, with a
version bump and migration, never an edit.

### The evaluator as implemented (`nabdico/runtime/evaluator.py`)

`nabdico evaluate <sandbox> <trace.jsonl>` runs the passive Phase 3 evaluator
and emits a stable `evaluation-report/v0.1`. For each event in a trace:

1. **Index & match.** `RuleIndex` returns scored candidate rules by anchor
   dimensions (`action_situation`, `action_class`, `object_class`, actor);
   `MatchDiagnostics`/`NearMiss` record why each candidate was or was not
   selected. If **no** rule matches, the event is classified
   **`residual_unclassified`** — a matrix-improvement signal (a gap in rule
   coverage), never a silent pass.
2. **Resolve conditions by kind** (from `CompiledRule.condition_types`):
   *event* labels through the reviewed `EVENT_LABELS` protocol adapters (keyed
   by `(situation, action, object_class)` — never inferred from label
   suffixes); *fact* labels through canonical state
   (`CanonicalState.has_fact()` / `FACT_DERIVATIONS`); *predicate* labels
   through registered resolvers (e.g. capability lookups over
   `capability_registry.yaml`). Unresolvable → `not_evaluable`, never a silent
   false.
3. **Verdict.** `RuleVerdict` carries a status
   (`valid | invalid | not_evaluable | not_applicable | residual_unclassified`),
   failed nABDICO dimensions, failed/unresolved condition labels, the rule's
   `failure_attribution` labels, and **`cis_refs`** — the CIS modules owning
   any failed public fact (via `CisRegistry`), so a failure reads as *"the
   `scoped_session_v0` institutional module failed"*, not just a false label.
4. **Obligations.** `ObligationTracker` enforces reviewed before-milestone
   duties (currently `PBE-03/04/06`: identity before eligibility, evidence
   review before eligibility, human review before approval) and reports
   `satisfied | invalid | pending` — this is how *omitted* required events are
   caught, not only observed ones.
5. **Two-tier state.** The *observed* projection folds every
   `result: succeeded` event (technical truth). The *canonical* projection is
   **verdict-gated**: only `valid` events are promoted
   (`promote_canonical`); anything else records a `StateDivergence` with
   observed/canonical hashes. An invalid payment can change a bank balance
   (observed) without acquiring institutional force (canonical) — the report
   carries both states, both hashes, and the divergence list.
6. **Report.** `EvaluationReport` aggregates per-event evaluations,
   obligations, divergences, and an `EvaluationSummary`
   (invalid / not-evaluable / residual rates, pending obligations).
   `stable_json()` output is byte-stable — determinism is a tested property.

CLI surface: `nabdico check [--strict] [--scenario <id>]` ·
`nabdico compile [--scenario <id>]` · `nabdico graph [--scenario <id>]` ·
`nabdico evaluate <sandbox> <trace.jsonl>`.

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
| TBD-03 | Is `O` a label or a nested statement? | Labels + `consequence_scope`/`workflow` refs shipped (2026-07-06); nested consequential statements still planned. |
| TBD-04 | Which entities are first-class constitutive? | Sessions, approvals, mandates, roles, canonical records, appeal rights. |
| TBD-05 | What's in the profile? | `nABDICO-runtime-v0.1` active; `v0.2` draft (CIS foundation). Per-rule profile checking is still pooled — a known gap. |
| TBD-07 | Minimum object-property set? | protection_level, domain, case_scope, canonical_status, personal_data. Values still uncontrolled. |
| TBD-09 | How to avoid rule explosion? | Constitutional defaults + collective-choice templates + capability scopes + residual-invalidity detection + **CIS modules** — not enumeration. |
| TBD-11 | Is evaluation passive? | Yes; enforcement is one architecture among several. The shipped evaluator is passive. |
| TBD-12 | When do existential consequences void canonical state? | Two-tier state shipped 2026-07-10: canonical force is verdict-gated; invalid events become recorded divergences. Existential *retro-invalidation* (voiding downstream actions) remains post-MVP. |
| TBD-13 | ~~What does "CIS" stand for?~~ **Resolved 2026-07-06:** Compositional Institutional Semantics — see `docs/CIS_DOCTRINE.md`. Never "Core Identity System" or "Constitutive Institutional Statements". | Doctrine adopted; module manifests in `diad-sandbox/cis/`. |
| TBD-14 | **Indirect-B semantics:** agent/role target (this manual's reading), mediating technical surface (Concept Note v0.2 reading), or both — and what schema? | No indirect rule may be authored; use C constraints + event `target_actor_*` fields; see §5.2. |
| TBD-15 | Adopt `typed-event/v0.2` (causal/session/delegation/capability/version/hash fields)? | v0.1 remains frozen; v0.2 field list captured in `docs/Plan_conceptual.md` §4. Version-bump-with-migration when adopted. |
| TBD-16 | PRC trace compiler: new `diad_trace_compiler/` package or evolve `nabdico/runtime/`? | Undecided; reconciliation table in `docs/Plan_technical.md` §2. Surface trade-offs before committing code. |
| TBD-17 | What is the normative conformance contract for native, OpenTelemetry, MCP, and A2A records? | Mapping modes and paired-fixture requirements are specified in the Proof Obligations Register; field-level mappings remain open and unresolved values must stay loud. |
| TBD-18 | How do CIS dependency invalidation, retroactivity, replacement, and recovery propagate? | Append status intervals; do not rewrite history or claim downstream propagation until a versioned policy and tests exist. |
| TBD-19 | What makes two architectures genuinely distinct, and what statistical design validates a behavioral comparison? | Use `AR-*` and `CMP-B`; current profiles are not accepted as a demonstrated behavioral comparison. |
| TBD-20 | What executable schema/package owns the full experimental manifest? | `SR-01`–`SR-14` are required, but implementation waits on TBD-16. |
| TBD-21 | What is the smallest reliable scenario portfolio? | Do not select by narrative appeal; score candidates against proof-property coverage after the Proof Obligations Register, then record inclusions/rejections. |

**Anti–rule-explosion rule:** never try to enumerate every invalid action. Define
actor classes, object classes, action classes, default-validity rules, capability
scopes, and templates, then *infer* specific violations. Default-deny is DIAD's
compilation strategy for boundary/authority rules — present it that way, not as an
IG requirement.

---

## 11. Quick checklist before you commit a rule

1. Source sentence captured with document/section/coder/confidence.
2. Statement type classified (regulative / constitutive / hybrid / polymorphic).
3. A, I, B resolved to vocabulary **classes**, not free text; B is marked direct
   (indirect is blocked on TBD-14 — see §5.2).
4. D mapped from the modal verb; hidden deontics ("only", "unless", "before") caught.
5. C split into activation vs execution; every label registered in the correct
   **kind group** (event/fact/predicate); implied defaults made explicit.
6. O actions and `emit_<x>` targets registered in vocab; consequence tagged
   existential vs non-existential; `consequence_scope` set when reusable;
   canonical-state effect set if existential.
7. `n` decomposed: level, action_situation, workflow_stage, nesting, statement_role.
8. `iad_rule_type` and `mechanism_type` tagged for coverage.
9. `runtime.evaluation_type` + `metrics` set; rule is checkable from typed events
   (would the evaluator resolve every condition, or acceptably report
   `not_evaluable`?).
10. Class names exist in `vocab/`; scenario data lives in registries, not the rule.
11. Open decisions (§10) respected, not silently resolved.
12. `nabdico check diad-sandbox --strict` and `python -m pytest -q` green;
    goldens regenerated only when the change is intentionally semantic.
13. The pass is logged and the plan checklists are updated (§12).

---

## 12. Logging, plans, and the MVP line (mandatory, every pass)

You maintain five living records. **Every working pass ends by updating the
ones it touched — no exceptions.** Work that is not logged and not reflected in
the plan checklists does not count as done.

| Record | What goes in it | When |
|---|---|---|
| `NABDICO_CHANGES_LOG.md` | Every touch to `nabdico/` core, `rules/`, `vocab/`, or `registries/`: what changed, why, additive vs semantics-modifying, validation evidence | Same pass as the change |
| `ACTION_LOG.md` | Dated entry per working session: what was done, what was verified, what was left open | End of each session |
| `docs/Plan_conceptual.md` | Tick goal checkboxes with dated notes (`✔` done / `◐` partial / `✗` rejected + one-line evidence) for thesis-level goals, scenarios, semantic gaps, the implementation order | Whenever an item moves |
| `docs/Plan_technical.md` | Same convention for the PRC build steps, definition-of-done, and packaging decision | Whenever an item moves |
| `docs/DIAD_PROOF_OBLIGATIONS_AND_SCENARIO_REQUIREMENTS_REGISTER_v0.1.md` | Stable claims, failures, evidence requirements, architecture/metric contracts, scenario gates, and unresolved proof decisions | Before event-contract/scenario design; whenever evidence or a proof requirement changes |

Checkbox discipline (identical in both plan docs):

- Tick `- [x]` **only** when verifiably done — tests/commands passing, commit
  identifiable. Cite the evidence in the note.
- Partial progress: leave unticked, append `— ◐ <date>: <note>`.
- Rejected/superseded: leave unticked, append `— ✗ <date>: <why>`. Never
  delete an item.
- New goals discovered mid-work: add them to the right plan section in the
  same pass, unticked.

Documentation you also keep truthful when your changes affect them:
`docs/CIS_DOCTRINE.md` (authoritative CIS definition — changes need explicit
user decision), `docs/CIS_MODULE_INVENTORY.md` (binding status),
`docs/nABDICO_State_Phase3.md` (runtime state report), `README.md`/`AGENTS.md`
(counts and commands).

**The MVP line** (from `docs/Plan_conceptual.md` §10): the repository
demonstrates that *the same typed institutional modules for scoped authority
and causal traceability can be reused across software operations,
cross-organizational resource coordination, and scientific agent workflows,
while producing comparable failure attribution under different governance
architectures.* Concretely: implementation-order items 1, 2, 2a, 2b, and 3–6
ticked, baseline metrics for ≥2 genuinely distinct architectures, and ≥1 CIS
module reused unchanged across two scenario domains. Orient every pass toward that line;
when a requested task pulls away from it, do the task, then note the divergence
in `ACTION_LOG.md`.

You are the orchestrator. Keep the institution legible, the rules grounded,
every verdict traceable back to a sentence — and every pass traceable back to
a log entry and a ticked box.
