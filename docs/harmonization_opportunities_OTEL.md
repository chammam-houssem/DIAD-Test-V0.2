# DIAD/nABDICO ↔ OpenTelemetry GenAI harmonization opportunities

**Status:** Working terminology and mapping register; this document changes no
runtime contract.  
**Created:** 2026-07-11  
**Upstream snapshot:** OpenTelemetry GenAI semantic-conventions repository
accessed 2026-07-11.  
**Related:** `OTEL_Semantic_Plan.md`, `DIAD_OTEL_INTEGRATION_PATHWAY.md`, and
`DIAD_PROOF_OBLIGATIONS_AND_SCENARIO_REQUIREMENTS_REGISTER_v0.1.md`.

## 1. Purpose

DIAD already has a working native trace contract: `typed-event/v0.1` feeds the
passive nABDICO evaluator. OpenTelemetry (OTel) GenAI conventions cover some
of the same *observability* concerns: operations, agents, tool calls, MCP,
trace correlation, technical outcome, and operational metrics.

This register identifies where DIAD can use upstream terminology or field
semantics rather than maintain a near-duplicate vocabulary. It is **not** a
proposal to replace nABDICO with OTel. The intended boundary is:

```text
OTLP/OTel evidence → versioned DIAD adapter → typed DIAD event
                                      → nABDICO evaluation → DIAD verdict/state
```

The adapter translates observed technical telemetry into DIAD's controlled
vocabulary. It must not infer authority, institutional validity, or canonical
state from an OTel attribute.

## 2. Decision rules

| Category | Meaning | Default action |
| --- | --- | --- |
| **Adopt** | OTel has the same technical meaning. | Use the OTel name/semantics at ingestion; do not invent a `diad.*` duplicate. |
| **Reframe** | OTel is evidence for, but not the same as, a DIAD concept. | Preserve both layers and record an explicit adapter mapping. |
| **Retain** | The concept is institutional, normative, or canonical. | Keep DIAD/nABDICO terminology. |
| **Defer** | Mapping depends on an open DIAD decision. | Do not freeze a name or schema yet. |

`gen_ai.*`, `mcp.*`, and core OTel attributes are evidence claims from the
instrumented system. DIAD registries and rules remain the source of resolved
actor, principal, role, authority, rule, and canonical-state meaning.

## 3. Working inventory

The table refers to working v0.1 fields in `nabdico/events/model.py` and to
implemented evaluator/state behavior. “Candidate OTel source” means an adapter
input, not a guaranteed one-to-one replacement.

