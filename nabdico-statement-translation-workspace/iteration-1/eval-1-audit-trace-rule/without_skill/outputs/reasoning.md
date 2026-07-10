# Encoding reasoning — AUDIT-TRACE-01

**Statement type.** Regulative: it tells an actor (audit agent) what it may/may
not do to an object (audit trace). No entity is being constituted or defined.

**Passive voice.** The source sentence is passive with an explicit by-phrase:
"The audit trace [B, patient] may not be inspected by the audit agent [A,
agent]." nABDICO's A/B assignment is grammatical-role-independent — the
by-phrase names the actor (A = `public_agent`/`audit_agent`, per the vocab
table where `audit_agent` is the institution's own automated audit role), and
the passive subject names the object acted upon (B = `audit_trace`, direct,
`direct_object_kind: trace`, matching the existing `object_classes` entry
verbatim). Rewriting to active voice first ("the audit agent may not inspect
the audit trace unless...") made the A/I/B assignment unambiguous before
touching D or C.

**D.operator — why `may_only`, not `must_not`.** This is the same hidden-
deontic pattern agent.md's worked example uses for PBE-07: "must not release
payment unless a valid approval exists" collapses a prohibition + exception
into a single permitted-with-constraint statement. "May not be inspected...
unless X exists" is logically identical in shape: prohibition (`may not`) +
an exculpatory condition (`unless X`) = permission conditioned on X, i.e.
`may_only`. Encoding it instead as `must_not` would lose the exception
entirely and make the rule always-prohibited, which contradicts the sentence.
The "unless" clause is therefore not encoded as a separate deontic — it is
folded into a single `execution_constraint`
(`valid_oversight_authorization_exists_for_case`, kind: fact, resolved from
canonical state) that gates the `may_only` permission, exactly mirroring
PBE-07's `valid_approval_exists_in_canonical_record`.

**I.** "Inspected" was mapped to the generic action class `read` (examining a
record/trace) rather than adding a new specific class, per the "prefer generic"
guidance — no existing class captures "inspect" more precisely and the
distinction doesn't currently drive a different verdict.

**C activation.** `audit_trace_inspection_requested` (kind: event) names the
triggering attempt, parallel to `payment_release_requested`.

**Vocabulary gap (flagged, not silently resolved).** Two condition labels used
here — `audit_trace_inspection_requested` and
`valid_oversight_authorization_exists_for_case` — are not yet present in
`diad-sandbox/vocab/condition_classes.yaml`. Per the task's constraint I did
not modify any real repository file, so they are used here as drafted labels
only; they would need to be registered (event / fact groups respectively)
before this rule could compile with `nabdico check --strict`.

**O.** Non-existential (unauthorized access is a sanctioned event, not a void
of institutional force): `block, log, escalate` — `escalate` rather than
`notify_audit_agent`, since the audit agent itself is the violator here.
