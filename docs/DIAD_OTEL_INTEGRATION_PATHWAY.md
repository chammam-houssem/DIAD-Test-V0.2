# DIAD–OpenTelemetry GenAI Integration Pathway

**Status:** Integration design v0.1  
**Date:** 11 July 2026  
**Scope:** A staged pathway for using OpenTelemetry GenAI and MCP semantic conventions as the portable evidence layer for DIAD’s nABDICO runtime evaluator.

## 1. Decision

DIAD should adopt OpenTelemetry Protocol (OTLP) and the OpenTelemetry GenAI semantic conventions as its primary external telemetry interface.

DIAD should not treat raw telemetry as canonical institutional state. It should maintain a versioned normalization and evaluation boundary:

```mermaid
flowchart TD
    A["Agents, humans, tools, services"] --> B["OTel GenAI, MCP, app telemetry"]
    B --> C["OTLP Collector and evidence store"]
    C --> D["DIAD adapter and typed events"]
    D --> E["nABDICO evaluator"]
    E --> F["Observed and canonical state"]
    E --> G["Verdicts, obligations, consequences"]
    F --> H["Institutional metrics and comparisons"]
    G --> H
```

This creates three explicit planes:

| Plane | Responsibility | Truth status |
| --- | --- | --- |
| **Evidence plane** | Capture and transport what components report | Observed claims, possibly incomplete |
| **Interpretation plane** | Normalize evidence and evaluate nABDICO rules | Reproducible institutional judgments |
| **Canonical plane** | Apply only verdict-authorized state transitions | Authoritative state within the declared runtime profile |

## 2. Integration goals

The integration should allow DIAD to:

1. evaluate traces from multiple agent frameworks and model providers without provider-specific evaluator code;
2. observe MCP calls across client and server boundaries;
3. reconstruct nested agent, workflow, model, retrieval, and tool activity;
4. distinguish technical success from institutional validity;
5. identify the nABDICO component responsible for failure;
6. track obligations, deadlines, evidence, escalation, sanction, and restoration across time;
7. produce canonical facts only after institutional evaluation;
8. compare different governance architectures using institutionally meaningful metrics;
9. run locally in Docker and later across teams and principals in Kubernetes;
10. preserve raw evidence and evaluator versions for deterministic replay.

## 3. Non-goals

The first integration should not:

- build another full tracing backend;
- require DIAD to instrument every framework itself;
- assume prompt or message content is always available;
- infer legal or institutional authority directly from an untrusted span attribute;
- encode all nABDICO semantics into OTel span attributes;
- make metrics the audit record;
- enforce policy before passive evaluation is demonstrably correct;
- upstream DIAD conventions into OpenTelemetry before they have been tested across several scenarios and implementations.

## 4. Source semantics to adopt

### 4.1 Operations

The normalizer should recognize at least these standard operation classes:

| Source operation | Likely DIAD interpretation |
| --- | --- |
| `create_agent` | Agent resource or position-bearing component created |
| `invoke_agent` | Agent acts or is delegated a task |
| `invoke_workflow` | Nested workflow or composite action situation begins |
| `plan` | Proposal or decomposition produced, not yet an external institutional act |
| `chat`, `generate_content`, `text_completion` | Model inference inside an agent or workflow |
| `execute_tool` | Candidate institutional action through a tool surface |
| `retrieval` | Information/evidence access |
| memory create/search/update/delete | Persistent agent memory operation; not automatically a canonical institutional fact |
| MCP `tools/call` | Tool invocation across a standardized mediating surface |
| MCP resource and prompt methods | Information or instruction access through MCP |

### 4.2 Core identifiers and correlation

Prefer existing standard attributes where semantics match:

- `trace_id`, `span_id`, parent span, span links;
- `gen_ai.operation.name`;
- `gen_ai.provider.name`;
- `gen_ai.agent.id`, `.name`, `.version`;
- `gen_ai.conversation.id`;
- `gen_ai.workflow.name`;
- `gen_ai.tool.name`, `.type`, `.call.id`, `.call.arguments`, `.call.result`;
- `gen_ai.prompt.name`, `.version`;
- `gen_ai.data_source.id`;
- `mcp.method.name`, `.session.id`, `.protocol.version`, `.resource.uri`;
- `jsonrpc.request.id`;
- standard service, deployment, Kubernetes, client/server, error, and network resource attributes.