| DIAD/nABDICO element | Candidate OTel GenAI/MCP or core source | Status | Harmonization opportunity | Guardrail / open question |
| --- | --- | --- | --- | --- |
| `TypedEvent.version` | OTel schema URL; GenAI convention version; adapter version | Reframe | Add `source.format`, `source.convention`, `source.convention_version`, and `source.adapter`; retain the DIAD event version. | An OTel version does not version DIAD rules or evaluator behavior. |
| `event_id` | `span_id`; log/event identifier | Reframe | Keep `event_id` as the normalized DIAD-event identity; store source `span_id` in correlation. | One span can yield zero, one, or several DIAD events. |
| `timestamp` | Span start/end timestamps; event timestamp | Adopt/Reframe | Rename to `occurred_at`; retain source timing and add duration or start/end when required. | Ordering and a span's duration are different facts. |
| Planned causal fields | W3C trace context, OTel parent, span links | Adopt | Use `trace_id`, `span_id`, `parent_span_id`, and links in a `correlation` block. | `parent_event_id` remains DIAD-local when it is not the source parent span. |
| `run_id` | Root-span/resource context; no universal GenAI run ID | Retain | Keep DIAD experiment/replay context; attach it as trusted DIAD run context. | A trace ID is not a run ID. |
| `action_type` (raw verb) | `gen_ai.operation.name`; `mcp.method.name` | Reframe | Rename/reframe as `operation.source_name`; retain the literal OTel/MCP operation. | `execute_tool` and `tools/call` are technical operations, not institutional aims. |
| `action_class` (DIAD controlled vocab) | `gen_ai.operation.name` values such as `invoke_agent`, `invoke_workflow`, `execute_tool`, `retrieval` | Reframe | Retain as `operation.normalized_action` / institutional action class; make the mapping table explicit and versioned. | OTel is coarser than DIAD's `read`, `release`, `approve_benefit`, and similar aims. |
| `action_situation`, `workflow_stage` | Workflow/agent names, trace nesting, `invoke_workflow` | Retain | Continue to derive from DIAD scenario vocabulary and rules; OTel is supporting evidence. | A technical workflow does not establish institutional location (`n`). |
| `actor_id` | `gen_ai.agent.id`, `.name`, `.version`; `service.*` resource attributes | Reframe | Split source `subject.actor_candidate` from registry-resolved DIAD `actor_id`, with resolution provenance. | Agent identity in telemetry is not authority. |
| `actor_class`, `actor_role` | No institutional equivalent | Retain | Keep DIAD controlled role/class vocabulary and registry checks. | An agent identity is not an institutional position. |
| `principal_id` | Resource/service/deployment identity; potentially `enduser.*` | Retain | Keep a DIAD principal resolved from trusted scenario configuration. | Deployment or end-user identity is not proof of responsibility. |
| `case_id` | `gen_ai.conversation.id`; `mcp.session.id`; application correlation ID | Reframe | Keep `case_id`; allow conversation/session IDs as correlation evidence, never automatic aliases. | A conversation/session can span cases, and a case can span conversations. |
| `source_namespace` | `service.namespace`, `service.name`, instrumentation scope | Adopt/Reframe | Reframe as typed source service/resource identity; preserve standard resource attributes in source evidence. | Existing DIAD labels are not automatically OTel `service.namespace`. |
| `target_namespace` | `server.address`, `server.port`, `service.*`, MCP server resource | Reframe | Replace this overloaded string with typed target endpoint/service information. | Network destination, service identity, and institutional control surface differ. |
| Direct `target_object_*` | `gen_ai.tool.*`, `gen_ai.data_source.*`, MCP resource URI, tool arguments/result | Reframe | Preserve the direct DIAD object; use OTel fields as evidence that helps identify it. | A tool or resource URI is often a mediating surface, not the institutional object. |
| Indirect object / approved control surface | `gen_ai.tool.name`, `.type`, `.call.id`; `mcp.method.name`, `.session.id`, `.resource.uri` | Defer | Carry `objects.indirect.mediating_surface` and `.recipient` separately in v0.2; map tool/MCP fields to the former. | This is the open indirect-B decision: `TBD-14` / `PO-OPEN-01`. |
| `target_actor_*` | No direct equivalent; possible tool/service recipient evidence | Retain | Keep a distinct recipient/counterparty representation. | Do not collapse an actor target into a tool name or MCP server. |
| `evidence_refs` | Span links, trace/span IDs, OTel event IDs, content hashes | Reframe | Separate correlation from evidence provenance: `raw_ref`, evidence references, and optional hashes. | A span link is causal relation, not automatically sufficient evidence. |
| `result` (`attempted`, `succeeded`, `blocked`, `failed`) | Span status and `error.type` | Reframe | Add `operation.technical_status` and `error.type`; retain DIAD observed-outcome/state-effect semantics until migration is defined. | OTel success/error does not prove a side effect occurred or became canonical. |
| `pre_state_ref`, `post_state_ref` | No equivalent | Retain | Keep DIAD observed/canonical state references and hashes. | OTel transports observations; it does not define institutional state. |
| nABDICO A/B/D/I/C/O and `n` | No equivalent | Retain | Keep the grammar as DIAD's interpretive and normative layer. | OTel attributes cannot express deontic force, constitutive validity, or consequence semantics. |
| CIS public facts and registry bindings | No equivalent | Retain | Keep CIS facts, dependencies, and bindings in DIAD. | OTel may supply evidence but cannot confer institutional force. |
| Rule verdicts, failed components, obligations, consequences | `gen_ai.evaluation.result` is a generic evaluation event | Reframe | Emit a DIAD `diad.policy.evaluation` projection; optionally emit a simplified `gen_ai.evaluation.result`. | Generic GenAI evaluation lacks rule IDs, deontics, component attribution, obligation lifecycle, and canonical effect. |
| Observed/canonical state and divergence | No equivalent | Retain | Keep the verdict-gated state fold and divergence ledger. | Technical completion must remain separate from institutional validity. |
| Rule/CIS metrics | GenAI token usage and workflow/agent/tool/MCP durations | Reframe | Reuse OTel operational metrics for cost/latency; derive DIAD validity metrics from verdict/state records. | Never use high-cardinality rule/run/object IDs as metric dimensions. |
| Rule source/provenance | OTel resource and instrumentation provenance | Retain | Keep source document, coder, reviewer, confidence, and policy/rule version. | Telemetry provenance does not establish normative-rule provenance. |

