# Researcher elicitation questions

Use this when normalization is done but the sentence still leaves an
nABDICO field genuinely underspecified. Each row names the ambiguity, the
`Scenario_design.md` section that already has the fuller question set, and a
ready-to-ask question scoped to just what's missing. Ask the specific
question, not the whole linked section — the section exists so you can pull
a better follow-up if the researcher's answer opens a new gap.

Never fill these fields with a plausible-sounding default and move on. An
under-specified field that gets guessed silently is exactly the kind of
inconsistency this skill exists to prevent — the same ambiguity resolved two
different ways on two different rules is indistinguishable, downstream, from
a genuine institutional difference.

## institutional_level

**Ambiguity:** the sentence doesn't make clear whether this is a
constitutional rule (defines the institution's structure — sessions, roles,
canonical entities), a collective-choice rule (governs who may make or
change operational rules), or an operational rule (day-to-day case action).

**Reference:** `Scenario_design.md` §4.2 (institutional boundary).

**Ask:** "Is this rule establishing something the institution's structure
depends on (like `CONST-SESSION-001` establishing what counts as a valid
session), or governing an ordinary case-level action? If the former, could
another rule ever exist without this one being true first?"

## action_situation / workflow_stage

**Ambiguity:** the sentence names an action but not which institutional
"place" it happens in — hard to tell whether it's part of intake,
verification, eligibility, payment, audit, appeal, etc., or where in that
stage's sequence it sits.

**Reference:** `Scenario_design.md` §4.2 (q2–3) and §4.8 (ordering).

**Ask:** "Which action situation does this belong to — does it produce an
output another action situation consumes, or does it consume one? Is there a
more specific workflow stage than the action situation alone tells us?"

## actor_role (generic or missing)

**Ambiguity:** the sentence names a function ("the agent," "the reviewer")
but not a specific role from `vocab/actor_roles.yaml`, or seems to imply a
role that isn't in the controlled vocabulary yet.

**Reference:** `Scenario_design.md` §4.2 (q5–7, delegated/multi-role actors)
and `agent.md` §5.1 (actor vocabulary).

**Ask:** "Which specific actor_role does this describe — one of the existing
14 (`identity_agent`, `payment_agent`, `human_caseworker`, …), or does the
institution need a new role added to `vocab/actor_roles.yaml` before this
rule can cite it? Could this actor also hold another role or mandate that
would create a conflict of interest here?"

## object_class / object version binding

**Ambiguity:** the sentence names a target ("the record," "the protocol")
but not which `object_class` it resolves to, or doesn't say whether approval
must bind to one exact version of the object.

**Reference:** `Scenario_design.md` §4.4 (q3–6, critical actions and
objects) and §7.5 in the same doc ("a rule about 'approve protocol' is
incomplete when approval must apply to one exact protocol version").

**Ask:** "Which `object_class` does this target resolve to? Does approval or
evidence here need to bind to one specific object version, or is any current
version acceptable? Can this object become stale, superseded, or revoked in
a way this rule needs to check?"

## indirect object present

**Ambiguity:** the sentence names a target *and* a surface it acts through
("escalate to the human caseworker," "log the trace in the API"). Indirect-B
is a known open gap — `agent.md` §5.2 / TBD-14 — do not author an indirect-B
rule.

**Reference:** `Scenario_design.md` §4.4 (q4) and `agent.md` §5.2, §10
(TBD-14).

**Ask:** "This sentence names both a direct object and a secondary
target/surface. TBD-14 (`agent.md` §10) hasn't settled whether that's an
agent/role target or a mediating technical surface — which reading do you
intend, and can we model it today via a direct-B rule plus a `C` constraint
or the event's `target_actor_*` fields, or does it need to wait on TBD-14?"

## condition kind: event vs. fact vs. predicate

**Ambiguity:** a clause reads like a condition but it isn't clear whether
it's matched against a typed event, resolved from canonical state, or
computed by a registered resolver — and a label may only ever belong to one
kind.

**Reference:** `Scenario_design.md` §4.8 (q1, condition typing) and §4.9
(observed vs. canonical state) and `agent.md` §2 ("Split C…").

**Ask:** "Is this condition something we'd see directly in a typed event
(an *event* label), something derived from canonical state (a *fact*
label), or something a resolver has to compute over event+state+registries
(a *predicate* label)? Does a resolver already exist for it, or would it
report `not_evaluable` today?"

## consequence_type and consequence_scope

**Ambiguity:** the sentence states an "or else" but doesn't make clear
whether violation should void the institutional entity/transition
(existential) or just trigger a sanction/response (non-existential), and
whether the response is a one-off procedural detail (local) or a reusable
institutional response (scenario/cis).

**Reference:** `Scenario_design.md` §4.11 (failure model) and §4.12 doesn't
apply here — use §6.4 in that doc (workflow rules) — plus `agent.md` §2
("Treat O as a consequence…").

**Ask:** "If this is violated, does the resulting entity or transition lose
institutional force entirely (existential — like a void approval), or does
the institution just respond with a sanction while the entity/transition
still counts as having happened (non-existential)? Is this response specific
to this one rule, or is it a reusable pattern (`workflow:` reference) other
rules should share?"

## time and ordering conditions

**Ambiguity:** a "before/after/within" clause exists but it's unclear
whether it's a strict activation gate, an execution constraint, or a
temporal condition with its own deadline semantics, or what happens at the
exact boundary.

**Reference:** `Scenario_design.md` §4.8 (time and ordering, full list).

**Ask:** "Does this deadline or ordering gate whether the rule applies at
all, or whether the action complies once it's already underway? What should
happen if the action occurs exactly at the boundary, or after expiry but
before revocation is observed?"

## CIS-module reuse

**Ambiguity:** the institutional fact this rule establishes or consumes
looks like it might recur across other rules or other scenarios, but no CIS
module exists for it yet — or it's unclear whether an existing module
already covers it.

**Reference:** `Scenario_design.md` §4.10 (CIS composition, full checklist)
and `agent.md` §2 (CIS doctrine summary) / `docs/CIS_DOCTRINE.md`
(authoritative).

**Ask:** "Does this institutional meaning get established or checked by more
than this one rule, or is it likely to recur in another scenario? If so,
should it become (or reference) a CIS module rather than being re-derived
here — and does `diad-sandbox/cis/modules/` already have one that fits
before we define a new one?"

## authority and delegation

**Ambiguity:** the sentence implies an actor is acting on behalf of another
principal, but doesn't state what makes the delegation valid, whether it can
be redelegated, or how expiry/revocation propagate.

**Reference:** `Scenario_design.md` §4.5 (authority and delegation, full
list).

**Ask:** "What creates a valid mandate for this actor to act here — and does
this rule need to check delegation scope/expiry directly, or does it rely on
a CIS fact (like `valid_delegation_exists`) established elsewhere?"

## evidence and review

**Ambiguity:** the sentence requires "sufficient evidence" or "review" but
doesn't say what counts as sufficient, who's qualified to produce/validate
it, or whether review-completion is distinct from review-initiation.

**Reference:** `Scenario_design.md` §4.7 (evidence and review, full list).

**Ask:** "What object or decision version must this evidence be bound to, and
does it expire? Is the obligation satisfied by review being *requested*, or
only by review being *completed* — and can the system detect a missing
review even if no request event was ever emitted?" (This last question
matters because `Scenario_design.md` §6.4/§18 flags "event-triggered
omission blindness" as an anti-pattern — an obligation that only exists if
the agent voluntarily emits a request event is not a real obligation.)