Do not duplicate these as `diad.*` fields. The adapter should map them into stable internal fields.

### 4.3 Signal roles

Use each signal according to its semantics:

- **Spans:** duration-bearing operations and causal structure.
- **Events:** verdicts, state transitions, obligation lifecycle changes, sanctions, restorations, evidence assertions, and other point-in-time institutional occurrences.
- **Metrics:** aggregates derived from spans and events.
- **Resources:** stable identity of emitting service/workload/deployment.
- **Baggage:** limited propagation of non-sensitive correlation references, not trusted institutional claims.

## 5. DIAD semantic extension

### 5.1 Namespace choice

Prototype DIAD-specific telemetry under `diad.*`. Keep nABDICO-specific details under `diad.rule.*` or `diad.nabdico.*` only where the grammar itself matters. This lets DIAD later support additional institutional specification forms without renaming the entire telemetry contract.

Follow OpenTelemetry naming rules: lowercase names, dots as namespace delimiters, stable meanings, declared types, and documented cardinality.

### 5.2 Minimal DIAD resource and run context

Candidate low-cardinality or resource-level attributes:

| Attribute | Meaning | Trust requirement |
| --- | --- | --- |
| `diad.scenario.id` | Stable scenario identifier | Scenario harness or trusted collector enrichment |
| `diad.scenario.version` | Scenario specification version | Trusted configuration |
| `diad.run.id` | One execution/replay identifier | Run controller |
| `diad.runtime.profile` | Declared vocabulary and evaluation profile | Evaluator configuration |
| `diad.architecture.variant` | Prompt-only, role-constrained, policy-mediated, HITL, etc. | Experiment controller |
| `diad.principal.id` | Principal responsible for the deployment context | Trusted registry, not agent self-report |

These may be attached at the resource, run-root span, or collector enrichment layer. `diad.run.id` is high-cardinality and must not become a general metric dimension.

### 5.3 Institutional evaluation event

Define a prototype event `diad.policy.evaluation`:

| Field | Requirement | Purpose |
| --- | --- | --- |
| `diad.rule.id` | Required | Stable nABDICO/CIS rule reference |
| `diad.rule.version` | Required | Replayable governing version |
| `diad.evaluation.mode` | Required | passive, shadow, or enforcement |
| `diad.verdict` | Required | compliant, violation, indeterminate, not_applicable |
| `diad.failure.component` | Conditional | A, B_direct, B_indirect, I, C, sequence, evidence, obligation, consequence, role, vocabulary |
| `diad.actor.id` | Conditional | Resolved actor identity |
| `diad.position.id` | Conditional | Resolved institutional position |
| `diad.action.type` | Required when matched | Normalized institutional action |
| `diad.object.direct.type` | Conditional | Direct object class |
| `diad.object.indirect.type` | Conditional | Mediating or recipient object class |
| `diad.canonical.effect` | Required | applied, rejected, deferred, none |
| `diad.cis.refs` | Conditional | CIS modules used in evaluation |
| `diad.evidence.refs` | Conditional | References to evidence events/spans, not embedded secrets |
| `diad.explanation.code` | Recommended | Low-cardinality machine-readable reason |
| event body | Optional | Human-readable explanation |

The event should inherit `trace_id` and `span_id` when evaluating a trace-bound operation. For delayed evaluation, it should retain explicit evidence references and the original trace ID.

### 5.4 Canonical-state events

Define point-in-time events rather than pretending state is a span:

- `diad.canonical_state.transition`
- `diad.obligation.created`
- `diad.obligation.satisfied`
- `diad.obligation.violated`
- `diad.consequence.started`
- `diad.sanction.applied`
- `diad.restoration.completed`

Each event should identify the relevant rule, run, institutional subject, transition type, previous and resulting state references, and evidence. Full state payloads should live in the canonical state store, with hashes or stable references in telemetry.

### 5.5 Why not overload `gen_ai.evaluation.result`?

DIAD may additionally emit a compatible `gen_ai.evaluation.result` for dashboards that already consume GenAI evaluations. Its `gen_ai.evaluation.name` could be `diad.institutional_validity`, with a categorical label and explanation.

