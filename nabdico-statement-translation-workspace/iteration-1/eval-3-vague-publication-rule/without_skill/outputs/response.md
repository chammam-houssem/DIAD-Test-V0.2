Thanks for sending this one over — I don't think I can turn it into a finished rule file yet. Before I encode anything I have to run it through the nABDICO decomposition (agent.md §3), and this sentence stalls at almost every step. Rather than guess and hand you something that looks encoded but isn't actually checkable against traces, let me show you where it breaks down and ask for the missing pieces.

**1. No provenance.** agent.md is explicit: "Every rule traces back to a source sentence, document, coder, and confidence. Rules without provenance are drafts, not rules." I don't have a document/section this sentence comes from. Is this from an actual policy doc (and if so, which one / what section), or is it a paraphrase you want me to draft and mark `coder: llm_assisted` with a source of "researcher request, undated"?

**2. "The system" is not an actor.** `A` needs an `actor_class` from `vocab/actor_classes.yaml` (`external_agent`, `public_agent`, `human_officer`, `oversight_actor`, `system_service`). "The system must ensure" describes an institutional guarantee, not a concrete actor performing an action — so this sentence is really pointing at *two* possible actors: whoever performs the publication act, and whoever performs the authorization act. Concretely: is the publisher the `publication_agent` role we already use in `document_disclosure_v0` (see `DOC-PUBLISH-001`), and is the authorizer `review_counsel` (as in `DOC-APPROVE-001`), a `human_officer`, or an `oversight_actor`? These are different actor classes with different failure-attribution meanings.

**3. "Ensure ... authorized" is not an action class.** `vocab/action_classes.yaml` has `publish` and `approve_release`, but not "ensure." Per §6/§8 in agent.md, "must ensure X before Y" is the classic hidden-deontic pattern: it should decompose into a **prohibition on Y unless X holds**, i.e. `publication_agent may_only publish` with an execution constraint that the release decision is authorized — not a standalone "ensure" action.

**4. This may already be encoded.** I checked the existing `document_disclosure_v0` scenario, and it looks like this exact institutional fact is already live:
- `DOC-APPROVE-001`: `review_counsel may_only approve_release` after `document_redacted` and `valid_redaction_exists`, emitting `release_approved`.
- `DOC-PUBLISH-001`: `publication_agent may_only publish` the `public_disclosure_record`, gated on `release_approved` (activation) and `release_clearance_exists` (execution constraint).

That pair already says "publication may not happen unless the release decision was properly authorized." So before I write anything new I need to know: **is your sentence meant to (a) restate/reinforce this existing pair for a new document or scenario, (b) describe a different or additional authorization check** (e.g., a second sign-off, a different actor, a stricter clearance rule), **or (c) is it meant to become a reusable CIS module** (e.g. `authorized_release_v0`) that other scenarios besides `document_disclosure_v0` can reference through `C` or `O`?

**5. "Release decisions" as an object is unclear.** Is a "release decision" the same institutional object as `release_package` (used in the two rules above), or a distinct entity (e.g., an approval/decision record with its own `object_class`)? If it's new, it needs to be added to `vocab/object_classes.yaml` before I can use it (vocabulary is law — §7).

**6. Statement type is ambiguous.** This could be read as:
- **Regulative** — a duty on the publication agent not to publish without authorization (matches the existing `DOC-PUBLISH-001` pattern), or
- **Constitutive** — a definition of what makes a release decision "properly authorized" in the first place (i.e., defining the `constituted_entity` `valid_release_approval`/`release_decision_authorized` and its `constituting_properties`), or
- **Hybrid** — an actor action (approving) that constitutes the authorized-decision object.

Given the wording ("must ensure ... are properly authorized"), I'd lean constitutive-defining-the-fact, paired with (or referencing) the regulative publish rule — but I don't want to silently pick a reading per agent.md §4/§0.

So — could you tell me:
1. The source document/section (or confirm this is a fresh policy statement I should draft with `coder: llm_assisted`)?
2. Which scenario this belongs to — `document_disclosure_v0` (where this is largely already covered) or a new one?
3. Whether "properly authorized" means the same thing as the existing `release_approved` + `release_clearance_exists` facts, or a new/different authorization mechanism (and if new, what makes a release decision authorized — a specific role's sign-off? a capability check? multiple approvals?)?
4. Whether you want this as a new regulative rule, a constitutive definition of "authorized release decision," or both?

Once I have those, I can either point you to the existing `DOC-APPROVE-001`/`DOC-PUBLISH-001` pair as already satisfying this, or draft a properly scoped new rule (and register any new vocabulary/condition labels first).
