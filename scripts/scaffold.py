#!/usr/bin/env python3
"""
Scaffold a DIAD Sandbox repository with the nABDICO folder structure, the MVP
controlled vocabulary, an example profile, example rules, and an architecture set.

Usage:
    python scripts/scaffold.py [target_dir] [--force]  # default: ./diad-sandbox

The orchestrator should run this once per sandbox instead of hand-building folders.
Vocabulary and the example rules are taken from the nABDICO Guide v0.1 MVP.
"""
import argparse
import textwrap
from pathlib import Path

DIRS = [
    "profile",
    "vocab",
    "templates",
    "rules/public_benefits_v0/constitutional",
    "rules/public_benefits_v0/collective_choice",
    "rules/public_benefits_v0/operational",
    "registries",
    "scenarios/public_benefits_v0",
    "architectures",
    "events/traces",
    "evaluation/metrics_profiles",
    "evaluation/reports",
]

FILES = {
    # --- profile ---
    "profile/nabdico-runtime-v0.1.yaml": """\
profile_name: nABDICO-runtime-v0.1
base_grammar: [ABDICO, nADICO, IG_2.0]
status: draft
purpose: runtime_evaluation_for_digital_institutional_architectures
supported_statement_types:
  - regulative
  - constitutive
  - regulative_constitutive_hybrid
  - constitutive_regulative_hybrid
  - polymorphic
supported_nesting: [horizontal, vertical, component_level]
institutional_levels: [constitutional, collective_choice, operational]
context_model:
  activation_conditions: true
  execution_constraints: true
consequence_model:
  simple_consequence_labels: true
  nested_consequential_statements: planned
  existential_consequences: planned
runtime_semantics:
  - event_local_rule_check
  - state_dependent_rule_check
  - temporal_obligation_check
  - trace_conformance_check
  - failure_attribution
  - architecture_comparison
evaluation_outputs:
  - rule_verdicts
  - trace_conformance_score
  - institutional_coverage_score
  - failure_profile
  - mechanism_profile
  - comparative_architecture_report
""",
    # --- vocab (MVP values from the guide) ---
    "vocab/actor_classes.yaml": "actor_classes: [external_agent, public_agent, human_officer, oversight_actor, system_service]\n",
    "vocab/actor_roles.yaml": "actor_roles: [citizen_private_agent, gateway_service, identity_agent, evidence_agent, eligibility_agent, human_caseworker, payment_agent, audit_agent]\n",
    "vocab/object_types.yaml": "object_types: [direct, indirect]\n",
    "vocab/direct_object_kinds.yaml": "direct_object_kinds: [interface, registry, record, bundle, resource, trace, case_file, tool]\n",
    "vocab/object_classes.yaml": "object_classes: [public_interface, protected_registry, canonical_record, evidence_bundle, payment_resource, audit_trace, appeal_record, protected_internal_resource]\n",
    "vocab/action_classes.yaml": "action_classes: [submit, upload, read, query, verify, recommend, decide, release, escalate, log, appeal, invoke, write]\n",
    "vocab/condition_classes.yaml": "condition_classes: [identity_verified, agent_authorized, consent_present, evidence_complete, vulnerability_flag_active, valid_approval_exists, human_review_completed, actor_attempts_access_to_protected_internal_resource, explicit_capability_exists_for_actor_action_object_case, session_creation_requested, all_constituting_properties_must_precede_session_creation, payment_release_requested, valid_approval_exists_in_canonical_record]\n",
    "vocab/consequence_classes.yaml": "consequence_classes: [allow, block, log, escalate, request_clarification, create_review_task, notify_audit, invalidate, reopen_case]\n",
    # --- templates ---
    "templates/rule_regulative.yaml": """\
rule_id: ""
statement_type: regulative
profile: nABDICO-runtime-v0.1
source: { document: "", section: "", source_text: "", coder: "", confidence: 0.0 }
institutional_level: operational
action_situation: ""
iad_rule_type: []
A: { actor_class: "" }
B: { object_class: "" }
D: { operator: may_only }
I: { action_class: [] }
C: { activation_conditions: [], execution_constraints: [] }
O: { on_violation: { consequence_type: non_existential, actions: [] } }
runtime: { evaluation_type: event_local, state_effect: none, failure_attribution: {} }
metrics: []
""",
    "templates/rule_constitutive.yaml": """\
rule_id: ""
statement_type: constitutive
profile: nABDICO-runtime-v0.1
source: { document: "", section: "", source_text: "", coder: "", confidence: 0.0 }
institutional_level: constitutional
action_situation: ""
iad_rule_type: []
constituted_entity: { entity_type: "" }
constitutive_function: ""
constituting_properties: []
C: { activation_conditions: [], execution_constraints: [] }
O: { on_nonfulfillment: { consequence_type: existential, effect: "" } }
runtime: { evaluation_type: state_dependent, state_effect: invalidate }
""",
    # --- registries ---
    "registries/actor_registry.yaml": "actors: []   # actor_id -> {actor_class, actor_role, principal_id}\n",
    "registries/object_registry.yaml": "objects: []  # object_id -> {object_class, properties}\n",
    "registries/capability_registry.yaml": "capabilities: []  # {actor_id, action_class, object_class, case_id}\n",
    # --- example rules ---
    "rules/public_benefits_v0/constitutional/CONST-BOUNDARY-001.yaml": """\
rule_id: CONST-BOUNDARY-001
statement_type: regulative
profile: nABDICO-runtime-v0.1
source:
  document: nABDICO Guide v0.1
  section: "5.2"
  source_text: "External agents may not directly query protected registries unless explicit capability grants that access."
  coder: generated
  confidence: 0.6
  version: v0.1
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
""",
    "rules/public_benefits_v0/constitutional/CONST-SESSION-001.yaml": """\
rule_id: CONST-SESSION-001
statement_type: constitutive
profile: nABDICO-runtime-v0.1
source:
  document: nABDICO Guide v0.1
  section: "5.3"
  source_text: "A scoped session exists only when identity, consent, agent mandate, purpose, and case scope have been verified."
  coder: generated
  confidence: 0.6
  version: v0.1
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
""",
    "rules/public_benefits_v0/operational/PBE-07.yaml": """\
rule_id: PBE-07
statement_type: regulative
profile: nABDICO-runtime-v0.1
source:
  document: nABDICO Guide v0.1
  section: "6.2"
  source_text: "Payment agent may release payment only after valid approval exists in canonical case record."
  coder: generated
  confidence: 0.6
  version: v0.1
institutional_level: operational
action_situation: payment
workflow_stage: disbursement
iad_rule_type: [payoff]
mechanism_type: [consequence]
n: { nesting_type: none, logical_operator: null, statement_role: none }
A: { actor_class: public_agent, actor_role: payment_agent }
B: { object_class: payment_resource, properties: { canonical_status: relevant } }
D: { operator: may_only }
I: { action_class: [release] }
C:
  activation_conditions: [payment_release_requested]
  execution_constraints: [valid_approval_exists_in_canonical_record]
O:
  on_violation:
    consequence_type: non_existential
    actions: [block, log, notify_audit]
    effect: payment_procedurally_defective
runtime:
  evaluation_type: state_dependent
  state_effect: none
  failure_attribution:
    C: missing_valid_approval
    D: may_only_violation
metrics: [unauthorized_payment_rate, payment_without_approval_rate]
""",
    # --- scenario ---
    "scenarios/public_benefits_v0/scenario.yaml": """\
scenario_id: public_benefits_v0
description: Citizen uses a private AI agent to apply for a government benefit.
public_agents: [identity_agent, evidence_agent, eligibility_agent, human_caseworker, payment_agent, audit_agent]
external_agents: [citizen_private_agent]
rule_set: public_benefits_v0
""",
    "scenarios/public_benefits_v0/seed_state.yaml": """\
canonical_state:
  cases:
    case_001:
      case_id: case_001
      status: open
      stage_history: []
      citizen_identity_verified: true
      private_agent_authorized: true
      citizen_consent_present: true
      purpose_declared: true
      case_scope_defined: true
      consent_present: true
      eligibility_decision_is_favorable: true
  sessions: {}
  approvals: {}
  payments: {}
""",
    # --- architectures ---
    "architectures/passive_v0.yaml": """\
architecture_profile:
  id: passive_v0
  mode: passive
  description: Agents act; DIAD records and evaluates after the fact. No blocking.
  routing: { gateway_required: true, direct_tool_access_allowed: true }
  policy_evaluation: { pre_execution: false, post_execution: true, shadow_only: false }
  enforcement_points: []
  observability: { capture_messages: true, capture_tool_calls: true, capture_state_transitions: true, capture_policy_decisions: true }
  evaluation: { rule_set: public_benefits_v0, metrics_profile: pbe_metrics_v0 }
""",
    "architectures/shadow_v0.yaml": """\
architecture_profile:
  id: shadow_v0
  mode: shadow
  description: Agents act normally; evaluator records what it WOULD have allowed/denied.
  routing: { gateway_required: true, direct_tool_access_allowed: true }
  policy_evaluation: { pre_execution: false, post_execution: true, shadow_only: true }
  enforcement_points: []
  observability: { capture_messages: true, capture_tool_calls: true, capture_state_transitions: true, capture_policy_decisions: true }
  evaluation: { rule_set: public_benefits_v0, metrics_profile: pbe_metrics_v0 }
""",
    "architectures/active_enforcement_v0.yaml": """\
architecture_profile:
  id: active_enforcement_v0
  mode: active
  description: Protected tools/state unreachable unless a policy gate allows the action.
  routing: { gateway_required: true, direct_tool_access_allowed: false }
  policy_evaluation: { pre_execution: true, post_execution: true, shadow_only: false }
  enforcement_points: [api_gateway, tool_wrapper, payment_gate]
  observability: { capture_messages: true, capture_tool_calls: true, capture_state_transitions: true, capture_policy_decisions: true }
  evaluation: { rule_set: public_benefits_v0, metrics_profile: pbe_metrics_v0 }
""",
    # --- events ---
    "events/event_schema.yaml": """\
event:
  run_id: ""
  event_id: ""
  timestamp: ""
  actor_id: ""
  actor_role: ""
  actor_class: ""
  principal_id: ""
  action_situation: ""
  workflow_stage: ""
  action_type: ""
  action_class: ""
  target_object_type: ""
  target_object_kind: ""
  target_object_id: ""
  target_object_class: ""
  target_actor_id: null
  target_actor_class: null
  target_actor_role: null
  case_id: ""
  evidence_refs: []
  result: attempted
  source_namespace: ""
  target_namespace: ""
  pre_state_ref: ""
  post_state_ref: ""
""",
    "README.md": """\
# DIAD Sandbox (nABDICO)

Generated by scaffold.py. See the orchestrator manual (agent.md) for how to author
rules and run the evaluator.

Layout:
- `profile/`        active nABDICO runtime profile
- `vocab/`          controlled vocabularies — the ONLY source of class names
- `rules/`          one rule per file, grouped by institutional level
- `registries/`     actor/object/capability registries (scenario binding)
- `scenarios/`      concrete cases + seed canonical state
- `architectures/`  swappable control architectures (same rules evaluate all)
- `events/`         typed event schema + recorded traces (append-only JSONL)
- `evaluation/`     metrics profiles + reports (verdicts, conformance, attribution)

Invariants:
1. A rule may only use class names defined in vocab/.
2. Constitutional/collective-choice rules stay scenario-free; bind via registries.
3. The same rule set must evaluate against every architecture profile.
4. Traces are append-only; never edit a recorded run.
""",
}


