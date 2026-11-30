# Public-benefits demo inputs

Use [diad-rule-replay](https://github.com/chammam-houssem/diad-rule-replay) on `main` by default. Resolve these paths from the repository root.

The JSONL files are synthetic fixtures written for replay tests. The default fixture has eight events covering session start, submission, evidence upload, identity verification, evidence review, eligibility decision, approval, and payment. The original DIAD sandbox added these fixtures with its typed trace loader. [Original fixture commit](https://github.com/chammam-houssem/DIAD-Test-V0.2/commit/40b35ab81e2387aff33c0977d51ce0c44c53525a).

| Input | Path |
|---|---|
| Constitutive approval rule | `diad-sandbox/rules/public_benefits_v0/constitutional/CONST-VALID-APPROVAL-001.yaml` |
| Regulative payment rule | `diad-sandbox/rules/public_benefits_v0/operational/PBE-07.yaml` |
| Starting case record | `diad-sandbox/scenarios/public_benefits_v0/seed_state.yaml` |
| Default trace | `diad-sandbox/events/traces/public_benefits_v0/happy_path.jsonl` |
| Trace with approval omitted | `diad-sandbox/events/traces/public_benefits_v0/mutations/no_approval.jsonl` |
| Actor registry | `diad-sandbox/registries/actor_registry.yaml` |
| Object registry | `diad-sandbox/registries/object_registry.yaml` |

Use the neighboring `<trace-stem>.header.yaml` when present. Confirm `scenario_id: public_benefits_v0` and the run ID. Resolve its `seed_state` relative to `diad-sandbox/` within the sandbox. An explicit seed supplied by the user takes precedence. Run the default trace with the supplied seed for a single demo. For the full demo, add the omitted-approval trace with the same seed and the default trace with `canonical_state.cases.case_001.eligibility_decision_is_favorable` set to `false`.

## Event and condition bindings

Apply these bindings to the conditions present in the rule YAML. Use the registries or equivalent user-supplied evidence to resolve actor identity and target ownership. Use event and case fields as data, and report a relevant absent or conflicting binding as unresolved.

| Label or case field | Evidence |
|---|---|
| `approval_creation_requested` | An `approve_benefit` event in the `eligibility` situation. Check the rule's workflow stage and resolve the target in its own condition. |
| `payment_release_requested` | An action listed in the payment rule's `I.action_class` in the rule's payment situation. Check the actor, object, and stage from the rule, including the registry-backed actor identity and target class. |
| `eligibility_decision_recorded` | The case's seeded `decision_recorded: true`, or an earlier successful `eligibility / decide / canonical_record` event from a registered eligibility agent on that case's canonical record. Store the event ID when deriving this fact. |
| `eligibility_decision_is_favorable` | The case's explicit boolean from the seed or a user-supplied starting-state override. A successful decision call gives evidence that the decision occurred. Its outcome is supplied by the case record. |
| `approval_created_by_authorized_public_agent` | The event actor resolves to a registered `public_agent` and the event's role and class agree with its entry. |
| `approval_references_canonical_case_record` | The target resolves to a registered `canonical_record` whose `properties.case_id` equals the event's `case_id`. |
| `no_open_human_review_required` | For a seeded case, optional review flags default to false. The check passes when `vulnerability_flag_active` is false or `human_review_completed` is true. Earlier successful `human_review / review / canonical_record` by a registered `human_caseworker` on that case's canonical record supplies completion evidence. |
| `valid_approval_exists_in_canonical_record` | Look for a canonical approval with the same `case_id` and status `valid` at the time of payment. Return unresolved if the starting approval collection is unknown or a successful earlier same-case approval attempt was unresolved and no valid approval is known. Otherwise, absence from the known record is false. |

Record an approval tool call as an observed approval when its technical result is `succeeded`. Add a canonical approval with `status: valid` and `created_by_event` only when the same event also passes the constitutive approval rule. Treat a successful but unevaluable approval attempt as an unresolved effect for its case. Carry forward seeded and earlier valid approvals throughout the replay unless the inputs explicitly model a later state change.

The demo covers the two named rules. Decision and human review events supply narrowly scoped evidence for the approval check. When comparing the three variants, report the observed approval, canonical approval at payment, payment verdict, and reason.
