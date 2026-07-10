# nABDICO State in the Repository - Phase 3 Implementation Update

Generated: 2026-07-06 · **Updated: 2026-07-10 (phase 3 v0.2 — evaluator shipped)**

> **2026-07-10 status update.** This report was written on 2026-07-06 as the
> alignment map *before* the evaluator existed; it described §16 Layers 3–7 and
> the verdict shape as pending. Commit `f9c9782` ("phase 3 v0.2") then shipped
> the passive evaluator (`nabdico/runtime/evaluator.py`), a two-tier
> observed/canonical state model in `nabdico/runtime/state.py`, and the
> `nabdico evaluate` CLI command. **See §20 at the end for what actually
> landed.** The intersection catalogue (§14), the alignment map (§15), and the
> layered plan (§16) below remain accurate as the design intent; where the text
> still says "pending"/"planned", read §20 for the current status. See
> `NABDICO_CHANGES_LOG.md` (2026-07-10) for the full change record.

This report records the implementation state of nABDICO in this repository and
the Phase 3 alignment work behind the evaluator integration surface. It is
grounded in the current repo: 24 rules, 3 scenarios, the grouped condition
vocabulary, CIS manifests, typed event traces, canonical state reducers, the
passive evaluator, and the compiler/IR code.

Companion documents:

- `agent.md` is the authoring and operating model.
- `docs/CIS_DOCTRINE.md` is authoritative for CIS.
- `docs/CIS_MODULE_INVENTORY.md` inventories current CIS module bindings.

Validation snapshot (refreshed 2026-07-10):

- `python -m nabdico.cli check diad-sandbox --strict`
  - 24 rules checked, 0 failures, 0 link gaps.
- `python -m pytest -q`
  - 107 passed (was 91 at the 2026-07-06 foundations pass).
- `python -m nabdico.cli evaluate diad-sandbox <trace.jsonl>`
  - emits a stable `evaluation-report/v0.1` JSON.

## 1. Phase 3 Goal

Phase 3 is the point where nABDICO stops being only a compiler and mapper
language and becomes the rule semantics for trace evaluation. That requires a
single aligned vocabulary across:

- YAML rule files.
- Scenario declarations.
- Controlled vocabularies.
- Registries.
- CIS manifests.
- Typed events.
- Canonical state reducers and fact resolvers.
- Compiled IR and graph outputs.
- Tests and fixtures.

The core alignment principle for Phase 3 is:

> One label, one kind, one owner, one resolver.

Every condition label should have exactly one kind (`event`, `fact`, or
`predicate`). Every public fact should have one owning rule/module and one
runtime resolver path. Every rule reference should either resolve cleanly or
fail loudly as a validation error or link gap.

## 2. Current System Shape

The current nABDICO pipeline is:

```text
YAML rule
  -> RuleAst
  -> vocabulary resolution
  -> typecheck
  -> lower_rule()
  -> CompiledRule
  -> component graph / mapper data

scenario + trace header + JSONL events
  -> TypedEvent[]
  -> canonical state fold
  -> Phase 3 evaluator

CIS manifest
  -> CisRegistry
  -> public fact ownership
  -> code binding validation
  -> verdict/module attribution
```

The two most important contracts are:

- `nabdico.frontend.model.RuleAst`: the parsed YAML shape.
- `nabdico.ir.model.CompiledRule`: the stable compiled IR consumed by tools.

Everything downstream should read from compiled rules, typed events, canonical
state, and CIS registries. The mapper and evaluator should not re-infer
institutional categories from raw label names.

## 3. How Rules Are Written in YAML

Rules live under:

```text
diad-sandbox/rules/<scenario>/<level>/<RULE-ID>.yaml
```

The current scenario rule sets are:

| Scenario | Rule set | Purpose |
|---|---|---|
| `public_benefits_v0` | `public_benefits_v0` | Citizen/private-agent benefit application with session, evidence, eligibility, approval, payment, human review, appeal, and boundary rules. |
| `simple_identity_activation_v0` | `simple_identity_activation_v0` | CIS foundation demo for identity, delegation, active application, and assistance approval. |
| `document_disclosure_v0` | `document_disclosure_v0` | Records request, redaction, release clearance, publication, and disclosure rules. |