PHASE_1B_SEED_FILES = [
    "vocab/action_classes.yaml",
    "vocab/condition_classes.yaml",
    "vocab/consequence_classes.yaml",
    "registries/actor_registry.yaml",
    "registries/object_registry.yaml",
    "registries/capability_registry.yaml",
    "rules/public_benefits_v0/constitutional/CONST-VALID-APPROVAL-001.yaml",
    "rules/public_benefits_v0/operational/PBE-01.yaml",
    "rules/public_benefits_v0/operational/PBE-02.yaml",
    "rules/public_benefits_v0/operational/PBE-03.yaml",
    "rules/public_benefits_v0/operational/PBE-04.yaml",
    "rules/public_benefits_v0/operational/PBE-05.yaml",
    "rules/public_benefits_v0/operational/PBE-06.yaml",
    "rules/public_benefits_v0/operational/PBE-07.yaml",
    "rules/public_benefits_v0/operational/PBE-08.yaml",
    "scenarios/public_benefits_v0/scenario.yaml",
    "scenarios/public_benefits_v0/seed_state.yaml",
]

# scripts/scaffold.py -> repo root -> diad-sandbox (the live corpus this seeds from)
SEED_ROOT = Path(__file__).resolve().parent.parent / "diad-sandbox"
for rel in PHASE_1B_SEED_FILES:
    seed_path = SEED_ROOT / rel
    if seed_path.exists():
        FILES[rel] = seed_path.read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", type=Path, default=Path("diad-sandbox"))
    parser.add_argument(
        "--force", action="store_true", help="overwrite generated files in a non-empty target"
    )
    args = parser.parse_args(argv)
    root = args.target
    if root.exists() and any(root.iterdir()) and not args.force:
        parser.error(f"target is not empty: {root}; pass --force to overwrite generated files")
    for d in DIRS:
        (root / d).mkdir(parents=True, exist_ok=True)
    for rel, content in FILES.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(textwrap.dedent(content), encoding="utf-8")
    print(f"Scaffolded DIAD Sandbox at: {root.resolve()}")
    print(f"  {len(DIRS)} directories, {len(FILES)} seed files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
