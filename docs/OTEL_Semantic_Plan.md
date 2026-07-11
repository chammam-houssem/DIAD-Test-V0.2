# OTEL Semantic Plan — integrating the OpenTelemetry GenAI semantic conventions

**Created:** 2026-07-11 · **Status:** integration plan v0.1 (adopted work plan;
open decisions marked). **Sources:** repository analysis of
[open-telemetry/semantic-conventions-genai](https://github.com/open-telemetry/semantic-conventions-genai)
(fetched 2026-07-11) and
[`DIAD_OTEL_INTEGRATION_PATHWAY.md`](DIAD_OTEL_INTEGRATION_PATHWAY.md)
(integration design v0.1, 11 July 2026). **Companions:**
[`Plan_conceptual.md`](Plan_conceptual.md), [`Plan_technical.md`](Plan_technical.md),
[`DIAD_PROOF_OBLIGATIONS_AND_SCENARIO_REQUIREMENTS_REGISTER_v0.1.md`](DIAD_PROOF_OBLIGATIONS_AND_SCENARIO_REQUIREMENTS_REGISTER_v0.1.md).
**Governing manual:** `agent.md`.

> **How to use this document (binding on the orchestrator agent).**
> Same ledger convention as the two plans: tick a checkbox only when verifiably
> done; append a dated `✔ / ◐ / ✗` note; never delete items; log every pass in
> `ACTION_LOG.md` (and `NABDICO_CHANGES_LOG.md` when `nabdico/` core, rules,
> vocab, or registries are touched). See `agent.md` §12.

---

## 1. Why this plan exists

OpenTelemetry has split GenAI semantic conventions into a **dedicated
repository** (`open-telemetry/semantic-conventions-genai`) that now covers
exactly the surfaces DIAD needs to observe: agent creation/invocation,
workflows, planning, tool execution, model inference, **and MCP client/server
calls with cross-process context propagation**. This is the opportunity: DIAD's
plans already declare OTel/OTLP the preferred ingestion path
(`Plan_technical.md` §1, §9) and `typed-event/v0.2` is the next master-sequence
item (`Plan_conceptual.md` §9 item 3, TBD-15) — but both were written before a
concrete upstream contract existed to bind against. The pathway document
supplies the architecture (evidence / interpretation / canonical planes,
adapter pipeline, phased rollout). This plan reconciles all three against the
**live tree** and turns them into a checkable work plan.

The division of labor between the three documents:

| Document | Role |
| --- | --- |
| `DIAD_OTEL_INTEGRATION_PATHWAY.md` | Architecture and doctrine (planes, trust model, phases A–G, open questions) — **design reference, not a ledger** |
| **This plan** | Repo-verified analysis + the checkbox work plan the orchestrator executes |
| `Plan_conceptual.md` / `Plan_technical.md` | Master ledgers; items here roll up into §9 item 3 (conceptual) and §2/§10 (technical) |

---

## 2. Upstream repository analysis (verified 2026-07-11)

### 2.1 What the repo is

- A **standalone extension** of the core OpenTelemetry semantic conventions,
  managed with Weaver against the core registry; `docs/` (human-readable),
  `model/` (YAML source of truth), `reference/` (compliance harness),
  `templates/registry/`, `policies/check/`.
- **Maturity: everything relevant is `Development` status. There is no tagged
  release yet** (~573 commits, active issue traffic). Consequence: we must pin
  a commit, never track `main` (pathway §12; Milestone 0).

### 2.2 What it defines that DIAD needs

**Spans (operations).** `create_agent`, `invoke_agent` (CLIENT for remote
services *and* INTERNAL for in-process frameworks — LangChain, CrewAI),
`invoke_workflow`, `plan`, `execute_tool`, plus model-inference spans
(`chat`, `generate_content`, `text_completion`), embeddings, and retrieval.
Key attributes confirmed present: `gen_ai.operation.name`,
`gen_ai.provider.name`, `gen_ai.agent.{id,name,description,version}`,
`gen_ai.conversation.id`, `gen_ai.request.model`, `gen_ai.tool.name`,
`gen_ai.usage.{input,output}_tokens`, `error.type`, `server.address/port`.

**MCP conventions.** CLIENT and SERVER span pair per call;
`mcp.method.name` (required), `mcp.session.id`, `mcp.protocol.version`;
`gen_ai.tool.name` / `gen_ai.prompt.name` conditionally required; **context
propagation through `params._meta`** (W3C `traceparent`/`tracestate` + baggage,
unprefixed) so the server span parents onto the client trace. This is precisely
the cross-boundary observation the baseline scenario's MCP surfaces need.

**Events.** `gen_ai.client.inference.operation.details` (full request detail;
message content is **opt-in** and flagged as sensitive) and
`gen_ai.evaluation.result` (`gen_ai.evaluation.name` required;
`score.label`/`score.value` conditional; `explanation` recommended).

**Metrics.** `gen_ai.client.token.usage`, `gen_ai.client.operation.duration`,
time-to-first-chunk / per-chunk latency, server-side duration/TTFT/TPOT, and —
important for architecture comparison — `gen_ai.workflow.duration`,
`gen_ai.invoke_agent.duration`, `gen_ai.execute_tool.duration`, MCP operation
and session durations.

**Reference harness.** 30+ instrumented libraries (OpenAI, Anthropic, Bedrock,
Vertex, LangChain, LlamaIndex, CrewAI, Pydantic AI, AutoGen, OpenAI Agents,
Google ADK, …), each with a small `scenario.py` run against a **deterministic
local mock server**, producing per-library `data.json` compliance artifacts
aggregated into a support matrix across 11 span types. This test method is
directly reusable as DIAD's adapter-conformance harness (pathway Phase C,
§13.1) and as the model for P1 graduation's "paired MCP fixtures."

