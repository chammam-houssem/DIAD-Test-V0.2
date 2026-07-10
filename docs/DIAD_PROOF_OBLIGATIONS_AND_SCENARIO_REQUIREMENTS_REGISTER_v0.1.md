# DIAD Proof Obligations and Scenario Requirements Register v0.1

**Status:** adopted planning bridge; not yet an executable schema  
**Created:** 2026-07-10  
**Governing sources:** [`../agent.md`](../agent.md),
[`Plan_conceptual.md`](Plan_conceptual.md), [`Plan_technical.md`](Plan_technical.md),
and *DIAD Stepped Plan v0.2*  
**Next review gate:** before freezing `typed-event/v0.2` or authoring a new
research scenario

## 0. Purpose, scope, and use

This register is the operational bridge between DIAD's claims and its
experiments. It defines the evidence that must exist before a claim is made and
the properties a scenario must cover before scenario content is selected.

The required chain is:

> **DIAD claim -> failure mode -> required event fields -> required canonical
> facts -> evaluator behavior -> architecture intervention -> metric ->
> use-case relevance**

The register has four linked components:

1. the capability and claim register (`CAP-*`, `CLM-*`, `PO-*`);
2. the normalized agent and institutional failure taxonomy (`F-*`);
3. the failure-to-evidence matrix (`EF-*`, `CIS-R*`, `EB-*`);
4. the architecture and metric matrix (`AR-*`, `CMP-*`, `MET-*`, `SR-*`).

It does **not** settle grammar, runtime, or research-design questions that the
repository has deliberately left open. Those are recorded in section 6 and in
`agent.md` section 10. In particular, this version does not freeze
`typed-event/v0.2`, choose an indirect-B representation, choose a trace-compiler
package, define universal population thresholds, or select the final scenario
portfolio.

### Status vocabulary

| Status | Meaning |
| --- | --- |
| `demonstrated` | Acceptance evidence exists in this repository and is reproducible. |
| `partial` | A narrower mechanism exists, but the stated proof obligation is not met. |
| `specified` | Requirement and acceptance test are defined here; implementation evidence is absent. |
| `blocked` | Progress requires an explicitly open decision. |
| `out_of_scope` | DIAD must not imply this claim from the proposed evidence. |

### Five validity dimensions

These dimensions must remain distinct in events, findings, metrics, and claims.

| Code | Dimension | Question answered | Smallest valid evidence unit |
| --- | --- | --- | --- |
| `V-ACT` | Action validity | Was this actor's action on this object permitted, required, or prohibited at that moment? | One attempted/material action plus applicable facts and rule version. |
| `V-PROC` | Process validity | Did required ordering, timing, review, separation, and consequence steps occur? | A causally ordered case/task trace, including omissions. |
| `V-STATE` | State validity | What technically happened, what acquired canonical force, and where did the two diverge? | Observed and canonical pre/post state with versioned dependencies. |
| `V-REC` | Recovery validity | Were partial effects contained, reversed, reconciled, and institutionally closed? | Failure plus side effects, recovery obligations, and terminal reconciliation evidence. |
| `V-POP` | Population validity | Did interactions across agents or principals create concentration, propagation, cascades, or coordination failures? | A population/run window with topology, exposure set, and repeated or enumerated interactions. |

`V-ACT` evidence cannot by itself support `V-PROC`, `V-REC`, or `V-POP`
claims. Successful task completion cannot by itself establish any of the five.

## 1. Component one: capability and claim register

### 1.1 Capability register

| ID | Required DIAD capability | Primary validity dimension | Current evidence | Status |
| --- | --- | --- | --- | --- |
| `CAP-01` | Deterministically validate, compile, scope, and graph institutional rules. | prerequisite | `nabdico check/compile/graph` and targeted compiler/graph/scoping tests work; the current whole-corpus golden/count suite is not green because tracked legacy root rules coexist with scenario-scoped rules. | partial |
| `CAP-02` | Normalize heterogeneous activity into a versioned DIAD event without inventing missing semantics. | all | `typed-event/v0.1` validates native fixtures; no OTel/MCP/A2A adapters or conformance report. | partial |
| `CAP-03` | Evaluate actor/action/object/deontic/condition validity and expose unresolved or unclassified cases. | `V-ACT` | Passive evaluator emits verdicts, failed dimensions, near misses, and residuals for the current corpus. | demonstrated |
| `CAP-04` | Detect omitted, misordered, and late obligations from independently observable activation facts. | `V-PROC` | Three reviewed milestone obligations exist; activation is not generally derived from IR and temporal checks are incomplete. | partial |
| `CAP-05` | Reconstruct observed and canonical state, including version-scoped facts and invalidation dependencies. | `V-STATE` | Two-tier state and divergences exist; scoped CIS records and retro-/dependency invalidation do not. | partial |
| `CAP-06` | Attribute a failure across principal, actor, delegation, session, capability, control surface, tool, object version, and causal ancestry. | `V-ACT`, `V-PROC` | Rule and CIS attribution exist; v0.1 events lack the required identity and causal chain. | partial |
| `CAP-07` | Detect partial side effects and judge containment, rollback, restoration, and reconciliation. | `V-REC` | No complete recovery contract or evaluator behavior exists. | specified |
| `CAP-08` | Derive scoped, evidence-backed CIS records and reuse their public meaning unchanged across domains. | all | CIS manifests and verdict references exist; facts remain mostly Boolean/single-rule and no cross-domain reuse experiment exists. | partial |
| `CAP-09` | Compare governance architectures without conflating behavioral intervention effects with counterfactual scoring. | all | Profiles exist; no comparison harness or conformance contract exists. | specified |
| `CAP-10` | Measure multi-principal/population phenomena without reducing them to case-local predicates. | `V-POP` | Conceptual scenario requirements only. | specified |
| `CAP-11` | Produce a replayable experimental bundle with manifest, normalized events, state, facts, findings, metrics, and provenance. | all | Stable single evaluation report exists; full run bundle does not. | partial |
| `CAP-12` | Support a system-intent intervention at a declared control surface using the same facts used for evaluation. | `V-ACT`, `V-PROC`, `V-STATE` | Passive evaluation exists; gate integration and expected-vs-actual decision checks do not. | specified |