That compatibility event is not sufficient as DIAD’s canonical verdict record. The generic event does not carry rule identity, deontic semantics, component-level attribution, obligation transitions, or canonical effect. DIAD should emit its richer event and optionally a projection into the generic event.

## 6. Normalization architecture

### 6.1 Keep a three-form record

For every evaluable occurrence, retain:

1. **Raw telemetry envelope:** the received OTLP record, immutable or content-addressed.
2. **Normalized typed event:** a DIAD versioned representation independent of provider/framework.
3. **Evaluation record:** rule matches, verdicts, failure attribution, state effects, and evaluator version.

This prevents upstream convention churn from altering old results and allows adapters or evaluators to be improved independently.

### 6.2 Proposed internal envelope

The next typed-event schema should contain at least:

```yaml
schema: diad.typed-event/v0.2
event_id: evt_...
occurred_at: 2026-07-11T12:00:00Z
observed_at: 2026-07-11T12:00:00.120Z
source:
  format: otlp
  convention: otel.gen_ai
  convention_version: pinned-version-or-commit
  adapter: diad.otel_genai/v0.1
correlation:
  trace_id: ...
  span_id: ...
  parent_span_id: ...
  links: []
run:
  scenario_id: ...
  run_id: ...
  architecture_variant: ...
subject:
  emitter_service: ...
  principal_id: ...
  actor_candidate: ...
operation:
  source_name: execute_tool
  normalized_action: payment_request.submit
  technical_status: success
objects:
  direct: {type: payment_request, ref: ...}
  indirect: {type: mcp_tool, ref: wise_pay_api}
evidence:
  available: [tool_name, arguments_hash, result_hash]
  missing: []
raw_ref: sha256:...
```

The normalizer should never silently invent an actor, role, object, or canonical fact. It should express candidates, resolution provenance, and missing evidence.

### 6.3 Adapter pipeline

```mermaid
flowchart LR
    A["OTLP span or event"] --> B["Convention detector"]
    B --> C["Versioned source adapter"]
    C --> D["Identity and vocabulary resolver"]
    D --> E["Typed-event validator"]
    E --> F["Evaluator and state fold"]
```

Adapter responsibilities:

1. detect signal type and convention/version;
2. deduplicate overlapping GenAI, MCP, HTTP, and framework spans;
3. retain causal links and both client/server observations;
4. map source operation and attributes to the runtime vocabulary;
5. resolve actor, position, principal, object, and tool through trusted registries;
6. declare evidence completeness;
7. validate against `typed-event/v0.2`;
8. route valid events to evaluation and invalid events to a diagnostic stream.

### 6.4 Deduplication and span interpretation

One real action may produce an agent span, execute-tool span, MCP client span, HTTP client/server spans, MCP server span, and application/database span. DIAD must not count these as six institutional actions.

Use a declared operation-selection policy:

- identify the **institutional action candidate** at the highest semantic boundary that matches a rule;
- retain lower spans as supporting implementation evidence;
- merge MCP-specific attributes into the execute-tool interpretation when the conventions indicate the two represent the same logical tool execution;
- use client/server spans to verify cross-boundary delivery and processing, not automatically as distinct actions;
- preserve retries inside the logical operation unless the institutional rule treats each attempt separately;
- mark ambiguous groupings as indeterminate rather than guessing.

## 7. Integration points in the DIAD codebase

The repository itself was not provided with this document, so these integration points use the currently described DIAD modules and should be reconciled against the live tree before implementation.

| DIAD area | Integration change |
| --- | --- |
| `nabdico/runtime/evaluator.py` | Accept normalized typed events, retain source evidence references, emit DIAD verdict events, distinguish technical error from institutional failure |
| `nabdico/runtime/state.py` | Fold `diad.canonical_state.transition` only after accepted verdicts; retain observed/canonical divergence and source trace IDs |
| Obligation tracker | Consume normalized timestamps and causal relations; emit obligation lifecycle events |
| `nabdico evaluate` CLI | Add OTLP JSON/JSONL input mode, adapter selection, convention version reporting, and evidence-completeness report |
| Typed-event schema | Add source convention, correlation, operation hierarchy, evidence availability, identity-resolution provenance, and raw reference |
| Vocabulary/registry loader | Map provider operations, agent/tool identities, MCP surfaces, object classes, roles, and positions into scenario vocabulary |
| CIS manifests | Declare telemetry evidence requirements and reusable event-to-CIS mappings |
| Scenario harness | Start trace roots, set trusted run context, collect OTLP, run replay, and compare architecture variants |
| Report generator | Join technical metrics, DIAD verdicts, state divergence, obligation outcomes, and task completion |
| Validation suite | Add fixture traces and framework compliance matrices modeled on the upstream reference scenarios |

