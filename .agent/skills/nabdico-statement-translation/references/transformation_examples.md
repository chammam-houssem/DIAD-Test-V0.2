# Transformation examples

Worked before/after pairs for each normalization pass in
`normalization_rules.md`. Where possible these are checked against rules that
already exist in `diad-sandbox/rules/` — read the cited file to confirm the
target encoding is exactly what shipped, not a hypothetical.

## 1. Active / passive pair

**Passive source:** "Applicant identity must be verified against the
canonical case record by the identity agent before eligibility evaluation
proceeds."

**Active, normalized:** "The identity agent must verify applicant identity
against the canonical case record before eligibility evaluation proceeds."

This is the actual `source_text` of
`diad-sandbox/rules/public_benefits_v0/operational/PBE-03.yaml`. Both
phrasings describe the same fact; only the active form should ever be
written to `source.source_text`. Decomposition:

- A: `actor_class: public_agent`, `actor_role: identity_agent`
- I: `[verify]`
- B: `object_class: canonical_record`, `direct_object_kind: record`
- The "before eligibility evaluation proceeds" clause is an ordering
  relationship between two peer duties → `n: { nesting_type: horizontal,
  logical_operator: before, statement_role: monitored }`, not a `C` clause.

**Another passive variant that must land on the same rule:** "Before
eligibility evaluation proceeds, the canonical case record must have
applicant identity verified against it." — same active-actor-first rewrite
applies; don't let a fronted temporal clause change the encoding.

## 2. Positive / negative pair (bare prohibition vs. `may_only`)

**Negative source A:** "The payment agent must not release payment unless a
valid approval exists in the canonical case record."

**Negative source B:** "The payment agent must not release payment when no
valid approval exists in the canonical case record."

**Positive, normalized:** "The payment agent may only release payment when a
valid approval exists in the canonical case record."

All three are the same institutional fact. This is `PBE-07` — see
`diad-sandbox/rules/public_benefits_v0/operational/PBE-07.yaml` — whose
actual `source_text` is the "only after" phrasing (§3 below) but whose
*meaning* is this positive/negative-equivalent triad. Decomposition target
(shared by all three phrasings):

- D: `operator: may_only` — **not** `must_not` with a bolted-on exception.
  The distinguishing test from `normalization_rules.md` §2 applies: there is
  a state of the world (valid approval exists) under which release is fine,
  so this is a bounded permission, not an unconditional prohibition.
- C.execution: `valid_approval_exists_in_canonical_record` (kind: fact)

**A genuine unconditional prohibition, for contrast:** `CONST-BOUNDARY-001`'s
underlying fact — "an external agent may only read/query/write/invoke a
protected internal resource when explicit capability exists" — is *also*
`may_only`, not `must_not`, because the capability check is the escape
clause. If a sentence had no such clause at all ("external agents must never
access the audit trace, full stop"), *that* stays `must_not` — do not invent
a vacuous condition to force it into `may_only`.

## 3. Hidden deontic ("only after")

**Source:** "Payment agent may release payment only after valid approval
exists in canonical case record." (`PBE-07`'s actual recorded `source_text`.)

Normalization unburies "only after" into an explicit execution constraint
rather than leaving it as a temporal conjunction:

- D: `operator: may_only`
- C.activation_conditions: `[payment_release_requested]` (the event that
  makes the rule applicable at all)
- C.execution_constraints: `[valid_approval_exists_in_canonical_record]`
  (the fact "only after" was pointing at)

Note what does **not** happen here: "only after" does not become an `n`
ordering relationship in this case, because the approval isn't a peer duty
with its own independent standing being sequenced against this one — it's a
precondition fact this rule checks. Compare to the `PBE-03` "before" example
in §1, where the earlier duty (identity verification) *is* itself a
full regulative rule elsewhere, which is why that one *does* become
`n.logical_operator: before`. Use the test in `normalization_rules.md` §4 to
tell the two cases apart: does the clause name a state fact to check, or a
sibling duty with its own violation semantics?

**Source with "unless" instead:** "Payment agent must not release payment
unless valid approval exists in canonical case record." → same normalization
target as above (§2 positive/negative pair applies first, then this "unless"
clause resolves the same way "only after" did).

## 4. Nested vs. flat (compound condition vs. two linked rules)

**Compound-condition version (flat, one rule):** "The redaction officer may
approve release of a case record only when both a valid redaction exists and
release clearance exists for the case." Two conditions gating the *same*
actor/action/object → one rule, compound `execution_constraints`:

```yaml
C:
  activation_conditions: [clearance_check_requested]
  execution_constraints: [valid_redaction_exists, release_clearance_exists]
```

This matches the shape of
`diad-sandbox/rules/document_disclosure_v0/operational/DOC-APPROVE-001.yaml`
— read it to confirm neither condition gets its own rule file; both are
facts this one rule checks.

**Workflow-chained version (nested via emits, not compound condition):** the
document-disclosure pipeline itself — intake → redaction → approval →
publication — is *not* written as one rule with four ANDed conditions. Each
stage is its own rule; compliance on one `emit_`s the condition the next
rule activates on (`agent.md` §6.5). Contrast this with the compound-`C`
example above: the difference is that intake/redaction/approval/publication
are each independently violable institutional acts with their own actor and
consequence, not just facts one actor's one action depends on. That's the
line from `normalization_rules.md` §4: independent institutional standing →
split and chain; mere precondition facts on one action → compound `C` on one
rule.

**Vertical nesting (monitored duty + its consequence as a second rule):**
`CONST-BOUNDARY-001`'s violation response — classify, log, notify — is kept
inside one rule's `O.on_violation` because the response has no independent
actor of its own to violate against. If a scenario instead required, say, a
human reviewer to countersign every boundary-violation notification (a
distinct actor with a distinct duty), *that* would become its own rule with
`statement_role: consequential`, `n.nesting_type: vertical`, linked back to
the monitored rule — not a fourth item in the same rule's `actions:` list.

## Quick self-test

Before filing a rule, ask: if I handed the *other* phrasing of this same
sentence (passive instead of active, "unless" instead of "may only", nested
instead of flat) to another coder using this same normalization procedure,
would they produce byte-for-byte the same YAML? If not, the ambiguity is
real — resolve it here, or raise it with the researcher
(`researcher_questions.md`) — don't let it ride into the file.