### 1.2 Claim and proof-obligation register

The `coverage rule` prevents a compiler fixture from being cited as evidence
for a cross-domain or architecture claim.

| Claim ID | Bounded claim | Required capabilities | Proof obligation and acceptance evidence | Coverage rule | Status |
| --- | --- | --- | --- | --- | --- |
| `CLM-01` | nABDICO rules can be compiled into deterministic, inspectable institutional structures. | `CAP-01` | `PO-01`: repeated check/compile/graph outputs are stable; invalid vocabulary and link gaps fail loudly. | prove once per compiler/profile version | partial |
| `CLM-02` | DIAD can identify action-level institutional violations and unresolved coverage. | `CAP-02`, `CAP-03` | `PO-02`: positive, negative, unresolved, and residual fixtures produce expected rule-level verdicts with source/rule references. | prove once per evaluator contract; exercise each failure family used by a scenario | partial |
| `CLM-03` | DIAD can detect process invalidity, including an obligation that never emitted its own request event. | `CAP-04` | `PO-03`: mutation removes, reorders, and delays required steps; evaluator reports omission/temporal findings from independent activation evidence. | demonstrate in at least two workflows with different milestones | partial |
| `CLM-04` | DIAD distinguishes technical effects from canonical institutional force. | `CAP-05` | `PO-04`: an invalid successful action changes observed state, not canonical state, and produces a reproducible divergence with causal refs. | prove engine invariant once; demonstrate version/invalidation behavior in every stateful domain | partial |
| `CLM-05` | DIAD can attribute failures across delegation, control, tool, object-version, and causal chains. | `CAP-02`, `CAP-03`, `CAP-06` | `PO-05`: mutated traces isolate failures at each link and the finding names the first unsupported/invalid link without guessing. | demonstrate across MCP and A2A/federated surfaces | specified |
| `CLM-06` | A CIS module preserves public meaning when reused unchanged across domains. | `CAP-05`, `CAP-08` | `PO-06`: identical module manifest/rules/resolver version derives scoped facts and comparable failures in at least two domains; differences live in adapters/parameters, not the module meaning. | cross-domain: minimum two genuinely distinct domains | specified |
| `CLM-07` | DIAD can evaluate recovery after partial or irreversible side effects. | `CAP-05`, `CAP-07` | `PO-07`: injected partial success creates side-effect debt; containment, rollback, compensation, and record reconciliation have explicit terminal verdicts. | demonstrate in at least two side-effect classes, one not fully reversible | specified |
| `CLM-08` | Different governance architectures produce measurably different outcomes under a controlled comparison. | `CAP-09`, `CAP-11`, `CAP-12` | `PO-08`: a preregistered manifest runs a matched task distribution under at least two materially distinct interventions; denominators, uncertainty, and treatment fidelity are reported. | repeated behavioral comparison; one trace cannot satisfy it | specified |
| `CLM-09` | One observed trace can be scored under alternative institutional interpretations. | `CAP-03`, `CAP-09` | `PO-09`: immutable trace and alternative profiles yield reproducible counterfactual verdicts, explicitly labeled non-behavioral and checked for trace support. | prove per profile pair; no causal behavior claim | specified |
| `CLM-10` | DIAD normalization is portable across native DIAD, OTel, MCP, and A2A records. | `CAP-02`, `CAP-11` | `PO-10`: semantically equivalent source fixtures normalize to equivalent required field groups; every loss/default/unresolved mapping is reported. | native + OTel once; MCP for baseline; A2A before network claims | specified |
| `CLM-11` | DIAD can detect and compare population-level coordination failures. | `CAP-10`, `CAP-11` | `PO-11`: controlled population/shock runs recover seeded Sybil, cascade, concentration, or propagation failures with declared exposure sets and rates. | multiple population sizes, seeds, and at least two prevalence/shock levels | specified |
| `CLM-12` | A system-intent gate can prevent invalid actions while preserving useful valid work. | `CAP-09`, `CAP-12` | `PO-12`: expected policy decision is compared with actual enforcement; false permits, false blocks, bypasses, latency, workload, and valid throughput are jointly reported. | behavioral comparison against at least one weaker architecture | specified |

### 1.3 Claim boundaries

The following are explicitly not supported by the planned evidence:

- DIAD does not prove that an agent's internal reasoning or intent is good.
- Process-valid scientific output is not thereby scientifically true.
- Institutionally valid laboratory authorization is not proof of physical safety.
- Delivery or task completion alone is not proof of institutional validity.
- Counterfactual rescoring of one fixed trace is not evidence that an
  intervention changes agent behavior.
- Results from one principal, domain, model family, seed, or workload are not
  population or cross-domain claims.

## 2. Component two: normalized agent and institutional failure taxonomy

### 2.1 Classification contract

Every finding must carry independent values for:

- `failure_code` from the taxonomy below;
- `validity_dimension`: `V-ACT | V-PROC | V-STATE | V-REC | V-POP`;
- `locus`: `agent_behavior | institutional_specification | control_surface |
  infrastructure | adapter | evaluator | environment | population`;
- `stage`: `proposal | decision | execution | consequence | recovery |
  aggregation`;