### 2.3 Findings that shape our design

1. **Content is opt-in upstream** (`gen_ai.tool.call.arguments/.result`,
   inference messages). The pathway's *metadata-only default* evidence profile
   (§11.1) is therefore not merely a privacy choice — it is what real-world
   telemetry will look like. Every rule must declare a minimum evidence
   profile, and `indeterminate` (not fabricated certainty) is the verdict when
   content was withheld.
2. **The duplication problem is real and confirmed.** One logical tool call can
   legitimately emit an `invoke_agent` internal span, an `execute_tool` span,
   an MCP CLIENT span, and an MCP SERVER span. The dedup/operation-selection
   policy (pathway §6.4) is a hard prerequisite for institutional action
   counting, not a nice-to-have.
3. **Agent identity is self-reported.** `gen_ai.agent.id/name` come from the
   instrumented application. The pathway's trust-class model (§11.2) is
   mandatory: trace attributes are *claims* until resolved through the
   scenario's actor/principal registries.
4. **`gen_ai.evaluation.result` cannot carry DIAD verdicts** (no rule id,
   deontic, component attribution, canonical effect) but is a viable
   *projection target* for dashboards, with
   `gen_ai.evaluation.name = diad.institutional_validity` (pathway §5.5).
5. **No stable release** means convention drift is expected. The compatibility
   manifest + fixture-tested upgrades (pathway §12) go in from day one.

---

## 3. Gap analysis against the two plans

| Plan commitment | Where | What upstream provides | Remaining DIAD work |
| --- | --- | --- | --- |
| `typed-event/v0.2` causal fields (`trace_id`, `span_id`, `parent_event_id`, `session_id`, `tool_call_id`, …) | Conceptual §4, §9 item 3; TBD-15 | Native `trace_id`/`span_id`/parent/links; `mcp.session.id`; `gen_ai.tool.call.id`; `gen_ai.conversation.id` | Adopt OTel field semantics instead of inventing; DIAD-only fields remain (`mandate_id`, `delegation_id`, `capability_id`, `policy_version`, `rule_refs`, `cis_refs`, observed/canonical state refs) |
| OTel-first ingestion, adapters "entirely missing" | Technical §2 (gap table), §9 | Concrete span/event/metric contracts + fixture method to adapt from | Build `nabdico/telemetry/` adapter layer (WP-4) |
| MCP tool surfaces as indirect objects | Conceptual §2 item 1 (TBD-14) | `mcp.*` + `gen_ai.tool.*` attributes give a concrete representation of the *mediating surface* | Theory decision still open — see §4.1 |
| Architecture-comparison cost/latency metrics | Conceptual §4; Technical §8 | `gen_ai.{workflow,invoke_agent,execute_tool}.duration`, token usage, MCP durations | Reuse as operational metrics; derive `diad.*` institutional metrics from verdict/state events only (pathway §9) |
| "Same findings from OTel-derived and native events" | Technical §11 (DoD), §12 | Deterministic mock-server fixture method | Paired-fixture equivalence tests (WP-3, WP-8) |
| P1 graduation blocked on session/mandate ids on events | Conceptual §9 item 2b note | `mcp.session.id` + correlation fields | Unblocked by WP-2 (typed-event/v0.2) |

**Net assessment:** upstream supplies the *evidence-plane vocabulary* DIAD was
planning to specify itself, plus a proven conformance-test method. It does
**not** supply institutional semantics (rules, verdicts, obligations, canonical
state) — that boundary stays entirely DIAD-owned, which is exactly the pathway's
plane separation. The opportunity is real but bounded: adopt correlation and
operation semantics, never let raw telemetry become canonical state.

