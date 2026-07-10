# Reasoning — eval-2-evidence-before-eligibility (with_skill)

## (a) Nesting granularity: one rule, not two

The sentence has two clauses: an ordering ("before the eligibility agent may
record an eligibility decision") and a condition ("only when the case file
contains at least one evidence bundle"). Applying `normalization_rules.md`
§4's test: the ordering clause names a peer action (eligibility-decision
recording) but the sentence asserts **no independent deontic** for the
eligibility agent here — it only names the milestone the evidence agent's
duty precedes. That fails the horizontal-split test ("each side already
stands as its own regulative statement... with independent violation
semantics" being asserted *in this sentence*). This is exactly the shape
already shipped as `PBE-03`/`PBE-04`/`PBE-06`: a single "monitored" rule
carries `n: { nesting_type: horizontal, logical_operator: before,
statement_role: monitored }`, and the peer action is left to whatever rule
elsewhere governs the eligibility agent's own recording duty. I did not
author a second file for the eligibility-agent side. The "only when" clause
gates the *same* actor/action (evidence agent, evidence review) with a fact
check, so per §4's compound-condition test it folds into this one rule's `C`
rather than becoming a third rule.

## (b) Resolving "only when"

Per pass 3 (hidden deontics), "only when" is grouped with "unless"/"except
when" and resolves to an execution constraint stated positively — not a
second activation event. I kept `activation_conditions: [evidence_review_requested]`
as the implied default event (matching the corpus convention used by
`PBE-03/04/06`, none of which state an explicit trigger event in their source
sentence either), and placed "the case file contains at least one evidence
bundle" as `execution_constraints: [evidence_bundle_available]` — reusing the
existing predicate label rather than inventing
`case_file_contains_evidence_bundle`, since it names the same institutional
fact (usable evidence present in the case file).

## (c) Vocabulary gaps

None invented. `evidence_agent`, `eligibility_agent` (named only as the
ordering referent, not encoded as its own rule), `evidence_bundle`,
`review`, `evidence_review_requested`, and `evidence_bundle_available` all
already exist in `diad-sandbox/vocab/*.yaml`. One assumption flagged rather
than invented: the source sentence states no consequence at all, so
`O.on_violation` (actions, effect) was carried by analogy from `PBE-04`'s
existing evidence-review pattern, not derived from this sentence. Per
`researcher_questions.md` ("consequence_type and consequence_scope"), this
should be confirmed with the researcher before treating it as authoritative
for this specific institutional fact.