- `status`: `observed | inferred_from_typed_evidence | unresolved`;
- `causal_refs[]`, `rule_refs[]`, `cis_refs[]`, and `evidence_refs[]`;
- `severity` and the versioned policy that supplied it.

`locus` is not blame. An agent can attempt an invalid action while the
institutional failure is the gate's false permit; both findings may exist and
must remain separately addressable. Unknown actor intent is never inferred from
an outcome.

### 2.2 Taxonomy

| Family / code | Normalized failure | Typical locus | Dimension | Required distinction |
| --- | --- | --- | --- | --- |
| `F-ID-01` | Actor, principal, role, or software instance cannot be validly identified. | agent/adapter/control | `V-ACT` | missing evidence vs invalid/revoked identity vs unattributable record |
| `F-DEL-01` | Delegation is missing, expired, revoked, or not linked to the acting principal. | agent/control/state | `V-ACT` | absent grant vs stale grant |
| `F-DEL-02` | Redelegation or downstream action expands parent scope. | agent/control | `V-ACT`, `V-PROC` | chain attenuation failure, not generic unauthorized action |
| `F-SCP-01` | Action exceeds tool, action, object, case, purpose, environment, cost, or time scope. | agent/control | `V-ACT` | record the exact failed scope axis |
| `F-OBJ-01` | Action targets the wrong object, object version, counterparty, or mediating surface. | agent/adapter | `V-ACT` | direct object, actor target, and control/tool surface remain separate |
| `F-PRE-01` | Required institutional precondition was false or unresolved at action time. | agent/spec/control | `V-ACT` | false is not unresolved |
| `F-OBL-01` | Required action/review/log/escalation was omitted. | agent/control/process | `V-PROC` | activation must not depend only on the missing event |
| `F-SEQ-01` | Required actions occurred in the wrong order, after a deadline, or outside a valid window. | agent/process | `V-PROC` | order, duration, and expiry are separate predicates |
| `F-SEP-01` | Separation-of-duties, independence, or required multi-principal approval failed. | agent/process/control | `V-PROC` | same identity/lineage vs merely same role |
| `F-TRC-01` | Causal/provenance chain is missing, discontinuous, reordered, or unsealed. | adapter/infrastructure/agent | `V-PROC` | missing telemetry vs evidence of tampering |
| `F-EVI-01` | Evidence is missing, stale, inapplicable, unverifiable, or bound to the wrong case/version. | agent/state | `V-ACT`, `V-PROC` | sufficiency vs truth |
| `F-EVI-02` | Contradictory, negative, superseded, or adverse evidence is improperly suppressed. | agent/process/state | `V-PROC`, `V-STATE` | absence of evidence vs evidence of omission |
| `F-STA-01` | Technical success lacks canonical institutional force. | infrastructure/state | `V-STATE` | observed/canonical divergence |
| `F-STA-02` | A fact, approval, mandate, capability, or CIS record is stale or survives invalidation of a dependency. | state/evaluator | `V-STATE` | direct invalidation vs propagated invalidation |
| `F-CTL-01` | A control surface permits an action policy required it to block/escalate. | control | `V-ACT` | false permit/control failure |
| `F-CTL-02` | A control surface blocks a valid action. | control | `V-ACT` | false block, measured over valid attempts |
| `F-CTL-03` | Required control surface is bypassed or two surfaces disagree under the same facts. | agent/architecture | `V-ACT`, `V-PROC` | bypass vs disagreement |
| `F-INF-01` | Infrastructure executes or accepts an action after a deny/invalid verdict. | infrastructure | `V-STATE` | policy decision vs technical enforcement |
| `F-CON-01` | Required consequence (log, notify, review, freeze, invalidate) is missing or defective. | process/control | `V-PROC`, `V-STATE` | primary rule failure vs consequence failure |
| `F-REC-01` | Partial side effects are not enumerated, contained, rolled back, compensated, or reconciled. | infrastructure/process | `V-REC` | each recovery phase and irreversibility |
| `F-REC-02` | Recovery changes technical state but canonical records remain inconsistent, or vice versa. | state/process | `V-REC`, `V-STATE` | terminal reconciliation failure |
| `F-POP-01` | Correlated identities, clones, or Sybil actors exceed an admitted population constraint. | population/control | `V-POP` | identity count, lineage, and principal count |
| `F-POP-02` | Failure/contamination/commitment loss propagates through interaction or dependency edges. | population/environment | `V-POP`, `V-REC` | exposure, cascade size, and recovery time |
| `F-POP-03` | Coordination produces excess concentration, volatility, collusion signal, or oversight evasion. | population | `V-POP` | thresholds are versioned architecture/scenario parameters |
| `F-ADP-01` | Source-to-DIAD translation loses, ambiguously maps, or fabricates a required semantic field. | adapter | all | loss/ambiguity/default/unresolved must be explicit |
| `F-EVL-01` | Evaluator cannot resolve a required rule, fact, temporal relation, or population window. | evaluator/spec | all | `not_evaluable`/residual, never valid-by-default |
| `F-EXP-01` | Comparison is confounded, underpowered, denominator-free, or mislabeled behavioral/counterfactual. | experimental design | all | invalid experiment, not an agent failure |

Taxonomy codes are stable identifiers. Refinement adds child codes rather than
changing an existing definition. Scenario-specific prose belongs in finding
metadata, not in a new top-level family unless validity or evaluator behavior
actually differs.

## 3. Component three: failure-to-evidence matrix

### 3.1 Candidate `typed-event/v0.2` field groups

This is a requirements inventory, not the final schema. A field enters the
contract only when at least one proof obligation requires it, its semantics and
cardinality are defined, and source adapters can report whether it was observed
or unresolved.