---

## 4. Decisions

### 4.1 Settled by this plan (adopting the pathway's recommendations)

- **D-1. Pin, don't track.** Pin one upstream commit; vendor a machine-readable
  compatibility manifest (convention version ↔ adapter ↔ typed-event ↔
  evaluator), not the repository. Upgrades are explicit, fixture-tested passes.
- **D-2. Three-form record.** Raw OTLP envelope (content-addressed) →
  normalized typed event → evaluation record. Reprocessing archived evidence
  with a new adapter always creates a new evaluation run.
- **D-3. No `diad.*` duplication of standard attributes.** Map
  `gen_ai.*`/`mcp.*`/resource attributes into internal fields; `diad.*` is
  reserved for what upstream cannot express (rule identity, verdicts,
  obligations, canonical effects, scenario/run context).
- **D-4. Richer-event-plus-projection.** Canonical verdict record is the
  `diad.policy.evaluation` event (pathway §5.3); an optional
  `gen_ai.evaluation.result` projection is a compatibility output only.
- **D-5. Fixtures before frameworks.** No live SDK or Collector work until
  offline OTLP-JSON fixtures normalize, evaluate, and replay deterministically
  (pathway Phases A→B ordering).
- **D-6. Evidence profiles from day one.** Metadata-only / structured-redacted
  / full-content-research, with per-rule minimum-profile declarations and
  `indeterminate` semantics for withheld content.

### 4.2 Still open — do not silently resolve

- **TBD-14 (indirect B).** Upstream makes the *mediating surface* concretely
  representable (`mcp.*`, `gen_ai.tool.*`), which strengthens the
  concept-note reading, but the pathway's own hedge stands: `typed-event/v0.2`
  should carry **both** `objects.indirect.mediating_surface` and
  `objects.indirect.recipient` until the theory decision is made. Surface to
  the user at WP-2.
- **TBD-16 (packaging).** The pathway's `nabdico/telemetry/` subpackage (§7)
  effectively argues for **evolving `nabdico/`** rather than a fresh
  `diad_trace_compiler/` package: the evaluator, two-tier state, obligation
  tracker, and CLI already exist there, and the adapter layer depends only on
  the typed-event schema (never the reverse). **Recommendation: adopt
  `nabdico/telemetry/`.** This is a recommendation, not a resolution — confirm
  with the user before WP-4 creates the package.
- **Institutional-act selection** (pathway Q2): which span in the
  agent→tool→MCP→HTTP stack is *the* institutional action candidate. WP-5
  implements the declared operation-selection policy; the default (highest
  semantic boundary matching a rule, lower spans as supporting evidence) is a
  profile setting, not hardcoded.

---

## 5. Work plan

Ordered; each item names its plan/register cross-references. WP-1–WP-3 are the
critical path to `typed-event/v0.2` acceptance (`PO-OPEN-02`, `PO-OPEN-04`).

- [ ] **WP-1. Specification lock.** Pin the upstream commit; record it plus the
  core semconv version in a vendored `nabdico/telemetry/conventions.py` (or
  YAML) compatibility manifest with the table shape from pathway §12. Include
  the exact attribute lists relied on (operations, MCP, events, metrics) so
  drift fails visibly in tests. *(Pathway M0; D-1.)*
- [ ] **WP-2. Draft `typed-event/v0.2`.** Extend the v0.1 model
  (`nabdico/events/model.py`, currently a flat 20-field envelope) toward the
  pathway §6.2 shape: `source` (format/convention/version/adapter),
  `correlation` (trace/span/parent/links), `run`, `subject` (with
  `actor_candidate` vs resolved actor — trust classes), `operation`
  (source name / normalized action / technical status), `objects`
  (direct + **dual indirect** per TBD-14 hedge), `evidence`
  (available/missing), `raw_ref`; plus the DIAD-only fields from
  Conceptual §4 (`mandate_id`, `delegation_id`, `capability_id`,
  `policy_version`, `rule_refs`, `cis_refs`, state refs). Map every field to a
  `PO/F/EB` need per the register gate; define v0.1 migration; **surface
  TBD-14 and the schema for user acceptance before freezing** (`PO-OPEN-02`,
  `PO-OPEN-04`; Conceptual §9 item 3; Technical §10 step 2).
- [ ] **WP-3. Offline OTLP-JSON fixtures (eight).** Inference, agent
  invocation, tool execution, MCP client/server pair, duplicate nesting,
  missing evidence, technical error, canonical-divergence case. Committed
  OTLP JSON, deterministic normalization snapshots, replay equivalence
  asserted byte-for-byte or semantically with a declared comparator.
  *(Pathway Phase A / M1; feeds Technical §11 DoD last item.)*
