# Scenario Test Checklist

Use this checklist to verify that a scenario is testing the nABDICO runtime, not merely replaying a plausible workflow.

## 1. Rule and Event Alignment

- Does every event map to a declared action situation and candidate rule?
- Are actor, role, action, object, target, and conditions represented consistently?
- Can the evaluator identify the governing rule even when one nABDICO component is wrong?
- Are expected `cis_refs` actually declared and resolvable?

## 2. Component-Level Failure Attribution

- Does each invalid event fail for the correct nABDICO component: `A`, `D`, `I`, `B`, `C`, or `O`?
- Is the failure reason precise enough to distinguish wrong actor, wrong action, wrong object, missing condition, invalid sequence, or consequence failure?
- Does the evaluator avoid classifying a violated rule as merely “not applicable”?

## 3. Sequencing and Institutional Fact Creation

- Does each valid event create the intended new canonical institutional fact?
- Are later permissions or obligations conditioned on those newly created facts?
- Does an invalid upstream event fail to create canonical facts?
- Do downstream events correctly fail when required canonical facts are missing?
- Are event order and temporal conditions enforced?

## 4. Observed and Canonical State

- Can a technically successful event still receive an institutional violation?
- Is its effect recorded in observed state but excluded from canonical state when invalid?
- Is every observed–canonical divergence explicit and attributable to a rule?
- Are restoration, reversal, or sanction effects tested where relevant?

## 5. Evaluability and Evidence

- Does the trace contain all evidence required to evaluate authority, scope, timing, provenance, and control surface?
- When evidence is missing, does the runtime return `not_evaluable` rather than guessing?
- Does the verdict identify exactly which telemetry or evidence field is absent?

## 6. Mutation Quality

- Does each negative trace change one institutional variable while holding the rest constant?
- Does the mutation isolate the intended failure rather than introduce a second confounding failure?
- Are happy-path and mutation traces comparable event by event?
- Are both local failures and downstream cascading effects asserted?

## 7. Coverage and Reproducibility

- Are all rules exercised by at least one valid or invalid trace?
- Are constitutive, regulative, boundary, procedural, and provenance rules all represented?
- Are expected verdicts, failure components, canonical facts, and state diffs machine-checkable?
- Does the same seed, rule set, and trace always produce the same result?
- Are evaluator outputs stored alongside the trace as test evidence?

## Minimum Test Artifacts

Each scenario test should include:

- scenario manifest;
- rule set;
- seed state;
- event trace;
- expected verdicts;
- expected canonical facts;
- observed and canonical state outputs;
- state-difference report;
- machine-readable assertions.