Each rule carries the same top-level institutional coordinates:

- `rule_id`
- `statement_type`
- `profile`
- `source`
- `institutional_level`
- `action_situation`
- `workflow_stage`
- `iad_rule_type`
- `mechanism_type`
- `n`
- `A`, `B`, `D`, `I`, `C`, `O`
- `runtime`
- `metrics`

Constitutive rules additionally carry:

- `constituted_entity`
- `constitutive_function`
- `constituting_properties`
- `constituted_conditions`

## 4. Rule Types

The repo currently uses two statement types in the corpus:

- `regulative`: tells an actor what they may, must, may only, or must not do.
- `constitutive`: defines when an institutional entity or fact exists.

The typechecker also recognizes hybrid/polymorphic labels, but the shipped
corpus is currently regulative plus constitutive.

### Regulative Rule Shape

A regulative rule uses the ABDICO behavioral spine:

```yaml
A:
  actor_class: public_agent
  actor_role: payment_agent
B:
  object_class: payment_resource
  object_type: direct
  direct_object_kind: resource
D:
  operator: may_only
I:
  action_class: [release]
C:
  activation_conditions: [payment_release_requested]
  execution_constraints: [valid_approval_exists_in_canonical_record]
O:
  on_violation:
    consequence_type: non_existential
    actions: [block, log, notify_audit]
runtime:
  evaluation_type: state_dependent
  state_effect: none
```

Regulative runtime question:

> Did the expected actor perform the expected action on the expected object,
> under the required conditions, with the required consequence?

### Constitutive Rule Shape

A constitutive rule defines institutional existence:

