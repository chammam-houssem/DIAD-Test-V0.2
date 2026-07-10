# Reasoning

## (a) Normalization

Source: "The audit trace may not be inspected by the audit agent unless a
valid oversight authorization exists for the case."

**Pass 1 (voice):** The sentence is passive with the object ("audit trace")
fronted and the accountable actor buried in a trailing "by X" clause. Per
`normalization_rules.md` §1 I rewrote with the audit agent as grammatical
subject: "The audit agent may not inspect the audit trace unless a valid
oversight authorization exists for the case."

**Pass 2 (polarity):** This is the "must-not-unless" shape `normalization_rules.md`
§2 addresses. Applying the distinguishing test — is there a state of the
world under which the action becomes acceptable? Yes: when a valid oversight
authorization exists. So this is a bounded permission, not an unconditional
prohibition, and lands on `may_only` rather than `must_not` (matching the
`PBE-07`/`CONST-BOUNDARY-001` precedent in `transformation_examples.md` §2,
not a fresh `must_not ... unless` idiom).

**Pass 3 (hidden deontic):** "Unless a valid oversight authorization exists"
is unburied into an explicit condition. It names a state fact to check
(does an authorization exist), not a sibling duty with its own independent
violation semantics, so it becomes an `execution_constraints` entry, not an
`n.logical_operator` ordering relationship.

**Pass 4 (nesting):** Only one condition gates one actor's one action on one
object — no independent institutional standing for the "unless" clause, no
workflow-pipeline stage implied. Kept as one flat rule with a single
execution constraint, per `normalization_rules.md` §4's "compound `C` on one
rule" case (matching `DOC-APPROVE-001`'s shape).

Normalized sentence written to `source.source_text`: "The audit agent may
only inspect the audit trace when a valid oversight authorization exists for
the case."

## (b) D.operator

`may_only` — chosen over `must_not`/`may_not` because an escape clause exists
(valid oversight authorization), and over plain `may` because the sentence's
intent is restrictive ("may not... unless"), not merely optional.

## (c) Vocabulary gaps flagged, not invented

- **I (action):** No `inspect` class exists in `vocab/action_classes.yaml`.
  Used the generic `read`, mirroring `CONST-BOUNDARY-001`'s use of `read` for
  boundary access to a protected object, rather than adding a new action
  class for a distinction that doesn't yet affect validity.
- **C.activation_conditions:** `audit_trace_inspection_requested` does not
  exist in `vocab/condition_classes.yaml`'s `events:` group — flagged, not
  silently added to the real vocab file.
- **C.execution_constraints:** `valid_oversight_authorization_exists_for_case`
  does not exist in the `facts:` group. It follows the shipped
  `valid_x_exists` naming pattern (cf. `valid_approval_exists_in_canonical_record`,
  `valid_delegation_exists`) but must be registered before `nabdico check
  --strict` would accept this rule.
- **CIS-module reuse (open question, not resolved here):** "oversight
  authorization" looks structurally like `valid_delegation_exists` — a fact
  likely to recur beyond this one rule. Whether it should become (or bind
  to) a CIS module is left to the researcher per `researcher_questions.md`,
  not decided in this pass.