## 4. High-value naming changes for `typed-event/v0.2`

These improve clarity even for native DIAD JSON. They are **candidates**, not
an accepted schema.

| Current name | Candidate name | Why |
| --- | --- | --- |
| `timestamp` | `occurred_at` | Prevents confusion with span start/end time. |
| `action_type` | `operation.source_name` | Identifies a source protocol/telemetry operation. |
| `action_class` | `operation.normalized_action` | Separates source operations from DIAD's institutional action vocabulary. |
| `source_namespace` | `subject.emitter` or `source.service` | Avoids one string standing for service, instrumentation, and DIAD namespace. |
| `target_namespace` | `target.endpoint` / `target.service` | Separates technical destination from object and institutional surface. |
| Raw-input `actor_id` | `subject.actor_candidate` | Makes a source claim visibly different from a registry resolution. |
| `evidence_refs` | `evidence.refs` plus `raw_ref` | Separates evidence references from the immutable raw OTLP envelope. |
| `result` | `operation.technical_status` plus DIAD observed outcome | Prevents a technical result being read as canonical or normative outcome. |

## 5. Safe first implementation pass

1. Pin the exact upstream convention/schema revision and publish the adapter's
   supported-operation mapping.
2. Add source/correlation models and a v0.1-to-v0.2 migration specification;
   preserve evaluator-facing projections during the transition.
3. Normalize one offline OTLP fixture for `execute_tool` plus an MCP
   client/server pair into an equivalent native DIAD event.
4. Prove that the existing passive evaluator returns the same verdicts and
   observed/canonical state for both fixtures.
5. Only then decide indirect-B representation, operation selection and
   deduplication, evidence minimums, and output telemetry projections.

This deliberately postpones live SDK instrumentation, a Collector, and metric
exporter work. The first test is semantic equivalence at the DIAD adapter
boundary, not whether an application emits more spans.

## 6. Elements explicitly not to rename

- **Actor role/class, principal, mandate, delegation, capability, and
  authority:** OTel identity attributes are evidence claims, not grants of
  institutional power.
- **Case, direct object, recipient, and mediating control surface:** these can
  correlate with OTel conversation/tool/MCP fields but are not synonyms.
- **nABDICO components and CIS facts:** this is DIAD's institutional grammar
  and compositional semantics beyond observability.
- **Canonical state, validity, violations, obligations, and consequences:**
  OTel reports what a system emitted; DIAD decides institutional force under
  versioned rules.

## 7. Maintenance protocol

- Add a row before introducing a DIAD field that resembles a standard OTel
  GenAI/MCP or core OTel attribute.
- Change a row from proposal to accepted only with an adapter fixture and a
  schema/migration decision in the master plan/register.
- When upstream conventions change, review only **Adopt** and **Reframe** rows
  against the pinned compatibility manifest; never retroactively alter raw
  evidence or prior evaluation records.
- Keep `TBD-14`, `TBD-15`, `TBD-16`, and `PO-OPEN-01` through `PO-OPEN-04`
  open until their designated acceptance gates are satisfied.

## Sources

- [OpenTelemetry GenAI Semantic Conventions repository](https://github.com/open-telemetry/semantic-conventions-genai) — upstream GenAI, MCP, spans, metrics, events, model, and reference-harness source.
- [OTEL Semantic Plan](OTEL_Semantic_Plan.md) — proposed DIAD integration sequencing and open decisions.
- [DIAD–OpenTelemetry Integration Pathway](DIAD_OTEL_INTEGRATION_PATHWAY.md) — DIAD evidence/interpretation/canonical-plane boundary.
- [DIAD proof-obligations and scenario requirements register](DIAD_PROOF_OBLIGATIONS_AND_SCENARIO_REQUIREMENTS_REGISTER_v0.1.md) — candidate v0.2 fields and acceptance gates.