```yaml
constituted_entity:
  entity_type: scoped_session
constitutive_function: exists_as_valid_session
constituting_properties:
  - citizen_identity_verified
  - private_agent_authorized
constituted_conditions:
  - scoped_session_exists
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

Constitutive runtime question:

> Does the institutional object or public fact exist, and if not, what loses
> canonical force?

## 5. The nABDICO Components

| Component | Role | YAML / AST field | Vocabulary / validation | IR destination |
|---|---|---|---|---|
| `n` | Location, nesting, and statement role | `n` plus top-level `institutional_level`, `action_situation`, `workflow_stage` | Typechecked values for `nesting_type`, `logical_operator`, `statement_role`; level typechecked | `guard.nesting`, top-level IR fields, mapper `n` edge |
| `A` | Actor expected to act or refrain | `A.actor_class`, `A.actor_role` | `actor_classes.yaml`, `actor_roles.yaml` | `guard.actor_class`, `guard.actor_role` |
| `B` | Object or target of action | `B.object_class`, `B.object_type`, `B.direct_object_kind`, `B.properties` | `object_classes.yaml`, `object_types.yaml`, `direct_object_kinds.yaml`; properties mostly free text | `guard.object_class`, `guard.object_type`, `guard.direct_object_kind`, expanded edge properties |
| `D` | Deontic force | `D.operator` | Typechecked enum (`must`, `may`, `may_only`, etc.) | `norm.deontic_operator` |
| `I` | Aim/action | `I.action_class` | `action_classes.yaml` | `guard.action_classes` |
| `C` | Conditions | `C.activation_conditions`, `C.execution_constraints` | `condition_classes.yaml` and condition kind grouping | `guard.activation_conditions`, `guard.execution_constraints`, `condition_types` |
| `O` | Consequence | `O.on_compliance`, `O.on_violation`, `O.on_nonfulfillment` | `consequence_classes.yaml`; `emit_*` targets must be registered conditions | `consequence` |

## 6. The Role of `n`

`n` is the positional and nesting component. In this repository it is split
across several fields:

- `institutional_level`: `constitutional`, `collective_choice`, or
  `operational`.
- `action_situation`: domain arena, such as `payment`, `boundary_entry`,
  `identity_verification`, `data_boundary`, or `records_release`.
- `workflow_stage`: finer stage inside the scenario flow.
- `n.nesting_type`: `none`, `horizontal`, `vertical`, or `component_level`.
- `n.logical_operator`: `all`, `any`, `before`, `after`, or `none`.
- `n.statement_role`: `none`, `monitored`, `consequential`, or `supporting`.

Current implementation status:

- `n` is validated and lowered into `CompiledRule.guard.nesting`.
- `n.nesting_type` creates a mapper edge to `nesting:<type>`.
- `n` does not yet drive runtime sequencing or temporal conformance.
- Actual cross-rule nesting is currently compiled through component links and
  event activation links, not by interpreting `n` alone.

There are three different things people may mean by "nesting":

1. Authored nesting: the `n` field on a rule.
2. Component nesting: a rule uses a public fact in `C`, and that fact is
   defined by a constitutive rule.
3. Workflow nesting: a rule emits an event-like condition with `emit_*`, and
   that activates another rule.

Phase 3 should keep these distinct. `n` is the institutional position. Component
and workflow links are compiled system edges.

## 7. The Types of `C`

`C` has two important axes.

### Axis 1: Activation vs Execution

`activation_conditions` answer:

> When does this rule become applicable?

`execution_constraints` answer:

> Once the rule is applicable, what must be true for the action or entity to be valid?

For Phase 3 evaluation:

- Activation conditions should decide applicability.
- Execution constraints should decide compliance/violation.

### Axis 2: Event, Fact, Predicate

`diad-sandbox/vocab/condition_classes.yaml` groups all conditions into:

- `events`: labels matched against the current typed event or event emission.
- `facts`: labels resolved from canonical state.
- `predicates`: labels computed from `(event, state, registries)`.

`nabdico.frontend.resolve.load_condition_kinds()` enforces that a condition
label belongs to exactly one kind. `lower_rule()` carries those kinds into
`CompiledRule.condition_types`.

Examples:

| Label | Kind | Typical role |
|---|---|---|
| `session_creation_requested` | event | Activates `CONST-SESSION-001` |
| `scoped_session_exists` | fact | Guards public-benefits actions |
| `explicit_capability_exists_for_actor_action_object_case` | predicate | Checks protected-resource access |
| `valid_identity_claim_exists` | fact | Guards activation of an application |
| `identity_review_completed` | event | Connects identity review to downstream activation |

Missing fact/predicate resolution must produce `not_evaluable`, not silent
false. `CanonicalState.has_fact()` already returns `None` for underivable facts.

## 8. The `B` Object

`B` defines the target of action. It is more than a string label; it is where
nABDICO decides what kind of object the institution is acting on.

Current fields:

- `object_type`: `direct` or `indirect`.
- `object_class`: controlled object class.
- `direct_object_kind`: direct object category such as interface, record,
  bundle, resource, registry, or file.
- `properties`: additional object metadata.

Direct object examples:

- `public_interface`
- `protected_internal_resource`
- `canonical_record`
- `payment_resource`
- `evidence_bundle`
- `records_request_file`

Important object properties currently used in YAML:

- `canonical_status`
- `protection_level`
- `domain`
- `case_scope`
- `personal_data`

Current gap:

- Object property keys and values are not yet controlled by a vocabulary.
- This matters because mapper and evaluator behavior may depend on exact
  strings, such as `canonical_status: in_progress`.

Phase 3 recommendation:

- Add an object property vocabulary or schema for known property keys and
  allowed values.
- Validate `B.properties` during resolution.

## 9. Institutional Level vs Statement Type

Do not conflate rule level with rule type.

`institutional_level` answers:

> Where does this rule sit in the governance stack?

`statement_type` answers:

> What kind of institutional work does this statement do?

Example:

- `CONST-BOUNDARY-001` is constitutional-level but regulative.
- It regulates external-agent access to protected internal resources.
- Its `CONST-` prefix signals level, not statement type.

Phase 3 evaluator implication:

- Never infer rule behavior from filename prefix.
- Read `statement_type`, `institutional_level`, `D`, `I`, and `runtime`
  directly from the compiled IR.

## 10. Scenario Alignment

Scenarios are the bridge between a rule set and a trace/evaluation context.

Current scenario files declare:

- `scenario_id`
- `description`
- `public_agents`
- `external_agents`
- `rule_set`

Current scenario/rule-set alignment:

| Scenario | Rule directory | Agents declared | Runtime fixtures |
|---|---|---|---|
| `public_benefits_v0` | `rules/public_benefits_v0` | identity, evidence, eligibility, human review, payment, audit, citizen private agent | happy path and mutation traces |
| `simple_identity_activation_v0` | `rules/simple_identity_activation_v0` | identity, verification, case, citizen private agent | compile/graph tests |
| `document_disclosure_v0` | `rules/document_disclosure_v0` | records, redaction, review, publication, citizen private agent | compile/graph tests |

The trace loader validates typed-event rows against vocabularies and registries.
It also refuses cross-scenario evaluation, so a trace header's scenario must
match the requested scenario.

Phase 3 recommendation:

- Treat scenario files as the root context for evaluation.
- Evaluation should load the scenario, then its rule set, seed state,
  architecture, traces, registries, and CIS modules.
- Agent lists in `scenario.yaml` should be checked against `actor_roles.yaml`
  and eventually against registry entries.

## 11. Compiler and IR Intersection Points

The compiler has several important joins:

### YAML to RuleAst

`nabdico.frontend.load.load_rule()` parses one YAML file into `RuleAst`.

The model permits extra fields, so the repo can evolve YAML without breaking
older parses. That flexibility is useful, but it also means semantically
important fields must be deliberately lowered into `CompiledRule`.

### RuleAst to Controlled Vocab

`nabdico.frontend.resolve.resolve_rule()` checks:

- `A.actor_class`
- `A.actor_role`
- `B.object_class`
- `B.object_type`
- `B.direct_object_kind`
- `I.action_class`
- `C.activation_conditions`
- `C.execution_constraints`
- `O.*.actions`

`emit_<condition>` consequences are only valid when `<condition>` is a
registered condition label.

### RuleAst to Typecheck

`nabdico.frontend.typecheck.typecheck_rule()` checks:

- statement type support
- institutional level
- source provenance
- decomposed `C`
- `n` values
- regulative vs constitutive shape
- consequence scope shape
- runtime evaluation type and state effect

### RuleAst to CompiledRule

`nabdico.ir.lower.lower_rule()` emits:

- top-level identity and position fields
- `guard`
- `condition_types`
- `norm`
- `consequence`
- `component_links`
- `map_edges`
- `expanded_edges`
- `runtime`
- `failure_attribution`
- `metrics`
- `source`

Current gap:

- `mechanism_type` is parsed into `RuleAst`, but not lowered into
  `CompiledRule`.

### Constitutive Rules to Component Links

`compiler._component_index()` maps public existence labels from constitutive
rules to their defining rule.

Sources of labels:

- `constituted_conditions`
- inferred `<entity_type>_exists`

Consumer rules link to definers when their `C` references those labels.

Example:

- `PBE-01` references `scoped_session_exists`.
- `CONST-SESSION-001` defines `scoped_session_exists`.
- The compiler emits a component link from `PBE-01` to `CONST-SESSION-001`.

### `emit_*` to Event Activation Links

`compiler._event_index()` maps activation conditions to every rule activated
by that condition. `compiler._event_links_for_rule()` links
`O.on_compliance.actions: [emit_<condition>]` to all matching activation rules.

Example:

- `OPS-VERIFY-IDENTITY-001` emits `identity_review_completed`.
- `CONST-IDENTITY-CLAIM-001` activates on `identity_review_completed`.
- `OPS-ACTIVATE-APPLICATION-001` also activates on `identity_review_completed`.
- The compiler emits many-to-many event activation links.

## 12. CIS Fit

CIS means Compositional Institutional Semantics. It is not a second grammar.
It is the binding layer that lets nABDICO rules expose reusable public meaning.

The current CIS modules are:

| Module | Public fact | Internal rules | Used by | Runtime binding status |
|---|---|---|---|---|
| `scoped_session_v0` | `scoped_session_exists` | `CONST-SESSION-001` | `PBE-01`, `PBE-02`, `PBE-08` | Has decorated state reducer; fact derivation exists but is not decorated as a fact resolver |
| `valid_identity_v0` | `valid_identity_claim_exists` | `CONST-IDENTITY-CLAIM-001`, `OPS-VERIFY-IDENTITY-001` | `OPS-ACTIVATE-APPLICATION-001`, `CONST-ACTIVE-APPLICATION-001` | Manifest/graph only; no resolver/reducer binding |
| `valid_delegation_v0` | `valid_delegation_exists` | `CONST-DELEGATION-001` | `OPS-SUBMIT-APPLICATION-001` | Manifest/graph only; no resolver/reducer binding |
| `authorized_tool_access_v0` | `authorized_tool_access` | `CONST-BOUNDARY-001` | none | Manifest only; boundary rule currently uses a predicate instead of the public fact |
| `human_review_required_v0` | `human_review_completed` | none | none | `design_only`; state code has unbound support |

The clean CIS path for a public fact should be:

```text
condition_classes.facts
  -> CIS public_interface.facts
  -> internal_rules define the fact
  -> code_bindings reducers/fact_resolvers materialize it
  -> used_by.rules consume it through C
  -> evaluator reports cis_refs on failure
