---
name: nabdico-statement-translation
description: >
  Normalizes a natural-language institutional/system sentence into one
  canonical form BEFORE it is decomposed into nABDICO fields and written as a
  DIAD Sandbox rule YAML file. Use this whenever you are about to encode a
  rule for diad-sandbox, whenever a sentence could plausibly be phrased
  actively or passively, positively or negatively, flat or nested, or with a
  deontic hidden inside "unless / only after / before" — which in practice is
  almost every institutional sentence. Also trigger this when a source
  sentence under-specifies institutional_level, actor_role, object_class /
  object_version, condition kind (event / fact / predicate), consequence
  type/scope, or CIS-module reuse: this skill defines the questions to put to
  the researcher instead of silently guessing a default. Trigger even when the
  user does not say "nABDICO" or "normalize" — any request to "encode this
  rule," "add a policy," "turn this sentence into a rule file," or "write the
  YAML for X" belongs here first, before the file-writing step in agent.md.
---

# nABDICO Statement Translation

## The problem this skill solves

The same institutional fact can be written in many grammatically different
ways: active or passive voice, positive or negative framing, one compound
sentence or two linked rules, a deontic stated outright or smuggled inside
"unless / only after / before." All of these are legitimate English. None of
them should produce a different YAML encoding. If they do, two coders (or the
same coder on two different days) will file structurally different rules for
the same institutional fact — and that quietly breaks vocabulary consistency,
rule matching, and CIS module reuse (`agent.md` §2, "CIS is DIAD's method for
composing nABDICO statements into reusable institutional modules").

So before you run the encoding procedure, **normalize the sentence to one
canonical surface form**. Two people, or the same person twice, handed the
same institutional fact in different phrasings should arrive at the same
normalized sentence, and therefore the same rule file.

## Where this sits in the pipeline

`agent.md` §3 is the authoritative 12-step decomposition procedure and §5 is
the authoritative schema — this skill does not replace or restate either.
It inserts **one step** between them:

```
Step 1 (capture source)         — agent.md §3
Step 2 (classify statement type)— agent.md §3
──────────────────────────────────────────────────
  ↳ NORMALIZE (this skill)      — voice, polarity, hidden deontics,
                                   nesting granularity, field ordering
──────────────────────────────────────────────────
Steps 3–12 (A, I, B, D, C, O, n, tagging, runtime, self-check) — agent.md §3
Encode as YAML per agent.md §5, using vocab/*.yaml                — agent.md §5
```

Never invent a vocabulary class, YAML field, or schema shape here — this
skill only decides *which surface form of the sentence* you decompose, not
*what the schema looks like*. If normalization surfaces an open design
question, it is almost certainly one of the entries in `agent.md` §10 (most
often TBD-01/02/03 on `n`/`C` naming, or TBD-14 on indirect B) — point to the
ID, follow the current default, and do not re-decide it here.

## The normalization procedure

Read `references/normalization_rules.md` for the full procedure with
reasoning. In brief, apply these four passes in order to the source sentence
before touching the A/B/D/I/C/O decomposition:

1. **Canonicalize voice.** Rewrite to active voice with the accountable actor
   (the one bearing the duty/permission/prohibition) as the grammatical
   subject. A passive sentence hides A until you go looking for it; an active
   one puts it where step 3 of §3 expects it.
2. **Canonicalize polarity.** Prefer the form *"A may only I, B, when C"* or
   *"A must I, B, when C"* over a bare prohibition or a double negative. A
   prohibition stated as "must not X unless Y" and a permission stated as
   "may only X when Y" are the same institutional fact; pick one target form
   and always land there.
3. **Unbury hidden deontics.** "Only after," "unless," "before," and "as long
   as" are deontic operators wearing a conjunction's clothes. Pull the
   embedded condition out into an explicit C clause before you decompose —
   don't decode it while it's still tangled in the prose.
4. **Decide nesting granularity.** One compound sentence and two sentences
   linked by nesting can describe the same institutional fact. Use the
   decision rule in `references/normalization_rules.md` §4 to choose one rule
   with compound conditions vs. two rules joined by `n.nesting_type:
   vertical/horizontal` — and apply the same rule consistently, not
   whichever reads better that day.

Then write the normalized sentence itself into `source.source_text` verbatim
(never the original phrasing) so that any two coders who received
differently-worded source material converge on the same recorded text, and
add a `source.original_text` note only when the original wording carries
information the normalized form drops (rare — flag it if so).

`references/transformation_examples.md` gives worked before/after pairs for
each of the four passes, grounded in rules that already exist in
`diad-sandbox/rules/` (e.g. `PBE-07`'s "only after" phrasing, `CONST-BOUNDARY-001`'s
"may only" phrasing) so you can check your normalization against a real,
already-encoded target.

## When the sentence doesn't tell you enough

Normalization standardizes *phrasing*; it does not manufacture missing
*information*. If, after normalizing, you still can't confidently fill
`institutional_level`, `actor_role`, `object_class`/version binding, a
condition's kind (event vs. fact vs. predicate), `consequence_type`/`scope`,
or whether the fact recurs enough to deserve a CIS module — **stop and ask the
researcher**, using the targeted questions in
`references/researcher_questions.md`. That file maps each ambiguous field to
the matching subsection of `Scenario_design.md` §4 (e.g. delegation
ambiguity → §4.5, evidence ambiguity → §4.7, state ambiguity → §4.9) so the
question you ask is scoped to what actually needs deciding, not a generic
"can you clarify?"

Do not silently default an ambiguous field and do not silently resolve an
`agent.md` §10 open decision. Surface it, cite the section or TBD ID, and
follow the current default only after flagging it.

## Checklist before handing off to encoding

1. Sentence rewritten to active voice, accountable actor as subject.
2. Polarity canonicalized — one target form (affirmative duty/permission +
   explicit condition), not a prohibition/double-negative left as-is.
3. Any "unless / only after / before / as long as" clause converted into an
   explicit C condition; no deontic left implicit in a conjunction.
4. Nesting granularity decided by the rule in `normalization_rules.md` §4, not
   by which version happened to be easier to write first.
5. Normalized sentence recorded as `source.source_text`; original phrasing
   preserved only if it carries information the normalization drops.
6. Every field the sentence still leaves ambiguous has been raised with the
   researcher (`researcher_questions.md`), not guessed.
7. No vocabulary invented, no schema field invented, no `agent.md` §10 open
   decision silently resolved.
8. Ready to run `agent.md` §3 steps 3–12 and §5 encoding.