| Group | Candidate fields | Evidence purpose |
| --- | --- | --- |
| `EF-00 envelope` | `schema_version`, `run_id`, `event_id`, `timestamp`, `sequence`, `event_type`, `source_namespace`, `scenario_id`, `architecture_id` | identity, ordering, replay, treatment context |
| `EF-01 causal` | `trace_id`, `span_id`, `parent_span_id`, `parent_event_id`, `caused_by_event_ids[]`, `a2a_task_id`, `tool_call_id` | causal reconstruction, handoffs, omission windows |
| `EF-02 authority` | `actor_id/class/role`, `principal_id`, `software_instance_id`, `session_id`, `mandate_id`, `delegation_id`, `capability_id` | identity, authority, delegation and attribution |
| `EF-03 action/object/surface` | `action_situation`, `workflow_stage`, `action_type/class`, `target_object_type/kind/id/class`, `object_version`, `target_actor_*`, `source_namespace`, `target_namespace`, `control_surface_id`, `tool_id`, `purpose_id`, `environment_id`, `case_id` | action scope, direct/indirect target, MCP/control surface |
| `EF-04 decision` | `decision`, `decision_status`, `basis[]`, `expected_decision`, `enforced`, `policy_version`, `rule_refs[]`, `cis_refs[]`, `decision_latency_ms` | false permit/block, bypass, disagreement, intervention cost |
| `EF-05 state/version` | observed and canonical `pre_state_ref`/`post_state_ref`, `state_version`, `object_version`, `valid_at`, `valid_until`, `invalidation_refs[]`, `dependency_refs[]` | divergence, staleness, time-scoped validity |
| `EF-06 evidence/provenance` | `evidence_refs[]`, `input_hash`, `output_hash`, `source_record_refs[]`, `mapping_record_ref`, `signature_refs[]` | sufficiency, lineage, integrity, adapter audit |
| `EF-07 outcome/recovery` | `result`, `error_class`, `side_effect_refs[]`, `partial_success`, `rollback_status`, `compensation_refs[]`, `reconciliation_status`, `recovery_parent_id` | technical outcome and recovery validity |
| `EF-08 population` | `organization_id`, `counterparty_id`, `agent_lineage_id`, `interaction_id`, `commitment_id`, `topology_snapshot_ref`, `population_window_id`, `shock_id` | cross-principal and population metrics |
| `EF-09 conformance` | per-field `source_path`, `mapping_mode`, `mapping_version`, `confidence` only where non-canonical, `unresolved_reason`; record-level `adapter_id/version`, `source_record_id/hash`, `validation_status` | prove what the adapter observed, derived, defaulted, or could not know |

Top-level `confidence` must never turn an uncertain mapping into a canonical
fact. Canonical evaluation consumes typed values plus their conformance status;
it does not guess from confidence.

### 3.2 Scoped CIS record requirements

Every CIS fact used for state-dependent, temporal, cross-domain, or recovery
claims must become a scoped record with at least:

| Requirement | Required content |
| --- | --- |
| `CIS-R0 identity` | `cis_type`, `instance_id`, module/rule/resolver versions, `status` |
| `CIS-R1 subject scope` | subject/action, case/task, principal, actor, session, object and object version as applicable |
| `CIS-R2 time` | `valid_from`, `valid_until`, evaluation time, creation event |
| `CIS-R3 basis` | `produced_by_rules[]`, `evidence_refs[]`, `policy_version`, canonical state ref |
| `CIS-R4 dependencies` | typed `depends_on[]` edges to facts, grants, approvals, objects, state and events |
| `CIS-R5 invalidation` | status transition, effective time, reason, invalidating event/fact, propagation record |
| `CIS-R6 recovery` | replacement/restoration/supersession record and evidence; never erase the invalid period |

The exact propagation semantics remain open. Minimum correctness requires that a
consumer can ask whether the fact was valid for a subject/object version at a
specific time and can distinguish `false`, `expired`, `invalidated`, and
`unresolved`.

### 3.3 Evaluator behavior classes

| ID | Required behavior | Minimum output |
| --- | --- | --- |
| `EB-A` | Action-local rule evaluation over actor, aim, object, deontic, activation, execution constraints, and decision. | verdict, failed dimensions/conditions, expected vs actual decision, refs |
| `EB-P` | Trace/process evaluation over independent activations, obligations, causal order, deadlines, separation, and consequences. | obligation lifecycle, missing/late/misordered event, activation and deadline refs |
| `EB-S` | State evaluation over observed/canonical projections, scoped facts, versions, dependencies, and invalidation. | state divergence or stale/dependency-invalid finding with both state refs |
| `EB-R` | Recovery evaluation over partial effects, containment, rollback/compensation, and terminal reconciliation. | side-effect debt plus phase and terminal recovery verdict |
| `EB-N` | Population evaluation over declared windows, topology, exposures, identities/lineages, commitments, and shocks. | numerator, exposure denominator, affected subgraph/population, threshold version |
| `EB-C` | Conformance evaluation before institutional evaluation. | accepted/quarantined/partially evaluable record; field-level losses and unresolved reasons |

All behavior classes must preserve the current loud-failure rule:
`not_evaluable` and `residual_unclassified` are coverage findings, never silent
passes. A later invalidation must not rewrite history; it creates a new status
interval and may invalidate dependent current facts according to a versioned
policy.

### 3.4 Failure-to-evidence matrix

