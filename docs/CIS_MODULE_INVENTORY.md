# CIS Core Module Binding Inventory

Generated 2026-07-06 for the five core CIS module manifests in
`diad-sandbox/cis/modules/`. **Refreshed 2026-07-10** for phase 3 v0.2.

> **Later manifest-gate update (2026-07-10):** CIS scenario references now
> validate against typed declared manifests rather than physical rule
> directories. Whole compilation and graph generation share the canonical
> 24-rule union; `constitutional` and `operational` are not scenario IDs.

This inventory follows the source-of-truth order in `docs/CIS_DOCTRINE.md`:
module manifests define CIS meaning, `@cis_binding` decorators are
implementation evidence, and declared tests/trace fixtures verify the binding.

> **2026-07-10 (phase 3 v0.2).** The binding gaps below are unchanged — no new
> `@cis_binding` fact resolvers were added — but the evaluator now *consumes*
> CIS: `nabdico/runtime/evaluator.py` emits `cis_refs` on a `RuleVerdict` when a
> failed public fact is owned by a module (via `CisRegistry`). The state
> dispatch tables were also renamed: the single `EVENT_EFFECTS` became the
> two-tier `OBSERVED_EVENT_EFFECTS` / `CANONICAL_EVENT_EFFECTS`; the code
> references below are updated to match. See `NABDICO_CHANGES_LOG.md`
> (2026-07-10) and `docs/nABDICO_State_Phase3.md` §20.

> **P1 pass (2026-07-10, later same day):** three new module manifests were
> added for `delegated_case_operation_v0` (portfolio v0.2 P1):
> `mandate_scope_validity_v0` (draft; reducer
> `nabdico.runtime.state.apply_mandate_registered` bound via `@cis_binding`;
> `FACT_DERIVATIONS["valid_mandate_exists"]`), `session_scope_validity_v0`
> (draft; reuses `apply_session_created`;
> `FACT_DERIVATIONS["delegated_session_exists"]`), and `action_provenance_v0`
> (design_only — `action_provenance_record_exists` underivable until
> typed-event/v0.2, TBD-15). Corpus is now 30 rules / 8 module manifests.

## Validation Snapshot (refreshed 2026-07-10)

- `python -m nabdico.cli check diad-sandbox --strict`
  - Result: 30 rules checked, 0 failures, 0 link gaps (24 at the morning pass).
- `python -m pytest tests/test_cis_registry.py tests/test_state.py -q`
  - Result: 27 passed (was 23 at the 2026-07-06 pass).

## Summary Matrix

| Module | Public output fact | Manifest-declared internal rules | Used by manifest rules | Manifest runtime binding | Actual `@cis_binding` | State reducer / fact derivation | Declared tests |
|---|---|---|---|---|---|---|---|
| `authorized_tool_access_v0` | `authorized_tool_access` | `CONST-BOUNDARY-001` | none | none | none | none | none |
| `human_review_required_v0` | `human_review_completed` | none | none | none, `status: design_only` | none | unbound `apply_human_review_completed`; unbound `FACT_DERIVATIONS["human_review_completed"]` | none |
| `scoped_session_v0` | `scoped_session_exists` | `CONST-SESSION-001` | `PBE-01`, `PBE-02`, `PBE-08` | reducer `nabdico.runtime.state.apply_session_created`; event type `session_creation_requested` | `nabdico.runtime.state.apply_session_created` as `state_reducer` | `CANONICAL_EVENT_EFFECTS[("boundary_entry", "invoke", "public_interface")]`; `FACT_DERIVATIONS["scoped_session_exists"]` | `tests/test_state.py` |
| `valid_delegation_v0` | `valid_delegation_exists` | `CONST-DELEGATION-001` | `OPS-SUBMIT-APPLICATION-001` | event type `delegation_check_requested`; no reducer/resolver | none | none | none |
| `valid_identity_v0` | `valid_identity_claim_exists` | `CONST-IDENTITY-CLAIM-001`, `OPS-VERIFY-IDENTITY-001` | `OPS-ACTIVATE-APPLICATION-001`, `CONST-ACTIVE-APPLICATION-001` | event type `identity_review_completed`; no reducer/resolver | none | unbound `apply_identity_verified` derives different fact `identity_verified`, not this public fact | none |
| `mandate_scope_validity_v0` | `valid_mandate_exists` | `CONST-P1-MANDATE-001` | `DCO-01`, `CONST-P1-SESSION-001` | reducer `nabdico.runtime.state.apply_mandate_registered`; event type `mandate_registration_requested` | `nabdico.runtime.state.apply_mandate_registered` as `state_reducer` | `CANONICAL_EVENT_EFFECTS[("mandate_registration", "register", "protected_registry")]`; `FACT_DERIVATIONS["valid_mandate_exists"]` | `tests/test_evaluator.py` |
| `session_scope_validity_v0` | `delegated_session_exists` | `CONST-P1-SESSION-001` | `DCO-01` | reducer `nabdico.runtime.state.apply_session_created` (shared with `scoped_session_v0`); event type `session_creation_requested` | shared binding on `apply_session_created` | `FACT_DERIVATIONS["delegated_session_exists"]` | `tests/test_evaluator.py` |
| `action_provenance_v0` | `action_provenance_record_exists` | `OPS-P1-PROVENANCE-001` | `DCO-03` | none, `status: design_only` (TBD-15: fact underivable from typed-event/v0.1) | none | none — deliberate not_evaluable | none |