- [ ] **WP-4. Adapter layer `nabdico/telemetry/`.** `otlp.py` (decode +
  envelope preservation), `adapters/otel_genai_v1.py`, `adapters/otel_mcp_v1.py`,
  `normalize.py` (→ typed-event/v0.2), `identity.py` (registry-resolved actor/
  principal/tool; trust classes), routing invalid events to a diagnostic
  stream, never silently dropped. Adapter depends on the runtime schema; the
  evaluator never imports OTel types. **Blocked on TBD-16 confirmation (§4.2).**
- [ ] **WP-5. Deduplication / operation selection.** `deduplicate.py`
  implementing the declared policy: institutional-action candidate at the
  highest rule-matching semantic boundary; merge MCP attributes into the
  logical tool execution; client/server pairs verify delivery, don't double
  count; retries collapse unless the rule says otherwise; ambiguous groupings
  → `indeterminate`. Test against the duplicate-nesting fixture.
- [ ] **WP-6. Evaluator integration.** `nabdico evaluate
  --input-format otlp-json` (adapter selection, convention-version report,
  evidence-completeness report); pass normalized events to the existing
  passive evaluator; bind verdicts to `raw_ref` and source trace ids.
  *(Pathway M2; Technical §2 CLI row.)*
- [ ] **WP-7. DIAD verdict and state events.** `emit.py` producing
  `diad.policy.evaluation` (pathway §5.3 field table) and the canonical-state/
  obligation lifecycle events (§5.4), inheriting trace/span context when
  trace-bound; optional `gen_ai.evaluation.result` projection (D-4). Full
  state payloads stay in the canonical store; telemetry carries hashes/refs.
- [ ] **WP-8. Equivalence + compliance report.** Paired-fixture test: the same
  institutional findings from OTel-derived and hand-written DIAD events
  (Technical §11 last DoD item); auto-generated supported-version matrix and
  per-source evidence-completeness report (pathway §13.4 items 8–10). This is
  also the unblock evidence for **P1 graduation** (paired MCP fixtures).
- [ ] **WP-9. Adversarial fixture suite.** Missing parent, broken cross-service
  context, duplicate spans, retries, sampled children, call-without-result,
  result-without-call, conflicting client/server reports, post-deadline
  action, forged role/principal baggage, late evidence, mixed convention
  versions (pathway §13.3). Verdict on evidence loss is `indeterminate`.
- [ ] **WP-10. Metrics derivation.** Reuse standard operational metrics
  (durations, tokens) as the cost/latency side of architecture comparison;
  derive `diad.*` institutional metrics **only** from verdict/state events,
  with the pathway §9.2 dimension and cardinality rules (never `rule_id`,
  `run_id`, object ids as dimensions) and §9.3 computability contract for each
  metric definition.
- [ ] **WP-11 (deferred). Live pipeline.** Local Docker Collector (Phase B),
  one SDK + one agent framework + one MCP path with compliance matrix
  (Phase C), then shadow/Kubernetes/enforcement (Phases E–G) strictly after
  passive correctness. Do not start before WP-8 is green.

### Sequencing against the master plans

WP-1→WP-2 **is** Conceptual §9 item 3 (`typed-event/v0.2`) executed through the
OTel lens; WP-3–WP-8 deliver the Technical-plan adapter/OTel column and its
final DoD item; WP-8 unblocks P1 graduation and the baseline scenario's paired
fixtures (Conceptual §5). Nothing here reorders the master sequence — it
concretizes items 3–5.

---

## 6. Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Upstream is Development-status with no release; attribute renames likely | D-1 pinning + compatibility manifest + drift-failing tests (WP-1) |
| Nested telemetry inflates institutional action counts | WP-5 declared selection policy + duplicate-nesting fixture |
| Self-reported identity treated as authority | Trust classes in WP-4 `identity.py`; registries are the only source of principal/role/power |
| Content withheld in real deployments breaks rule evaluation | Evidence profiles (D-6); per-rule minimum profile; `indeterminate` verdicts |
| Convention upgrade silently reinterprets archived evidence | D-2 three-form record; new adapter ⇒ new evaluation run |
| Scope creep into building a tracing backend / instrumenting frameworks | Non-goals in pathway §3; WP-11 hard-gated on WP-8 |

---

## 7. Open questions carried forward

The pathway §15 question list (24 items) remains the standing research agenda.
The ones this plan forces to a head first: Q1 (indirect B — at WP-2), Q2
(institutional-act selection — at WP-5), Q7–Q9 (minimum evidence per rule
class, metadata-only evaluability, absent-vs-false-vs-concealed — at WP-2/WP-9),
Q14 (idempotency key across retries/duplicates — at WP-5).