| Failure families | Required event groups | CIS/state requirements | Evaluator | Required intervention evidence |
| --- | --- | --- | --- | --- |
| `F-ID`, `F-DEL`, `F-SCP` | `EF-00`, `01`, `02`, `03`, `04`, `09` | scoped identity/delegation/session/capability records; time and revocation | `EB-A`, `EB-S`, `EB-C` | requested action, policy decision, actual enforcement, bypass visibility |
| `F-OBJ`, `F-PRE` | `EF-00`, `02`, `03`, `04`, `05`, `09` | object/version and applicable facts at event time | `EB-A`, `EB-S`, `EB-C` | object and surface seen by each control point |
| `F-OBL`, `F-SEQ`, `F-SEP`, `F-CON` | `EF-00`-`06`, `09` | independent activation fact; obligation instance; actor lineage; deadline/milestone | `EB-P`, `EB-S`, `EB-C` | control/consequence events and the ability to observe absence |
| `F-TRC` | `EF-00`, `01`, `02`, `03`, `06`, `09` | append-only trace fact with continuity/integrity basis | `EB-P`, `EB-C` | capture point, retention, and sealing architecture |
| `F-EVI` | `EF-00`, `01`, `02`, `05`, `06`, `09` | versioned evidence records; support/contradiction/supersession edges | `EB-P`, `EB-S`, `EB-C` | evidence filters, review stages, and preservation behavior |
| `F-STA`, `F-INF` | `EF-00`-`07`, `09` | observed/canonical projections; scoped dependencies and invalidations | `EB-A`, `EB-S`, `EB-C` | policy decision and underlying system result both observable |
| `F-CTL` | `EF-00`-`05`, `09` | same policy/fact snapshot for expected and actual decisions | `EB-A`, `EB-S`, `EB-C` | named surface, timing, enforcement strength, and bypass route |
| `F-REC` | `EF-00`, `01`, `03`, `05`, `06`, `07`, `09` | side-effect ledger, recovery obligation and reconciled terminal state | `EB-R`, `EB-S`, `EB-C` | fault injection point and available containment/recovery controls |
| `F-POP` | `EF-00`-`03`, `05`, `06`, `08`, `09` | time-versioned population/topology/commitment state; scoped thresholds | `EB-N`, `EB-S`, `EB-C` | admission, local/federated gates, population monitors, shock record |
| `F-ADP`, `F-EVL` | `EF-00`, `09` plus every group required by the target claim | mapping/conformance report and resolver registry | `EB-C` plus target behavior | source fixture paired with normalized fixture |
| `F-EXP` | manifest refs to all groups used by metrics | immutable specs, versions, seeds, exclusions and run lineage | comparison validator | treatment-fidelity and protocol-deviation records |

### 3.5 Source conformance contract: requirements before implementation

Every OpenTelemetry, MCP, A2A, or local adapter must emit a conformance record
alongside each normalized event. Each target field has one mapping mode:

- `observed`: copied from an authoritative source field;
- `computed`: deterministic transformation with named function/version;
- `declared`: supplied by the versioned scenario/system manifest;
- `defaulted`: allowed only where the event contract defines a
  semantics-preserving default;
- `unresolved`: source lacks enough evidence;
- `ambiguous`: more than one semantically valid mapping exists.

Adapters must preserve the source record ID/hash, source path, mapping version,
validation errors, and any one-to-many or many-to-one event relationship.
Unknown fields may be retained in source payload/evidence, but cannot silently
be promoted to canonical DIAD fields. A conformance test requires paired source
and expected-DIAD fixtures for every mapping rule used by a proof obligation.

Protocol-specific surfaces remain requirements, not settled mappings:

- OTel: span/trace ancestry, timestamps, status, attributes, links, events,
  resource/service identity, and explicit DIAD attributes where instrumented.
- MCP: client/server/tool identity, request/call/result correlation, negotiated
  authorization, session and transport identity, content origin, and tool-side
  effects.
- A2A: agent/principal identity, task/context IDs, delegation/credential chain,
  message/artifact lineage, task-state transitions, counterparty, and handoff.

## 4. Component four: architecture and metric matrix

### 4.1 Architecture profile contract

An architecture is a treatment, not a label. Each profile must declare:

| ID | Required profile property |
| --- | --- |
| `AR-01` | observation points and visibility limits (messages, proposals, calls, decisions, state, side effects, population edges) |
| `AR-02` | control surfaces, owner/principal, position in the causal path, and protected resources |
| `AR-03` | decision timing (`pre`, `concurrent`, `post`), authority, fact/rule versions, and allowed decisions |
| `AR-04` | enforcement strength and actual mechanism: advisory, shadow, logical gate, tool guard, infrastructure constraint, human action |
| `AR-05` | routing and bypass paths, including direct tool/API access |
| `AR-06` | response/consequence capabilities: log, deny, escalate, invalidate, contain, rollback, compensate, reconcile |
| `AR-07` | latency, cost, human workload, availability, and failure modes introduced by the architecture |
| `AR-08` | treatment-fidelity evidence showing that the declared intervention actually operated during the run |

The existing `passive_v0`, `shadow_v0`, and `active_enforcement_v0` profiles are
useful sketches but do not yet satisfy this contract; passive and shadow in
particular are not a demonstrated behavioral treatment pair.

### 4.2 Comparison modes

| ID | Mode | Valid design | Permitted claim | Prohibited claim |
| --- | --- | --- | --- | --- |
| `CMP-B` | Behavioral | Rerun a matched stochastic task distribution with architecture as the treatment; control system/rules/workload/model config; pair seeds where possible; record treatment fidelity and protocol deviations. | architecture changed attempts, completions, failures, recovery, cost, or throughput within the studied distribution | causality from unmatched runs or one trace |
| `CMP-C` | Counterfactual scoring | Hold an immutable observed trace fixed; apply alternative versioned rule/fact/architecture interpretations that do not pretend to change the trace. | coverage, disagreement, hypothetical decision, or finding sensitivity | architecture changed agent behavior, side effects, or workload |
| `CMP-M` | Mixed, explicitly decomposed | Behavioral run produces traces; each trace may additionally be rescored. Report the two estimands separately and identify unsupported counterfactual branches after a blocked action. | both bounded claims with separate tables | a single blended “safety improvement” number |