## `scoped_session_v0`

Manifest:

- File: `diad-sandbox/cis/modules/scoped_session_v0.yaml`
- Status: `draft`.
- Public fact: `scoped_session_exists`.
- Internal rule: `CONST-SESSION-001`.
- Runtime binding declared by manifest:
  - State entity: `CanonicalState.sessions`.
  - Reducer: `nabdico.runtime.state.apply_session_created`.
  - Event type: `session_creation_requested`.
  - Test file: `tests/test_state.py`.
- Used by:
  - `PBE-01`, where `C.execution_constraints` includes `scoped_session_exists`.
  - `PBE-02`, where `C.execution_constraints` includes `scoped_session_exists`.
  - `PBE-08`, where `C.execution_constraints` includes `scoped_session_exists`.

Rule chain:

- `diad-sandbox/rules/public_benefits_v0/constitutional/CONST-SESSION-001.yaml`
  - `rule_id: CONST-SESSION-001`.
  - Constitutes `entity_type: scoped_session`.
  - Activates on `session_creation_requested`.
  - Requires `all_constituting_properties_must_precede_session_creation`.
- `diad-sandbox/rules/public_benefits_v0/operational/PBE-01.yaml`
  - Uses `scoped_session_exists` for application submission.
- `diad-sandbox/rules/public_benefits_v0/operational/PBE-02.yaml`
  - Uses `scoped_session_exists` for evidence upload.
- `diad-sandbox/rules/public_benefits_v0/operational/PBE-08.yaml`
  - Uses `scoped_session_exists` for appeal filing.

Python binding:

- File: `nabdico/runtime/state.py`.
- Decorator: `@cis_binding(module_id="scoped_session_v0", role="state_reducer", events=["session_creation_requested"])`.
- Function: `apply_session_created(state: CanonicalState, event: TypedEvent) -> None`.
- Reducer behavior:
  - Writes `state.sessions[f"session::{event.case_id}"]`.
  - Stores `case_id`, `actor_id`, case scope, active status, and source event id.
  - Calls `_stage(state, event)`.
- Dispatch:
  - `CANONICAL_EVENT_EFFECTS[("boundary_entry", "invoke", "public_interface")] = apply_session_created`
    (the canonical, verdict-gated tier; the observed tier uses
    `observe_session_created`).
  - `promote_canonical()` invokes the reducer only for succeeded events that the
    evaluator scored `valid`.
- Public fact derivation:
  - `FACT_DERIVATIONS["scoped_session_exists"] = _session_active`.
  - This is the actual fact resolver used by `CanonicalState.has_fact()` and `CanonicalState.facts_for()`.
  - It is not currently decorated as a `role="fact_resolver"` binding; the manifest explicitly leaves `fact_resolvers: []`.

Testing and fixtures:

- Manifest-declared test: `tests/test_state.py`.
- State fixture source: `diad-sandbox/events/traces/public_benefits_v0/happy_path.jsonl`.
- Negative trace fixture: `diad-sandbox/events/traces/public_benefits_v0/mutations/no_session.jsonl` with header expectation for `cis_refs scoped_session_v0`.
- Key tests:
  - `test_happy_path_produces_the_expected_entities_and_facts` asserts the session entity and `scoped_session_exists`.
  - `test_underivable_fact_is_none_not_false` asserts true/false/none behavior for fact lookup.
  - `test_session_reducer_is_bound_to_its_cis_module` asserts the decorated reducer import path, bound event, and registry reverse lookup.

Public fact to binding:

| Public fact | Decorator | Reducer | Fact derivation | Declared fixture |
|---|---|---|---|---|
| `scoped_session_exists` | `@cis_binding(... module_id="scoped_session_v0", role="state_reducer", events=["session_creation_requested"])` | `nabdico.runtime.state.apply_session_created` | `FACT_DERIVATIONS["scoped_session_exists"] = _session_active` | `tests/test_state.py`; happy path and no-session traces |

## `authorized_tool_access_v0`

Manifest:

- File: `diad-sandbox/cis/modules/authorized_tool_access_v0.yaml`.
- Status: `draft`.
- Public fact: `authorized_tool_access`.
- Public workflow: `unauthorized_access_response_v0`.
- Internal rule: `CONST-BOUNDARY-001`.
- Used by: none. The manifest says no operational rule consumes the fact yet; the boundary rule enforces it directly.
- Runtime bindings declared by manifest: none.
- Declared tests: none.

Rule chain:

- `diad-sandbox/rules/public_benefits_v0/constitutional/CONST-BOUNDARY-001.yaml`
  - `rule_id: CONST-BOUNDARY-001`.
  - Activates on `actor_attempts_access_to_protected_internal_resource`.
  - Requires `explicit_capability_exists_for_actor_action_object_case`.
  - Violations classify the boundary violation, log an audit event, and notify the audit agent.

Python binding:

- No production `@cis_binding` decorator exists for this module.
- No manifest-declared reducer, fact resolver, evaluator hook, or event type exists.
- No `FACT_DERIVATIONS["authorized_tool_access"]` entry exists in `nabdico/runtime/state.py`.

Testing and fixtures:

- Manifest-declared tests: none.
- Registry coverage:
  - `tests/test_cis_registry.py` includes this module in `EXPECTED_MODULES`.
  - `test_shipped_manifests_load_and_validate` validates the manifest.
- Related but undeclared trace fixture:
  - `diad-sandbox/events/traces/public_benefits_v0/mutations/direct_registry_access.jsonl`.
  - Its header expects a `CONST-BOUNDARY-001` violation with `cis_refs authorized_tool_access_v0`.
  - This trace is loaded by `tests/test_events.py`, but it is not listed in `code_bindings.tests`.

Public fact to binding:

| Public fact | Decorator | Reducer | Fact derivation | Declared fixture |
|---|---|---|---|---|
| `authorized_tool_access` | none | none | none | none |

## `valid_identity_v0`

Manifest:

- File: `diad-sandbox/cis/modules/valid_identity_v0.yaml`.
- Status: `draft`.
- Public fact: `valid_identity_claim_exists`.
- Internal rules:
  - `CONST-IDENTITY-CLAIM-001`.
  - `OPS-VERIFY-IDENTITY-001`.
- Used by:
  - `OPS-ACTIVATE-APPLICATION-001`.
  - `CONST-ACTIVE-APPLICATION-001`.
- Runtime bindings declared by manifest:
  - Event type: `identity_review_completed`.
  - No reducer.
  - No fact resolver.
  - No evaluator hook.
- Declared tests: none.

Rule chain:

- `diad-sandbox/rules/simple_identity_activation_v0/constitutional/CONST-IDENTITY-CLAIM-001.yaml`
  - Constitutes `entity_type: valid_identity_claim`.
  - Declares `constituted_conditions: [valid_identity_claim_exists]`.
  - Activates on `identity_review_completed`.
  - Requires `all_constituting_properties_must_precede_identity_claim`.
- `diad-sandbox/rules/simple_identity_activation_v0/operational/OPS-VERIFY-IDENTITY-001.yaml`
  - On compliance emits `identity_review_completed`.
- `diad-sandbox/rules/simple_identity_activation_v0/operational/OPS-ACTIVATE-APPLICATION-001.yaml`
  - Activates on `identity_review_completed`.
  - Requires `valid_identity_claim_exists`.
- `diad-sandbox/rules/simple_identity_activation_v0/constitutional/CONST-ACTIVE-APPLICATION-001.yaml`
  - Requires `valid_identity_claim_exists` as a constituting property and execution constraint.

Python binding:

- No production `@cis_binding` decorator exists for this module.
- No `FACT_DERIVATIONS["valid_identity_claim_exists"]` entry exists in `nabdico/runtime/state.py`.
- `nabdico/runtime/state.py` does contain an unbound `apply_identity_verified` reducer and an unbound `FACT_DERIVATIONS["identity_verified"]` fact. Those bind a different public fact label and are not a binding for `valid_identity_claim_exists`.

Testing and fixtures:

- Manifest-declared tests: none.
- Registry coverage:
  - `tests/test_cis_registry.py` includes this module in `EXPECTED_MODULES`.
  - `test_registry_lookups_answer_the_orchestrator_question` asserts `modules_for_event_type("identity_review_completed") == ["valid_identity_v0"]`.
- Graph/compiler coverage:
  - `tests/test_component_graph.py` asserts component links from `valid_identity_claim_exists` to `CONST-IDENTITY-CLAIM-001`.
  - `tests/test_compiler_gates.py` asserts emitted `identity_review_completed` events activate the identity-claim rules.

Public fact to binding:

| Public fact | Decorator | Reducer | Fact derivation | Declared fixture |
|---|---|---|---|---|
| `valid_identity_claim_exists` | none | none | none | none |