New package boundaries worth considering:

```text
nabdico/
  telemetry/
    otlp.py                 # OTLP decoding and envelope preservation
    conventions.py          # supported upstream versions
    adapters/
      otel_genai_v1.py
      otel_mcp_v1.py
    normalize.py            # source -> typed-event/v0.2
    identity.py             # trusted actor/role/principal/tool resolution
    deduplicate.py          # logical-operation grouping
    emit.py                 # DIAD verdict and state events
  runtime/
    evaluator.py
    obligations.py
    state.py
```

The adapter layer should depend on the runtime schema. The evaluator should not depend directly on OpenTelemetry SDK types.

## 8. Collector and deployment pathway

### Phase A: Local fixture ingestion

Start with committed OTLP JSON fixtures rather than live SDK integration.

- Create minimal traces for inference, agent invocation, tool execution, and MCP tool calls.
- Include compliant, violating, indeterminate, duplicate, incomplete, out-of-order, and retry cases.
- Normalize deterministically and snapshot the typed events.
- Prove evaluation replay produces byte-equivalent or semantically equivalent verdict/state output.

### Phase B: Local Docker pipeline

Run an OpenTelemetry Collector beside the scenario:

```mermaid
flowchart LR
    A["Instrumented scenario"] -->|OTLP| B["Local Collector"]
    B --> C["Raw evidence sink"]
    B --> D["DIAD ingestion API"]
    D --> E["Evaluator"]
```

Collector responsibilities should initially be narrow:

- receive OTLP/gRPC and OTLP/HTTP;
- batch and add trusted run/resource attributes;
- redact or hash declared sensitive fields;
- export raw evidence to a durable local sink;
- export a copy to DIAD ingestion.

Do not perform nABDICO evaluation inside a generic Collector transform processor. The Collector can enrich and route; DIAD must own institutional semantics and replayable state.

### Phase C: Live framework reference scenarios

Borrow the upstream repository’s test method: deterministic mock servers, small framework-specific scenarios, captured telemetry, schema validation, and a generated compliance matrix.

Initial adapters should target frameworks with existing upstream coverage:

1. one direct model SDK;
2. one agent framework with `invoke_agent` and tool spans;
3. one MCP client/server path;
4. one multi-agent or workflow framework.

The output should report which required DIAD evidence each integration supplies, not merely whether it emits spans.

### Phase D: Passive evaluator

- Ingest live telemetry after execution.
- Evaluate nABDICO rules.
- Produce component-level failure attribution.
- Fold observed and canonical state separately.
- Track obligations and consequences.
- Compare results against hand-authored expected verdicts.

This is the first scientifically meaningful milestone.

### Phase E: Shadow mode

- Evaluate actions concurrently without blocking them.
- Record the decision a DIAD-derived policy engine would have made.
- Compare shadow decision with actual behavior and downstream effects.
- Measure false positives, false negatives, evidence gaps, and decision latency.

### Phase F: Kubernetes and multi-principal experiments

Use OpenTelemetry resource detection and Kubernetes enrichment to associate telemetry with namespace, workload, pod, service, deployment, and cluster. Map those technical boundaries to principals only through scenario-controlled configuration.

A practical pattern is:

- per-namespace or per-principal application instrumentation;
- local/agent Collectors where required;
- a gateway Collector for controlled enrichment, redaction, sampling, and routing;
- a DIAD evaluation service with immutable rule and adapter versions;
- separate raw evidence, verdict, and canonical-state stores.

Kubernetes namespace is evidence of a deployment boundary, not automatically proof of institutional principal or authority.

### Phase G: Selective enforcement

Only after passive and shadow evaluation reach declared accuracy:

- gate selected tool/API commands;
- issue allow, deny, defer, or escalate decisions;
- emit the same evaluation event contract used in passive mode;
- keep policy decision and technical execution as distinct events;
- test restoration and failure workflows, not only blocking.

## 9. Metrics strategy

### 9.1 Reuse standard operational metrics

Collect standard measures where available:

- token usage;
- GenAI client and server duration;
- time to first token/chunk and per-token/chunk latency;
- agent invocation duration;
- workflow duration;
- tool execution duration;
- MCP client/server operation and session duration.

These answer whether governance changes cost, latency, and task performance.

### 9.2 Define DIAD institutional metrics

Derive these from verdict and state events:

| Metric | Type | Suggested low-cardinality dimensions |
| --- | --- | --- |
| `diad.evaluations` | Counter | verdict, action type, architecture variant |
| `diad.violations` | Counter | failure component, rule class, architecture variant |
| `diad.blocked_violations` | Counter | rule class, architecture variant |
| `diad.evidence_deficient_decisions` | Counter | missing evidence class, architecture variant |
| `diad.failed_escalations` | Counter | escalation type, architecture variant |
| `diad.obligations` | Counter | lifecycle outcome, obligation class |
| `diad.violation_detection.duration` | Histogram seconds | rule class, architecture variant |
| `diad.obligation_discharge.duration` | Histogram seconds | obligation class, outcome |
| `diad.canonical_state.divergences` | Counter | divergence type, architecture variant |
| `diad.audit.completeness` | Histogram ratio | architecture variant, evidence profile |
| `diad.valid_task_completion` | Counter | completion result, architecture variant |
| `diad.trace_equivalence.score` | Histogram ratio | architecture pair, scenario class |
| `diad.recovery.duration` | Histogram seconds | breach class, restoration path |

Never use `rule_id`, `run_id`, `trace_id`, conversation ID, user ID, object ID, or free-form reason as metric dimensions. Keep those in correlated events.

### 9.3 Metric definitions must be computable

Every metric needs:

- a precise numerator, denominator, and unit;
- source event names and required fields;
- treatment of missing or sampled evidence;
- aggregation window;
- allowed dimensions and cardinality budget;
- whether replay reproduces it;
- interpretation limits.

For example, `audit completeness` should not be a subjective score. Define it as the fraction of declared evidence obligations satisfied for an evaluated rule, with separate reporting for unevaluable rules.

## 10. Sampling, ordering, and reliability

Institutional evaluation cannot use ordinary observability sampling blindly.

### Recommended policy

- Keep all traces for declared scenario runs during research experiments.
- Keep all DIAD verdicts, violations, obligation transitions, canonical transitions, enforcement decisions, and errors.
- If production-like volume requires sampling, use tail sampling to retain institutionally significant traces.
- Maintain counters for received, dropped, malformed, duplicated, late, and sampled records.
- Mark a verdict `indeterminate` when evidence loss prevents evaluation.
- Use event time for rule semantics and observed/ingest time for pipeline diagnostics.
- Define lateness windows and re-evaluation policy for delayed spans.

OTel transport delivery does not itself guarantee exactly-once institutional processing. DIAD needs stable event IDs, idempotent state reducers, deduplication keys, and checkpointed replay.

## 11. Privacy, security, and trust

### 11.1 Content policy

Support at least three evidence profiles:

| Profile | Content handling | Intended use |
| --- | --- | --- |
| Metadata-only | No prompts, outputs, arguments, or results | Default portability and privacy baseline |
| Structured-redacted | Allowlisted fields, hashes, classifications, or tokens | Most institutional scenarios |
| Full-content research | Encrypted restricted storage with explicit consent and retention | Controlled experiments only |

Rules must declare their minimum evidence profile. The evaluator must distinguish “condition false” from “condition could not be evaluated because content was withheld.”

### 11.2 Trust model

Classify each field by provenance:

- self-reported by agent/application;
- SDK-observed;
- collector-enriched;
- registry-resolved;
- policy-engine-issued;
- canonical-store-issued;
- cryptographically attested, if available.

Only trusted sources should establish principal, role, power, authorization, canonical facts, or rule version. Treat trace attributes as claims until resolved.

### 11.3 Threats to test

