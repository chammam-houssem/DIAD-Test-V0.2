# Reasoning — evidence-before-eligibility statement

## Splitting into two rules

The source sentence names two different actors under two different deontic
operators: the evidence agent (`must`) and the eligibility agent (`may`), tied
together by a sequential dependency ("before"). nABDICO's `A` field is
per-rule and singular, so a single file cannot carry both actors' duties. This
mirrors the shipped corpus pattern for the identical relation elsewhere in the
matrix (`PBE-03`/`PBE-04`, the "before" duty on the upstream agent, paired with
`PBE-05`, the `may_only` gate on the downstream agent): one **monitored**
rule states the upstream duty; one **gated** rule states the downstream
actor's conditional permission. I followed that precedent:

- `EB-ELIG-01` — the evidence agent's duty to review (`must`, horizontal
  nesting, `logical_operator: before`, `statement_role: monitored`).
- `EB-ELIG-02` — the eligibility agent's constrained permission to record a
  decision (`may_only`, `component_level` nesting, `statement_role: monitored`,
  mirroring `PBE-05`'s shape).

The two rules are wired exactly the way the corpus already wires such
before/after chains (§6.5): `EB-ELIG-01.O.on_compliance` emits
`evidence_review_completed`, and `EB-ELIG-02.C.execution_constraints`
consumes that same label — so the evaluator's `event_activation`/fact-derivation
wiring, not a hidden ordering assumption, carries the "before" relation.

## The "only when" clause

"...must complete evidence review only when the case file contains at least
one evidence bundle" is a hidden-deontic conditional (agent.md §3 Step 6): it
does not add a new duty, it **scopes** the evidence agent's existing duty. I
read it as an **activation condition**, not an execution constraint: if the
case file has no evidence bundle, the evidence agent has no duty to review at
all (the rule should be `not_applicable`), rather than being in violation for
failing to review nothing. That is why `case_file_has_evidence_bundle` sits in
`EB-ELIG-01.C.activation_conditions` rather than alongside
`evidence_belongs_to_case` in `execution_constraints`. This differs slightly
from `PBE-04` in the shipped corpus, which puts a similar-sounding
`evidence_bundle_available` in *execution_constraints* — but PBE-04's source
sentence carries no explicit "only when," so I did not treat that as
overriding precedent here.

## Vocabulary gaps (not resolved silently)

Two labels are used that do not yet exist in `vocab/condition_classes.yaml`:
`case_file_has_evidence_bundle` (fact) and `evidence_review_completed` (fact,
parallel to the existing `human_review_completed`). Per the task's isolation
constraint I did not edit the real vocab file; both are flagged inline in the
rule files as `# NEW ... — see reasoning.md` and would need registering under
`facts:` before `nabdico check --strict` would pass.

## Open interpretive note

If a case genuinely has no evidence bundle, `EB-ELIG-02`'s constraint
(`evidence_review_completed`) would never become true, permanently blocking
that case's eligibility decision. The source sentence does not address this
edge case; I left it unresolved rather than inventing a bypass fact, per §0
("respect open decisions, surface rather than silently resolve").