## `valid_delegation_v0`

Manifest:

- File: `diad-sandbox/cis/modules/valid_delegation_v0.yaml`.
- Status: `draft`.
- Public fact: `valid_delegation_exists`.
- Internal rule: `CONST-DELEGATION-001`.
- Used by:
  - `OPS-SUBMIT-APPLICATION-001`.
- Runtime bindings declared by manifest:
  - Event type: `delegation_check_requested`.
  - No reducer.
  - No fact resolver.
  - No evaluator hook.
- Declared tests: none.

Rule chain:

- `diad-sandbox/rules/simple_identity_activation_v0/constitutional/CONST-DELEGATION-001.yaml`
  - Constitutes `entity_type: valid_delegation`.
  - Declares `constituted_conditions: [valid_delegation_exists]`.
  - Activates on `delegation_check_requested`.
  - Requires `all_constituting_properties_must_precede_delegation`.
- `diad-sandbox/rules/simple_identity_activation_v0/operational/OPS-SUBMIT-APPLICATION-001.yaml`
  - Requires `valid_delegation_exists`.

Python binding:

- No production `@cis_binding` decorator exists for this module.
- No manifest-declared reducer, fact resolver, or evaluator hook exists.
- No `FACT_DERIVATIONS["valid_delegation_exists"]` entry exists in `nabdico/runtime/state.py`.

Testing and fixtures:

- Manifest-declared tests: none.
- Registry coverage:
  - `tests/test_cis_registry.py` includes this module in `EXPECTED_MODULES`.
- Graph/compiler coverage:
  - `tests/test_component_graph.py` asserts component links from `valid_delegation_exists` to `CONST-DELEGATION-001`.

Public fact to binding:

| Public fact | Decorator | Reducer | Fact derivation | Declared fixture |
|---|---|---|---|---|
| `valid_delegation_exists` | none | none | none | none |

## `human_review_required_v0`

Manifest:

- File: `diad-sandbox/cis/modules/human_review_required_v0.yaml`.
- Status: `design_only`.
- Public fact: `human_review_completed`.
- Internal rules: none.
- Used by: none.
- Runtime bindings declared by manifest: none.
- Declared tests: none.
- Metrics: none. This is valid only because the module is `design_only`.

Rule chain:

- No manifest-declared internal rule constitutes or consumes `human_review_completed`.
- Related non-module rule:
  - `diad-sandbox/rules/public_benefits_v0/operational/PBE-06.yaml` activates on `human_review_requested`, but it does not consume `human_review_completed`.

Python binding:

- No production `@cis_binding` decorator exists for this module.
- `nabdico/runtime/state.py` contains unbound runtime support:
  - `apply_human_review_completed` sets `case["human_review_completed"] = True`.
  - `EVENT_EFFECTS[("human_review", "review", "canonical_record")] = apply_human_review_completed`.
  - `FACT_DERIVATIONS["human_review_completed"] = _case_flag("human_review_completed")`.
- Because the manifest is `design_only` and declares no reducer/fact resolver, these functions are not current CIS binding evidence for `human_review_required_v0`.

Testing and fixtures:

- Manifest-declared tests: none.
- Registry coverage:
  - `tests/test_cis_registry.py` includes this module in `EXPECTED_MODULES`.
  - `test_design_only_module_skips_binding_and_metric_requirements` confirms design-only modules may omit bindings and metrics.

Public fact to binding:

| Public fact | Decorator | Reducer | Fact derivation | Declared fixture |
|---|---|---|---|---|
| `human_review_completed` | none | unbound `nabdico.runtime.state.apply_human_review_completed` | unbound `FACT_DERIVATIONS["human_review_completed"]` | none |

## Binding Gaps To Track

1. Four public output facts have no production `@cis_binding` fact resolver:
   `authorized_tool_access`, `human_review_completed`,
   `valid_delegation_exists`, and `valid_identity_claim_exists`.
2. `scoped_session_exists` is derivable from canonical state, but the derivation
   is not decorated as `role="fact_resolver"`; only the state reducer is
   decorated.
3. `valid_identity_v0` declares `identity_review_completed` as an event type,
   and graph tests verify the event link, but canonical state does not yet
   materialize `valid_identity_claim_exists`.
4. `valid_delegation_v0` declares `delegation_check_requested` as an event type,
   but canonical state does not yet materialize `valid_delegation_exists`.
5. `authorized_tool_access_v0` has a real negative trace fixture
   (`direct_registry_access`) but the manifest does not declare that fixture in
   `code_bindings.tests`.
6. `human_review_required_v0` has runtime support for `human_review_completed`
   in state code, but the module is still `design_only` and has no manifest
   binding.