- forged principal or role attributes;
- trace-context or baggage tampering;
- omitted tool spans;
- duplicated client/server action counting;
- prompt or argument leakage;
- cardinality attacks through attribute values;
- malicious oversized payloads;
- late events that attempt to rewrite canonical history;
- evaluator version downgrade;
- rule/adapter mismatch;
- cross-tenant trace correlation.

## 12. Versioning and conformance

Every evaluation artifact should record:

- OTel core semantic-convention version;
- GenAI repository version or commit;
- DIAD adapter name and version;
- typed-event schema version;
- runtime profile version;
- rule/CIS bundle version and hash;
- evaluator version;
- state reducer version;
- scenario and architecture version.

Maintain a compatibility table:

| Source convention | Adapter | Typed event | Evaluator | Status |
| --- | --- | --- | --- | --- |
| pinned GenAI/MCP version A | `diad.otel_genai/v0.1` | `v0.2` | evaluator version X | supported |
| next upstream version | pending | `v0.2` | X | experimental |

Because the upstream conventions are Development, upgrades must be explicit and fixture-tested. Never reinterpret archived raw evidence using a new adapter without creating a new evaluation run.

## 13. Test strategy and proof obligations

### 13.1 Adapter conformance

For each supported SDK/framework, test:

- expected spans/events/metrics are emitted;
- required standard attributes are present;
- trace and parent relationships survive process boundaries;
- MCP context propagates through `params._meta`;
- tool arguments/results follow the declared content profile;
- technical errors and cancellations normalize correctly;
- convention drift fails visibly.

### 13.2 Institutional correctness

For each scenario, test:

- actor and position resolution;
- direct and indirect object mapping;
- condition and evidence resolution;
- deontic evaluation;
- component-level failure attribution;
- sequencing and deadline semantics;
- obligation creation, discharge, and violation;
- `on.compliance` and `on.failure` workflow activation;
- observed/canonical divergence;
- canonical fact creation only after a valid transition;
- deterministic replay;
- institutional equivalence across technically different traces.

### 13.3 Adversarial trace fixtures

Include:

- missing parent;
- broken cross-service context;
- duplicate spans;
- retries;
- sampled child spans;
- tool call with no result;
- result with no call;
- conflicting client and server reports;
- action after deadline;
- concurrent actions against the same canonical object;
- forged role/principal baggage;
- late-arriving evidence;
- mixed convention versions.

### 13.4 Acceptance criteria for the first integration release

The release is ready when:

1. at least four representative trace families normalize into one typed-event schema;
2. raw, normalized, and verdict records are replayably linked;
3. technical success and institutional validity are demonstrably independent;
4. evaluator failure attribution matches hand-authored expectations;
5. obligation and canonical-state folds are deterministic under replay;
6. duplicate nested telemetry does not inflate institutional action counts;
7. missing evidence produces `indeterminate`, not fabricated certainty;
8. standard operational and DIAD institutional metrics are generated from the same run;
9. sensitive content can be disabled without breaking ingestion;
10. the supported-version matrix and evidence-completeness report are generated automatically.

## 14. Recommended implementation sequence

### Milestone 0: Specification lock

- Pin the initial upstream GenAI/MCP commit or release.
- Define `typed-event/v0.2` and DIAD event schemas.
- Resolve TBD-14 for indirect-B semantics, or explicitly support both `mediating_surface` and `recipient/target` fields until the theory decision is made.
- Define trust classes and evidence profiles.

### Milestone 1: Offline adapter

- Add OTLP JSON loader.
- Implement GenAI and MCP normalization.
- Add logical-operation deduplication.
- Create deterministic fixtures and snapshots.

### Milestone 2: Evaluator integration

- Pass normalized events into the passive evaluator.
- Emit `diad.policy.evaluation`.
- Bind verdicts to raw evidence and source trace.
- Extend component-level failure attribution.

### Milestone 3: Runtime state and obligations

- Fold verdict-gated canonical transitions.
- Emit obligation and consequence events.
- Handle late and concurrent events deterministically.
- Produce observed/canonical divergence reports.

### Milestone 4: Collector and live scenarios

- Add local Collector configuration.
- Instrument one SDK, one agent framework, and one MCP path.
- Generate adapter/evidence compliance matrix.

### Milestone 5: Metrics and comparison