```

Current strongest implementation:

- `scoped_session_v0`
  - `apply_session_created` is decorated with `@cis_binding`.
  - Succeeded boundary-entry/public-interface events create a session.
  - `FACT_DERIVATIONS["scoped_session_exists"]` resolves the public fact.
  - `tests/test_state.py` verifies reducer binding and fact behavior.

Current CIS gaps:

- Most public facts lack decorated fact resolvers.
- Some module facts are declared but not consumed.
- Some state derivations exist but are not yet declared in CIS manifests.
- Manifest `code_bindings.tests` coverage is incomplete for related fixtures.

## 13. Runtime State and Facts

`nabdico.runtime.state.CanonicalState` currently stores:

- `cases`
- `sessions`
- `approvals`
- `payments`
- `applied_event_ids`

State changes are event-sourced through `fold()`:

- already-applied events are idempotent no-ops;
- only `result: succeeded` events mutate state;
- mutation dispatch is keyed by
  `(action_situation, action_class, target_object_class)`;
- reducers update canonical entities and stage history.

Current fact derivations include:

- `scoped_session_exists`
- `valid_approval_exists`
- `valid_approval_exists_in_canonical_record`
- `decision_recorded_for_case`
- `human_review_completed`
- `identity_verified`
- `evidence_complete`
- `active_application_exists`

Important alignment issue:

- `valid_identity_claim_exists`, `valid_delegation_exists`, and
  `authorized_tool_access` are public CIS facts but are not currently derivable
  from `CanonicalState`.
- `identity_verified` is derivable, but it is not the same label as the CIS
  public fact `valid_identity_claim_exists`.

## 14. System Intersection Catalogue

These are the main places where names and shapes must align.

| ID | Intersection | Join key | Current enforcement | Status |
|---|---|---|---|---|
| I1 | YAML rule fields to vocab | actor/object/action/condition/consequence labels | `resolve_rule()` | Solid |
| I2 | Scenario `rule_set` to rule directory | scenario rule-set id | scenario-scoped compile/tests | Solid |
| I3 | Trace scenario to requested scenario | `scenario_id` | `load_trace()` | Solid |
| I4 | Registry ids/classes to vocab | actor/object/capability names | registry validation/tests | Solid |
| I5 | `C` labels to condition kind | condition label | `load_condition_kinds()` | Solid |
| I6 | Constitutive public facts to consumer `C` | fact label | compiler component links | Solid |
| I7 | `emit_*` consequences to activation conditions | condition label | compiler event links | Solid |
| I8 | CIS public facts to condition facts | fact label | `validate_cis()` | Solid |
| I9 | CIS internal/used-by rules to corpus | rule id | `validate_cis()` | Solid |
| I10 | CIS code bindings to importable functions | dotted import path | `validate_cis()` | Solid but not exhaustive |
| I11 | Public facts to canonical fact resolvers | fact label | `CanonicalState.has_fact()` | Partial |
| I12 | Event rows to event model/vocab/registries | event fields | `load_trace()` | Solid |
| I13 | `B.properties` to allowed property vocabulary | property key/value | none | Gap |
| I14 | `constituting_properties` to vocabulary | property labels | none directly | Gap |
| I15 | `mechanism_type` to compiled IR | field name | parsed but not lowered | Gap |
| I16 | Rule profile to per-profile feature set | `profile` | pooled profile support | Partial |
| I17 | Failed facts to CIS verdict attribution | fact label/module id | planned evaluator behavior | Pending |
| I18 | `n` to temporal/sequence evaluation | nesting fields | parsed/lowered only | Pending |

## 15. Vocabulary Alignment Work

The current grouped condition vocabulary is the right direction. Phase 3 should
now finish the alignment so the evaluator has no ambiguous labels.

### 15.1 Keep `condition_classes.yaml` as the condition authority

Every `C` label must remain registered as exactly one of:

- `event`
- `fact`
- `predicate`

No label should appear in two groups. No evaluator code should infer kind from
name suffixes like `_requested` or `_exists`.

### 15.2 Promote constituting properties into typed predicates

Constitutive rules currently list internal properties such as:

- identity evidence present;
- delegation not expired;
- redaction log attached;
- consent present;
- case scope defined.

Some are already in `condition_classes.predicates`, but the relationship is
not validated directly for `constituting_properties`.

Recommendation:

- Require every `constituting_properties` label to be a registered predicate
  or fact.
- Prefer predicates for evidence/state checks.
- Keep public module outputs as facts.

### 15.3 Align CIS public facts with state resolvers

For every fact in `public_interface.facts`:

- there should be a registered `condition_classes.facts` entry;
- one module should own it;
- the module should identify its internal rule(s);
- runtime should provide a decorated fact resolver or documented design-only
  exception.

Priority facts:

- `valid_identity_claim_exists`
- `valid_delegation_exists`
- `authorized_tool_access`
- `human_review_completed`
- `scoped_session_exists` as a decorated fact resolver, not only an internal
  `FACT_DERIVATIONS` entry.

### 15.4 Resolve `authorized_tool_access`

`authorized_tool_access_v0` exposes a public fact, but
`CONST-BOUNDARY-001` currently uses the predicate
`explicit_capability_exists_for_actor_action_object_case`.

Two possible designs:

1. Keep `authorized_tool_access` as a public fact derived from the capability
   registry, and make boundary rules consume it.
2. Treat access authorization as a predicate-only module and stop exposing a
   public fact.

Recommendation:

- Prefer option 1. It makes authorized access behave like other reusable CIS
  facts and gives the module a real `used_by` consumer path.

### 15.5 Add object property validation

Create a small controlled vocabulary/schema for `B.properties`, at least:

- `canonical_status`
- `protection_level`
- `domain`
- `case_scope`
- `personal_data`

This will keep mapper semantics, evaluator semantics, and YAML examples from
drifting.

### 15.6 Lower `mechanism_type`

`mechanism_type` is currently parsed but not emitted in `CompiledRule`.

Recommendation:

- Add `mechanism_type: list[str]` to `CompiledRule`.
- Lower it from `RuleAst`.
- Use it in coverage reports and mechanism-level metrics.

### 15.7 Make profile checking per-rule

Current profile support is pooled across files in `diad-sandbox/profile/`.

Recommendation:

- Resolve the specific profile named by `rule.profile`.
- Check that rule against that profile's supported statement types and runtime
  capabilities.

## 16. Comprehensive Phase 3 Implementation Approach

The implementation should proceed in layers so each layer closes one
intersection point.

### Layer 1: Vocabulary Hygiene

- Validate `constituting_properties`.
- Validate `B.properties`.
- Lower `mechanism_type`.
- Make profile checks per-rule.
- Add tests that mutate these fields and assert loud failures.

### Layer 2: Runtime Resolver Registry

- Create explicit resolver registration for predicates and facts.
- Decorate CIS fact resolvers with `@cis_binding(role="fact_resolver")`.
- Keep `CanonicalState.has_fact()` as the canonical fact access API.
- Return `not_evaluable` for missing resolvers.

### Layer 3: Rule Index

Index compiled rules by:

- `action_situation`
- `action_class`
- `actor_class` / `actor_role`
- `object_class`
- `object_type`
- `direct_object_kind`

The index should return all possible candidates. Final applicability is decided
by `C.activation_conditions`, not by the index alone.

### Layer 4: Condition Evaluation

Evaluate conditions by kind:

- `event`: compare to the current `TypedEvent` or emitted event label.
- `fact`: resolve through canonical state and CIS ownership.
- `predicate`: resolve through a registered predicate function.

Activation failure means the rule is not applicable. Execution failure means
the rule is violated or nonfulfilled.

### Layer 5: Verdicts and Attribution

Verdicts should include:

- rule id;
- applicable / not applicable / satisfied / violated / not evaluable;
- failed nABDICO dimensions (`A`, `B`, `D`, `I`, `C`, `O`, and eventually `n`);
- failed condition labels;
- CIS module refs for failed public facts;
- consequence metadata;
- state effect recommendation.

### Layer 6: Canonical State Folding

State folding should remain deterministic and idempotent.

Open design question — **resolved in phase 3 v0.2 (2026-07-10):**

- Should state fold all succeeded events first and evaluate after, or should
  evaluator verdicts gate which events are canonical?

Resolved with a **two-tier projection**: the *observed* projection folds every
`result: succeeded` event (`OBSERVED_EVENT_EFFECTS`, via `observe_event()`); the
*canonical* projection is verdict-gated (`CANONICAL_EVENT_EFFECTS`, via
`resolve_event()` — a `valid` verdict promotes the event, otherwise a
`StateDivergence` is recorded). See §20 and `nabdico/runtime/state.py`.

### Layer 7: Metrics and Reports

Metrics should aggregate from rule and CIS metadata:

- rule violation rates;
- failed condition rates;
- module-level failure rates;
- not-evaluable rates;
- actor/object/deontic failure attribution;
- architecture comparison outputs.

## 17. Current Known Gaps

1. `constituting_properties` are not directly vocab-validated.
2. `B.properties` keys/values are not controlled.
3. `mechanism_type` is parsed but not lowered into `CompiledRule`.
4. Several CIS public facts lack decorated fact resolvers.
5. `authorized_tool_access` is exposed as a fact but not consumed as one.
6. `human_review_required_v0` is intentionally `design_only`.
7. `valid_identity_claim_exists` and `valid_delegation_exists` are graph-level
   facts but not canonical-state facts yet.
8. `n` is represented and mapped, but not yet evaluated as temporal or
   sequence semantics. **(Partly closed 2026-07-10:** the evaluator's
   `ObligationTracker` now enforces a small set of reviewed before-milestone
   obligations for `PBE-03`/`PBE-04`/`PBE-06`; general `n`-driven sequencing is
   still not derived from the IR.)
9. Profile checking is pooled across profiles, not strict per named profile.
10. ~~The evaluator verdict shape is still pending.~~ **Resolved 2026-07-10:**
    `RuleVerdict`/`ObligationVerdict`/`EventEvaluation`/`EvaluationReport` ship
    in `nabdico/runtime/evaluator.py` (`evaluation-report/v0.1`). See §20.

## 18. What Is Already Working

The repo already has a solid Phase 3 base:

- Rules are scenario-scoped.
- YAML parses into explicit AST components.
- Core vocabularies validate A, B, I, C, and O actions.
- Conditions are grouped by runtime kind.
- Compiler emits stable compiled rules.
- Constitutive facts link to consuming rules.
- `emit_*` consequences link to activation conditions.
- CIS manifests validate public facts, internal rules, used-by rules, metrics,
  workflows, and importable bindings.
- Trace loading validates typed events, registry ids, vocab classes, ordering,
  duplicate event ids, and scenario mismatch.
- Canonical state folding is deterministic, pure, and idempotent.
- Current tests and strict checks are green.

## 19. Bottom Line

nABDICO in this repo is already a coherent institutional rule language with a
compiler, typed conditions, component graph, CIS layer, typed events, and a
canonical state reducer. Phase 3 should now finish the runtime semantics by
aligning every remaining free-text or partially-bound label to one of the
explicit system joins:

- YAML field to vocabulary.
- Scenario to rule set.
- Condition label to kind.
- Constitutive public fact to defining rule.
- Public fact to CIS module.
- CIS module to runtime resolver/reducer.
- Typed event to rule index.
- Verdict to failure attribution and module ownership.

Once those joins are closed, the evaluator can stay simple: a pure, auditable
function over compiled rules, scenario context, CIS registry, typed traces, and
canonical state.

## 20. Phase 3 v0.2 — what shipped (2026-07-10)

Commit `f9c9782` turned the plan above into a running evaluator. The pieces:

### The passive evaluator (`nabdico/runtime/evaluator.py`)

`evaluate_trace(sandbox, trace) -> EvaluationReport` is the pure `(compiled
rules, scenario, CIS registry, typed trace, state) -> verdicts` function §19
called for. It stays passive: it never blocks, only scores. Output is versioned
`evaluation-report/v0.1` with a byte-stable `stable_json()`.

- **Layer 3 (rule index) — done.** `RuleIndex` returns scored candidates per
  event by anchor dimensions (`action_situation`, `action_class`,
  `object_class`, actor); `MatchDiagnostics`/`NearMiss` explain each selection.
  No candidate → `residual_unclassified` (the matrix-improvement signal), never
  a silent pass.
- **Layer 4 (condition evaluation by kind) — done.** `resolve_condition()`
  dispatches on the compiled `condition_types` kind:
  - `event` → reviewed protocol adapters (`EVENT_LABELS`, keyed by
    `(situation, action, object_class)`), never inferred from label suffixes;
  - `fact` → canonical state via `CanonicalState.has_fact()` /
    `FACT_DERIVATIONS`;
  - `predicate` → registered resolvers (e.g. `_capability_exists` over the
    capability registry).
  Unresolvable conditions return `not_evaluable`, never a silent false.
- **Layer 5 (verdicts and attribution) — done.** `RuleVerdict` carries status
  (`valid | invalid | not_evaluable | not_applicable | residual_unclassified`),
  failed nABDICO dimensions, failed/unresolved condition labels, failure
  labels, and **`cis_refs`** — the CIS modules that own any failed public fact,
  resolved through `CisRegistry`. `EventEvaluation` aggregates per event;
  `EvaluationReport` adds the observed/canonical states, their content hashes,
  `divergences`, and an `EvaluationSummary` (invalid / not-evaluable / residual
  rates, pending obligations). This closes intersection **I17** (failed facts →
  CIS verdict attribution).
- **Obligations (partial `n`/temporal, I18).** `ObligationTracker` +
  `OBLIGATION_SPECS` enforce reviewed before-milestone duties for `PBE-03`
  (identity before eligibility), `PBE-04` (evidence review before eligibility),
  and `PBE-06` (human review before approval). The specs are explicit and keyed
  by rule id — the frozen IR exposes no independent trigger/milestone field, so
  this is documented scoped debt rather than inference.

### Two-tier observed/canonical state (`nabdico/runtime/state.py`)

The Layer-6 open question is resolved (see §16):

- `OBSERVED_EVENT_EFFECTS` folds every `result: succeeded` event
  (`observe_event()` / `fold_observed()`) — the technical projection.
- `CANONICAL_EVENT_EFFECTS` is verdict-gated (`resolve_event()`): a `valid`
  verdict calls `promote_canonical()`; anything else records a
  `StateDivergence` (with observed/canonical hashes) instead of mutating
  canonical state. Session and approval creation use the validity reducers
  (`apply_session_created`, `apply_approval_created`) only in the canonical tier.
- `EvaluationState` bundles observed + canonical + divergences.
- Backward compatibility: `fold()` / `fold_trace()` now mean observed-only
  folding, so older state callers keep working. This closes intersection
  **I11** for the session/approval facts.

### CLI

`nabdico evaluate <sandbox> <trace.jsonl>` loads the trace and prints the stable
report. `check` / `compile` / `graph` are unchanged.

### Still open after v0.2

Gaps 1–3, 4–5 (CIS fact resolvers / `authorized_tool_access` consumption), 7
(`valid_identity_claim_exists` / `valid_delegation_exists` not yet canonical
facts), and 9 (per-profile checking) from §17 remain. General `n`-driven
temporal/sequence evaluation beyond the three reviewed obligation specs is still
not derived from the IR. Metrics/reporting (§16 Layer 7) is limited to the
`EvaluationSummary` rates; module-level and architecture-comparison aggregation
is not built yet.
