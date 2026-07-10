Before I encode this, I need to stop — this sentence doesn't give me enough to fill in several nABDICO fields without guessing, and guessing here is exactly what the normalization skill tells me not to do. Here's where I'm stuck, and what I found while checking:

**1. Who is "the system"?** (`actor_role`)
"The system must ensure..." doesn't name an actor from `vocab/actor_roles.yaml`. It could mean at least three different things:
- The **publication agent** must not publish without authorization (a duty already partly encoded in `DOC-PUBLISH-001`).
- **Review counsel** (or whoever authorizes) must properly authorize before approving (closer to `DOC-APPROVE-001`).
- A **system_service** (e.g. a gateway or registry check) must mechanically verify authorization exists before the publish action is allowed to proceed — a boundary-style check distinct from either actor's own duty.

Which of these is the accountable actor — the one who'd be "in violation" if release decisions turn out unauthorized?

**2. Is this actually a new rule, or a restatement of what's already encoded?**
I found an existing chain in `document_disclosure_v0` that looks like it already covers this exact institutional fact:
- `CONST-CLEARANCE-001` (constitutive): defines when `release_clearance_exists`.
- `DOC-APPROVE-001` (regulative): review counsel may approve the release package only after redaction is valid; emits `release_approved`.
- `DOC-PUBLISH-001` (regulative): publication agent may publish **only after** `release_approved` and `release_clearance_exists`.

Is "release decisions must be properly authorized before publication" meant to *be* that existing chain (in which case no new rule is needed), or is it describing a **different** scenario/object — e.g., a different kind of "release decision" outside document disclosure (a payment release, a data-release decision elsewhere) — that needs its own encoding?

**3. What counts as "properly authorized"?** (condition kind + evidence/review)
Is authorization here just the existing `release_approved` + `release_clearance_exists` facts, or does "properly" imply something extra — a specific authority level, a second sign-off, a check that the authorizer's own mandate is still valid? And is the obligation satisfied by authorization being *requested*, or only by it being *completed and still valid* at the moment of publication?

**4. What's the object, and does it need version binding?** (`object_class`)
Is "release decision" the `release_package` object class already in vocab, or something new? Does the authorization need to bind to one specific version of the release decision/package, or is any current authorization on file acceptable even if the package changed since?

**5. What happens if it's violated?** (`consequence_type` / `scope`)
The sentence states no "or else" at all. If a release decision reaches publication without proper authorization, does the publication itself lose institutional force (existential — e.g. `publication_is_invalid`), or does the system just respond with a sanction (non-existential — block/log/escalate) while the publication still counts as having happened? And is that response local to this rule, or should it reuse/extend a CIS pattern (the existing chain above is already `nesting_type: component_level` referencing shared facts)?

**6. Is "before publication" an activation gate or an execution constraint?**
Does authorization-checking gate whether the publish rule applies at all, or is it a compliance constraint evaluated once publication is already underway? And what should happen if authorization is revoked between approval and the publish attempt?

**7. Institutional level**
Is this a new constitutive definition (what counts as a validly-authorized release decision, parallel to `CONST-CLEARANCE-001`), or an operational duty on some actor to check before acting (parallel to `DOC-PUBLISH-001`)?

I don't want to silently pick one of these readings and file a rule that two coders wouldn't have converged on independently — especially since there's a real chance this duplicates the existing `document_disclosure_v0` chain rather than describing something new. Can you clarify:
- which actor is accountable,
- whether this is meant to extend/duplicate the existing clearance → approval → publish chain or describes a different object/scenario,
- what "properly authorized" adds beyond the existing `release_approved`/`release_clearance_exists` facts, and
- what the consequence should be on violation?

Once I have those, I can normalize the sentence and encode it in one pass.