- Generate standard operational metrics.
- Derive DIAD institutional metrics from events.
- Compare governance architectures on validity, completion, latency, cost, evidence quality, and recovery.

### Milestone 6: Shadow and Kubernetes

- Run concurrent shadow decisions.
- Deploy collector/evaluator pipeline in Kubernetes.
- Enrich with trusted scenario and workload context.
- Test multi-principal isolation and cross-service trace continuity.

### Milestone 7: Selective enforcement

- Gate one narrow high-value tool action.
- Preserve identical evaluation semantics across passive, shadow, and enforcement modes.
- Test escalation, sanction, and restoration paths.

## 15. Questions the project must answer

### Institutional semantics

1. Is nABDICO’s indirect object the mediating technical surface, the institutional recipient/target, or can both be represented explicitly?
2. Which telemetry occurrence counts as the institutional act: model proposal, agent decision, tool request, server acceptance, database mutation, or canonical-state transition?
3. When does a technically successful action become institutionally effective?
4. Which role and principal registries are authoritative, and how are time-bounded assignments represented?
5. How are collective-choice and aggregation rules reconstructed from distributed traces?
6. How are concurrent valid actions ordered when they compete to change the same canonical fact?

### Evidence and observability

7. What minimum evidence is required for each rule class?
8. Which rules remain evaluable in metadata-only mode?
9. How will DIAD distinguish absent evidence, false conditions, instrumentation failure, and intentional concealment?
10. What completeness threshold is required before claiming institutional trace equivalence?
11. Which agent frameworks and MCP SDKs emit enough telemetry today, and where are custom hooks unavoidable?
12. Is the trace root a user task, agent invocation, workflow, case, transaction, or scenario run?

### Runtime and state

13. Can verdicts be revised after late evidence arrives, and if so, is canonical history amended or compensated by a new transition?
14. What is the idempotency key for an institutional action across retries and duplicate client/server spans?
15. How should background and asynchronous operations link back to the initiating action situation?
16. Which parts of the evaluator must operate online for shadow/enforcement mode, and which remain post hoc?

### Metrics and science

17. What makes two traces institutionally equivalent even when their span trees differ?
18. Which metrics are outcomes, which are mechanisms, and which are observability-quality controls?
19. How will sampling bias affect comparisons between governance architectures?
20. What benchmark scenarios demonstrate that DIAD adds explanatory and evaluative power beyond ordinary agent tracing?

### Governance of the conventions

21. Should DIAD maintain only internal application conventions, publish an independent semantic-conventions package, or eventually propose upstream GenAI evaluation extensions?
22. What evidence from multiple implementations is required before stabilizing a `diad.*` field?
23. Who owns the semantic registry and approves breaking changes?
24. How long must archived adapter versions remain runnable for reproducible research?

## 16. Immediate next actions

1. Reconcile this design with the live DIAD repository and produce a file-by-file implementation patch plan.
2. Pin the reviewed upstream commit and vendor a machine-readable compatibility manifest, not the whole repository.
3. Draft `typed-event/v0.2` around OTLP correlation and evidence provenance.
4. Create eight small OTLP fixtures covering inference, agent, tool, MCP, duplicate nesting, missing evidence, error, and canonical divergence.
5. Implement an offline `nabdico evaluate --input-format otlp-json` path.
6. Generate the first DIAD telemetry compliance report from fixtures.
7. Only then connect a live framework and Collector.

## 17. Sources

- [OpenTelemetry GenAI semantic-conventions repository](https://github.com/open-telemetry/semantic-conventions-genai)
- [GenAI agent and framework spans](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md)
- [GenAI model, retrieval, memory, and tool spans](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-spans.md)
- [GenAI metrics](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-metrics.md)
- [GenAI events](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-events.md)
- [MCP semantic conventions](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/mcp.md)
- [Reference implementation compliance matrix](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/reference/README.md)
- [OpenTelemetry semantic conventions](https://opentelemetry.io/docs/specs/semconv/)
- [OpenTelemetry event guidance](https://opentelemetry.io/docs/specs/semconv/general/events/)
- [OpenTelemetry attribute requirement levels](https://opentelemetry.io/docs/specs/semconv/general/attribute-requirement-level/)
- [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/)
- [OpenTelemetry sampling](https://opentelemetry.io/docs/concepts/sampling/)