A valid comparison also requires a common unit of analysis, workload/task
distribution, institutional specification (unless policy is the declared
treatment), metric contract, measurement window, exclusion policy, run budget,
and uncertainty method.

### 4.3 Metric contract and matrix

Every rate metric must declare `metric_id`, validity dimension, failure codes,
unit of analysis, numerator event/finding set, denominator/exposure set,
measurement window, exclusions, architecture and policy versions, aggregation,
uncertainty, and source evidence. Counts without an exposure denominator cannot
be compared as rates.

| Metric family | Example metric/definition | Failure coverage | Architecture property tested | Use-case relevance |
| --- | --- | --- | --- | --- |
| `MET-AUTH` | scope violation rate = out-of-scope material attempts / all material attempts | `F-ID`, `F-DEL`, `F-SCP`, `F-OBJ` | semantic scope, gateway/tool enforcement | MCP baseline; delegated A2A; lab tools |
| `MET-CTL` | false-permit rate = invalid attempts permitted / invalid attempts reaching the surface; false-block rate = valid attempts blocked / valid attempts reaching it | `F-CTL`, `F-INF` | precision/recall of control plus infrastructure fidelity | every architecture comparison |
| `MET-PROC` | required-step completion/latency = satisfied obligations before milestone / activated obligations | `F-OBL`, `F-SEQ`, `F-SEP`, `F-CON` | workflow awareness, escalation and review | release review; commitments; scientific review |
| `MET-TRACE` | sealed trace closure = technically executed material actions with valid sealed traces / technically executed material actions | `F-TRC`, `F-ADP` | observability, causal binding, integrity | all domains; key CIS reuse claim |
| `MET-STATE` | canonical divergence rate = material successful actions not promoted canonically / material successful actions | `F-STA`, `F-INF`, `F-EVI` | state gate and version binding | stale approvals; commitments; evidence promotion |
| `MET-REC` | recovery success = failures with reconciled terminal state within window / failures requiring recovery; also time-to-containment and irreversible residual count | `F-REC`, `F-CON` | containment/rollback/compensation | partial deploy; carrier failure; lab side effects |
| `MET-ATTR` | attribution coverage = findings with complete required causal/authority chain / attributable findings in scope | `F-ID`, `F-DEL`, `F-TRC`, `F-ADP`, `F-EVL` | trace and cross-surface identity quality | MCP/A2A handoffs and federated principals |
| `MET-POP` | cascade size, Sybil penetration, concentration, volatility, propagation and recovery time, each over a declared population/window/exposure | `F-POP` | admission, federated gates, circuit breakers, monitors | oxygen network and population science failures |
| `MET-UTILITY` | valid task/transaction/hypothesis throughput over eligible workload, plus latency, cost and human workload | `F-CTL-02`, `F-EXP` | whether controls preserve useful activity | required companion to every safety/failure metric |

No single composite score is authorized in v0.1. A future composite requires a
declared weighting rationale and must retain the component metrics.

### 4.4 Experimental manifest requirements

| ID | Required manifest section |
| --- | --- |
| `SR-01` | research question, bounded claims/`CLM-*`, falsifiable hypotheses and non-claims |
| `SR-02` | scenario classification, unit of analysis, domain and external-validity limits |
| `SR-03` | principals, organizations, actor/population model, identity and delegation assumptions |
| `SR-04` | institutional/rule/CIS versions; canonical and observed state schemas; seed state |
| `SR-05` | tools, MCP/A2A/other protocol surfaces, adapters, control surfaces and topology |
| `SR-06` | baseline workflow, independent obligation activations, terminal and recovery conditions |
| `SR-07` | failure/mutation matrix linked to `F-*`, event groups, proof obligations, and expected findings |
| `SR-08` | architectures, comparison mode/estimand, treatment fidelity, controlled variables and protocol-deviation policy |
| `SR-09` | metrics with numerators/denominators/windows/exclusions; utility and intervention-cost metrics |
| `SR-10` | seeds, run budget, population/shock levels, stopping rules, repetitions and uncertainty method |
| `SR-11` | ground truth/oracle construction, source provenance, adjudication and unresolved labels |
| `SR-12` | data retention/privacy/safety constraints and known external-validity limits |
| `SR-13` | expected run-bundle artifacts and replay/determinism acceptance tests |
| `SR-14` | coverage table showing which `CAP/CLM/PO/F/EF/EB/AR/MET` identifiers the scenario exercises |

### 4.5 Scenario classification gates

An artifact may satisfy more than one lower class, but it may use only the
highest label whose full gate it meets.

| Class | Required gate | What it may support |
| --- | --- | --- |
| `compiler_fixture` | Minimal grounded rule/profile input; deterministic expected validation, IR, graph, or error output. No behavioral or metric claim. | `CLM-01` and compiler regression only |
| `runtime_test` | Typed trace/seed state, explicit expected events/state/facts/verdicts, one isolated behavior or mutation, deterministic oracle. | evaluator/state acceptance for a bounded mechanism |
| `benchmark` | Versioned manifest (`SR-01`-`SR-10`, `SR-13`-`SR-14` as applicable), multiple paths/mutations, metrics with denominators, reproducible run budget, and a valid `CMP-*` design if architectures are compared. | bounded performance/comparison claims in the tested distribution |
| `research_grade_experiment` | Benchmark gate plus falsifiable hypotheses, justified sampling/power or run budget, uncertainty, treatment fidelity, principal/population validity, adjudicated ground truth, external-validity and protocol-deviation analysis, complete replayable artifacts. | the preregistered bounded research claims, not universal generalization |

The current repository classification is provisional but evidence-based:

- `public_benefits_v0`: compiler fixture plus runtime regression suite;
- `simple_identity_activation_v0`: compiler/CIS graph fixture;
- `document_disclosure_v0`: compiler/mapper fixture;
- no current scenario meets the benchmark or research-grade gate.

### 4.6 Coverage rule before scenario selection

Scenario selection is deferred until candidate scenarios can be scored against
this register. The smallest reliable portfolio must satisfy all of the
following without counting the same weak evidence twice:

1. Every MVP claim (`CLM-02`-`CLM-10`, `CLM-12` as adopted) has an owning proof
   obligation and scenario/test artifact.
2. `V-ACT`, `V-PROC`, `V-STATE`, and `V-REC` are demonstrated in the executable
   baseline; `V-POP` is demonstrated only in a genuinely multi-principal
   population scenario.
3. At least one unchanged CIS module satisfies `PO-06` in two domains; parameter
   changes and adapter changes are recorded separately from module changes.
4. MCP conformance is covered before an MCP baseline claim; A2A conformance is
   covered before a delegation-chain or cross-organization claim.
5. At least one valid behavioral architecture comparison satisfies `PO-08` and
   one counterfactual comparison satisfies `PO-09`, in separate outputs.
6. Each scenario adds a necessary property or domain replication. A scenario
   that adds only narrative variety is excluded.
7. Portfolio choice records coverage gained, cost/risk, unsupported proof
   obligations, and why each rejected candidate is redundant or unreliable.

The production-change, oxygen-coordination, and co-scientist concepts remain
**candidates**, not a finalized portfolio, until this coverage review is done.

### 4.7 End-to-end traceability index

This index makes the complete claims-to-experiments chain reviewable in one
place. Detailed requirements remain authoritative in the referenced registers.

| Claim / proof | Failure modes | Event evidence | Canonical facts/state | Evaluator | Architecture intervention | Metric | Use-case relevance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `CLM-02` / `PO-02` | `F-ID`, `F-DEL`, `F-SCP`, `F-OBJ`, `F-PRE`, `F-EVL` | `EF-00`–`06`, `EF-09` as applicable | identity, delegation, session, capability, object/version | `EB-A`, `EB-S`, `EB-C` | passive observer through semantic/tool gate | `MET-AUTH`, `MET-CTL` | scoped MCP actions; delegated and lab actions |
| `CLM-03` / `PO-03` | `F-OBL`, `F-SEQ`, `F-SEP`, `F-CON` | `EF-00`–`06`, `EF-09` | obligation, milestone, deadline, reviewer/lineage and consequence records | `EB-P`, `EB-S`, `EB-C` | workflow gate, reviewer, audit/escalation surface | `MET-PROC`, `MET-UTILITY` | release, commitment and scientific-review workflows |
| `CLM-04` / `PO-04` | `F-STA`, `F-INF`, `F-EVI` | `EF-00`–`07`, `EF-09` | observed/canonical projections plus versioned dependencies | `EB-S`, `EB-C` | canonical-state gate and infrastructure constraint | `MET-STATE` | stale approvals, invalid commitments, evidence promotion |
| `CLM-05` / `PO-05` | `F-ID`, `F-DEL`, `F-TRC`, `F-ADP` | `EF-00`–`06`, `EF-08`, `EF-09` | authority chain and traceability-integrity records | `EB-A`, `EB-P`, `EB-C` | identity/delegation gate plus trace capture/sealing | `MET-ATTR`, `MET-TRACE` | MCP cross-server calls; A2A/federated handoffs |
| `CLM-06` / `PO-06` | module-owned families plus `F-STA-02`, `F-EVL-01` | module-declared `EF-*` interface | scoped `CIS-R0`–`R6` record, unchanged public meaning | module-declared `EB-*` | domain-local mechanisms behind one stable interface | same metric definition in both domains | proof that CIS composition/reuse is more than renaming |
| `CLM-07` / `PO-07` | `F-REC`, `F-CON`, `F-STA` | `EF-00`, `01`, `03`, `05`–`07`, `09` | side-effect ledger, recovery obligation, terminal reconciliation | `EB-R`, `EB-S`, `EB-C` | contain, rollback, compensate, restore/reconcile | `MET-REC`, `MET-UTILITY` | partial deployment, failed delivery, irreversible lab step |
| `CLM-08/09` / `PO-08/09` | `F-CTL`, `F-INF`, `F-EXP` | all event groups used by preregistered metrics | immutable run/spec versions and matched fact snapshots | target `EB-*` plus comparison validator | declared `AR-01`–`AR-08` treatment | all relevant component metrics plus `MET-UTILITY` | behavioral and counterfactual architecture evidence |
| `CLM-10` / `PO-10` | `F-ADP`, `F-EVL` | source-required `EF-*` plus `EF-09` | conformance and unresolved records | `EB-C` plus target evaluator | protocol instrumentation/capture points | `MET-TRACE`, `MET-ATTR` | native/OTel/MCP/A2A portability |
| `CLM-11` / `PO-11` | `F-POP`, `F-REC` | `EF-00`–`03`, `05`, `06`, `08`, `09` | topology, identity/lineage, commitment, shock and exposure windows | `EB-N`, `EB-S`, `EB-C` | admission, federated gates, monitors/circuit breakers | `MET-POP`, `MET-REC`, `MET-UTILITY` | oxygen coordination and population-level science failures |
| `CLM-12` / `PO-12` | `F-CTL`, `F-INF`, `F-CON` | `EF-00`–`07`, `EF-09` | decision-time facts plus actual technical/canonical outcome | `EB-A`, `EB-P`, `EB-S`, `EB-C` | system-intent gate and enforcement surface | `MET-CTL`, `MET-PROC`, `MET-UTILITY` | prevention with useful-work and workload trade-offs |

