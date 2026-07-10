# Normalization rules (full procedure)

This is the detailed version of the four passes summarized in `SKILL.md`.
Apply them in order, on the sentence, before you start filling A/B/D/I/C/O.
Each pass explains *why* the rule exists — use the reasoning to handle cases
this document doesn't literally cover, rather than treating the examples as
an exhaustive list.

## 1. Canonicalize voice → active, actor-first

**Target form:** `<actor> <deontic> <action> <object> [under <condition>]`

Passive constructions ("identity must be verified by the identity agent",
"payment shall not be released unless approval exists") are common in policy
prose because institutional writing likes to foreground the object of
concern. But `agent.md` §3 step 3 asks "who is expected to act or refrain?"
first — if the actor is buried in a trailing "by X" clause, it's easy to
under-resolve `actor_class`/`actor_role`, or to resolve it inconsistently
across rules that describe the same duty.

**Procedure:**
- Find the logical subject of the obligation/permission/prohibition — the
  party who would be in violation if it fails — even if grammatically it's
  the object of a passive verb.
- Rewrite with that party as the grammatical subject and the deontic verb
  active: "X must be verified by the identity agent" → "the identity agent
  must verify X."
- If the sentence never names an actor at all ("identity must be verified
  before eligibility proceeds"), do not guess a plausible-sounding actor.
  This is an actor-ambiguous sentence — raise it per `researcher_questions.md`
  rather than silently picking whichever actor_role seems likely.

**Non-goal:** this pass never changes what the sentence asserts, only its
grammatical shape. If active-voice rewriting would change the meaning
(e.g. the passive form is deliberately actor-agnostic — "identity must be
verified, by whichever agent holds the case" — genuinely different from
"the identity agent must verify identity"), that's a signal the actor
resolution is itself ambiguous, not a normalization step to push through.

## 2. Canonicalize polarity → affirmative operator + explicit condition

**Target form:** prefer `A may only I B when C` / `A must I B when C` over
`A must not I B unless C` or `A must not I B when not-C`.

These are logically equivalent, but a corpus mixing "must-not-unless" and
"may-only-when" phrasings for the same kind of fact makes it harder to see at
a glance that two rules share a shape, and doubles the number of
condition-negation bugs a coder can introduce (forgetting to flip a `not`).
`agent.md` §5 encodes `D.operator` as one of
`may | must | may_not | must_not | may_only | shall`, and the shipped corpus's
own worked example (`PBE-07`, `CONST-BOUNDARY-001`) already lands on
`may_only` for exactly this "prohibited-except-when" shape — normalize
toward that existing pattern rather than introducing a fresh
`must_not ... unless` idiom.

**Procedure:**
- If the sentence is "A must not I B unless C" or "A must not I B when
  not-C," rewrite as "A may only I B when C." Move the negation out of the
  deontic and into nothing — `may_only` already carries the restriction, so C
  is stated positively.
- If the sentence is a genuine, unconditional prohibition with no escape
  clause ("A must not I B," full stop — no "unless"), leave it as
  `must_not`. Do not manufacture a vacuous condition just to force the
  `may_only` shape. The distinguishing test: is there any state of the world
  under which the action becomes acceptable? If yes, it's `may_only` +
  condition. If no, it's `must_not`.
- If the sentence is stated as a permission with a condition ("A may I B
  when C"), that's already the target shape for a permission — no rewrite
  needed. Reserve `may_only` for the "otherwise prohibited" reading
  specifically; use plain `may` when the action is simply optional and C
  narrows when it's on offer, not when it's forbidden otherwise.

## 3. Unbury hidden deontics

**Trigger words:** "unless," "only after," "only when," "before," "as long
as," "provided that," "except when."

These conjunctions frequently *are* the C clause, and sometimes carry a
second, implicit deontic on top of the main one (a "before" clause often
smuggles in an ordering obligation: not just "eligibility must follow
identity verification" but "identity verification must occur before
eligibility, full stop"). `agent.md` §3 step 6 flags exactly this: "hidden
deontics ('only after', 'unless', 'before' often encode prohibition +
condition)."

**Procedure:**
- Extract the clause following the trigger word as a standalone condition
  sentence. Ask: is this an `activation_conditions` entry (decides whether the
  rule applies at all) or an `execution_constraints` entry (decides
  compliance once the rule is already active)? `agent.md` §3 step 7 draws
  this line; get it right here so step 7 doesn't have to re-derive it from
  the original tangled prose.
- "Only after X" and "before Y" usually resolve to an `execution_constraints`
  fact/predicate check (something must already hold), *and* often an
  implied `n.logical_operator: before` if the ordering itself is normative
  (see `PBE-03`: "must verify … before eligibility evaluation proceeds" →
  `n: { nesting_type: horizontal, logical_operator: before, ... }`). If the
  ordering matters institutionally (not just causally), record it in `n`, not
  only in C.
- "Unless X" and "except when X" resolve to the same execution constraint,
  restated positively per pass 2, so it's stated once, not as a condition on
  the condition.
- Once extracted, register the condition label in the correct kind group
  (`facts:` / `predicates:` / `events:` in `vocab/condition_classes.yaml`) —
  or confirm it already exists there — before using it. This is `agent.md`
  §5.1's rule ("vocabulary is law"), not a new rule from this skill.

## 4. Decide nesting granularity

**The question:** should this institutional fact be one rule with a compound
condition, or two rules linked by `n.nesting_type: vertical` (a monitored
duty + its consequence, per `agent.md` §6.4) or `horizontal` (an ordering
relationship between peer duties, per `PBE-03`)?

Both encodings can describe the same underlying fact, so pick by what's
actually true of the institution, not by which is shorter to write:

- **Split into two rules (vertical nesting)** when the "then" part is itself
  a distinct institutional statement with its own actor, action, or object —
  something that could be violated independently, needs its own
  `failure_attribution`, or is itself the object of a different rule's `C`.
  Escalation chains, sanction chains, and audit chains are the canonical
  case (`agent.md` §6.4).
- **Split into two rules (horizontal nesting)** when the sentence asserts an
  *ordering* between two otherwise-independent duties (X before Y), and each
  side already stands as its own regulative statement someone could look up
  on its own (`PBE-03`'s "before eligibility evaluation proceeds").
- **Keep as one rule with a compound `C`** when the "and/unless/when" clauses
  are all just conditions gating the *same* actor's *same* action on the
  *same* object — nothing in the clause has independent institutional
  standing of its own. Most hidden-deontic sentences from pass 3 land here:
  the extracted condition is a fact/predicate feeding one rule's
  `execution_constraints`, not a second rule.
- **Chain via `O.on_compliance` emits** (workflow nesting, distinct from
  authored `n` nesting — see `agent.md` §2's three kinds of "nesting") when
  the sentence describes a *pipeline stage* rather than a condition or a
  consequence: "once X is approved, Y may proceed" is usually an
  `emit_<condition>` from the first rule consumed as an
  `activation_conditions` entry on the second, not a `logical_operator`
  relationship on one rule (`agent.md` §6.5).

If two people would reasonably disagree on which of these four shapes a
sentence calls for, that's not a normalization failure to force through — it
means the institutional fact itself doesn't yet have independent standing
established (does the consequence get referenced elsewhere? does the
ordering get checked elsewhere?). Ask the researcher (see
`researcher_questions.md`, CIS-module-reuse row) rather than guessing.

## Applying all four passes together

Order matters: do voice (1) before polarity (2) — you need the actor in
subject position before you can cleanly read whether the deontic is
affirmative or negative. Do polarity (2) before unburying hidden deontics
(3) — deciding the target polarity tells you whether the extracted clause
should be worded as "when C" or is already fine as stated. Decide nesting
(4) last, once you know how many independent conditions and consequences the
now-canonicalized sentence actually contains.

The output of all four passes is a single normalized sentence (or, if nesting
splits it, a small number of normalized sentences) in the form:

```
<actor role from vocab> <must|may|may_only|must_not> <action(s) from vocab> <object from vocab>
[before <ordering condition>] [when <execution condition>]
```

That normalized sentence is what goes into `source.source_text`, and it's
what makes `agent.md` §3 steps 3–12 mechanical rather than a fresh
interpretive exercise every time.