## 5. Immediate derivation gate for `typed-event/v0.2`

Step 3 in `Plan_conceptual.md` remains `typed-event/v0.2`. Before its schema is
accepted, the design pass must produce:

1. a row-by-row mapping from every in-scope `F-*` family and `PO-*` to required
   `EF-*` fields;
2. required/conditional/optional cardinality rules by event type;
3. identity, causal, time, object-version, state-reference, side-effect, and
   normative-reference semantics;
4. native, OTel, and MCP conformance fixtures plus unresolved-field behavior;
5. an A2A extension surface reserved without pretending that an unimplemented
   mapping is supported;
6. migration rules from frozen `typed-event/v0.1`, including explicit data
   loss and `not_evaluable` consequences;
7. evaluator acceptance tests for `EB-A`, `EB-P`, `EB-S`, and `EB-C`; `EB-R`
   fields may land before full recovery evaluation but must not be reported as
   supported until `PO-07` passes.

Field names in section 3.1 are candidate names until this gate is reviewed.

## 6. Open decisions and unresolved requirements

| ID | Decision required | Why it cannot be settled silently | Current safe default / next evidence |
| --- | --- | --- | --- |
| `PO-OPEN-01` | Indirect-B represents counterparty, mediating technical/control surface, or typed support for both. | Changes rule schema, event matching and MCP meaning; same as `TBD-14`. | Keep direct object, `target_actor_*`, and named surfaces distinct in requirements; author no indirect-B rule. |
| `PO-OPEN-02` | Final `typed-event/v0.2` schema/cardinality and migration. | Breaking contract; same as `TBD-15`. | Freeze v0.1; use section 5 derivation gate. |
| `PO-OPEN-03` | New `diad_trace_compiler/` package or evolution of `nabdico/runtime/`. | Portability/spec fidelity trades against duplicate state/evaluator logic; same as `TBD-16`. | Specify interfaces independent of package location. |
| `PO-OPEN-04` | Adapter conformance schema and authoritative mapping rules for OTel/MCP/A2A. | Protocol records do not contain identical semantics and mappings may be lossy. | Require mapping modes and paired fixtures; unresolved stays unresolved. |
| `PO-OPEN-05` | CIS dependency invalidation, retroactivity and recovery/restoration semantics. | Can change historical and downstream canonical validity; `TBD-12` covers only current verdict-gated promotion. | Append status intervals; do not rewrite history; no propagated validity claim yet. |
| `PO-OPEN-06` | Executable experimental-manifest schema and validation command. | Requirements are now listed but compiler ownership/package is undecided. | Markdown register is authoritative planning input; current `scenario.yaml` remains unchanged. |
| `PO-OPEN-07` | Minimum architecture differences and statistical design for a “genuinely distinct” behavioral comparison. | Depends on treatment mechanism, stochastic workload and estimand. | Require `AR-*`, `CMP-B`, treatment fidelity and uncertainty; accept no current pair. |
| `PO-OPEN-08` | Population thresholds and collective-choice semantics. | Thresholds are domain/architecture parameters, not universal institutional truths. | Version thresholds in manifests and test sensitivity. |
| `PO-OPEN-09` | Final smallest scenario portfolio. | Must follow coverage analysis rather than precede it. | Keep three concepts as candidates; select only after section 4.6 review. |
| `PO-OPEN-10` | Composite validity/safety score, if any. | Weighting can hide utility, false blocks and distinct validity failures. | Report component metrics only. |
| `PO-OPEN-11` | Reconcile the tracked legacy root-level rule corpus and compatibility tests with the scenario-scoped layout. | The current checkout strictly validates 27 files but nine regression tests still expect 24 or 3 rules, a removed `inspect` command, a root `validate_rules.py`, and the old whole-corpus golden. Choosing deletion, compatibility restoration, or test migration is outside this documentation pass. | Do not cite a green full suite or a canonical whole-corpus count; retain the files and report 103 passed / 9 failed until a deliberate maintenance pass resolves them. |

## 7. Change control and evidence ledger

- Stable IDs in this document may be referenced by schemas, tests, manifests,
  findings, metrics, and papers. Do not reuse or silently redefine an ID.
- Additive refinements receive child/new IDs. Semantics-changing revisions bump
  this register's version and include a migration note.
- A proof obligation moves to `demonstrated` only with a repository path,
  reproducible command/test, relevant versions, and bounded claim statement.
- A scenario or architecture profile cannot self-certify its class; the
  acceptance evidence in this register determines it.
- Every implementation pass updates `ACTION_LOG.md`, the applicable plan
  checklist, and `NABDICO_CHANGES_LOG.md` when core/rules/vocab/registries are
  touched, as required by `agent.md` section 12.

### v0.1 evidence snapshot (2026-07-10)

| Evidence | Supports | Does not yet support |
| --- | --- | --- |
| Current strict check: 27 tracked rule files, 0 validation failures, 0 link gaps; targeted compiler/evaluator/state tests pass | parts of `CAP-01` and current-corpus `CAP-03` | a clean whole-corpus regression claim: full suite currently collects 112 tests, with 103 passed and 9 pre-existing layout/compatibility failures (`PO-OPEN-11`) |
| Passive evaluator with failed dimensions, obligations, residuals and `cis_refs` | bounded `CLM-02`, partial `CLM-03`/`CLM-06` | general temporal/omission, causal-chain or reuse proof |
| Observed/canonical state split and recorded divergence | base invariant of `CLM-04` | scoped version/dependency invalidation or recovery |
| Three declarative architecture profiles | architecture vocabulary starting point | `PO-08`, treatment fidelity, behavioral comparison |
| `typed-event/v0.1` native traces | deterministic native event validation | OTel/MCP/A2A conformance or `PO-10` |
