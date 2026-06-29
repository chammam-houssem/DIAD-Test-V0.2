# DIAD Sandbox — Technical MVP Roadmap

## A five-phase build where each phase ships a stable layer the next one builds on

*Draft v0.1 — engineering plan*

| Field | Value |
| :---- | :---- |
| Scope | The smallest end-to-end system that proves nABDICO can parse rules, map them, evaluate traces, run in containers, and observe multi-agent interaction. |
| Scenario | Public-benefits eligibility (single scenario throughout the MVP). |
| Build principle | The evaluation/trace-reconstruction substrate is the product. Each phase delivers a *completed, usable* layer; later phases extend it without rewriting it. |
| Anti-rework rule | The schema (the IR + event contract) is frozen early and versioned. Everything downstream binds to it through interfaces, never to internal representations. |

---

## How the phases lock together

```
Phase 1  SCHEMA + PARSER + FOLDERS      → the typed foundation everything binds to
   │        (rules, IR, vocab, registries, validation)
   ▼
Phase 2  MAP LAYER (INA mapper)         → reads/writes the same models as Phase 1
   │        (React map ⇄ YAML, bound to one model)
   ▼
Phase 3  TRACE → nABDICO EVALUATION     → consumes events, produces verdicts
   │        (event-sourced state, rule index, evaluation loop, metrics)
   ▼
Phase 4  DOCKER + TELEMETRY             → produces real events into the Phase-3 evaluator
   │        (containers, OTel capture, normaliser, no out-of-band path)
   ▼
Phase 5  AGENT COMMUNICATION + TOOLS    → exercises the whole stack with real agents
            (inter-agent bus, tool gateway, multi-principal isolation)
```

The dependency direction is one-way. Phase 2 reads Phase 1's models; Phase 3 reads events shaped by Phase 1's contract; Phase 4 emits those events; Phase 5 generates the actions that become events. Nothing later forces a change earlier **provided the schema is frozen in Phase 1** — which is why Phase 1 carries disproportionate design weight.

---

## The one decision that prevents all rework: freeze two contracts in Phase 1

Two artifacts, defined in Phase 1, are the seams every later phase plugs into. If these are stable, later phases extend rather than rewrite.

1. **The nABDICO IR (`CompiledRule`)** — the engine-agnostic compiled form of a rule: guard, norm/constitution, consequence, state effect, failure-attribution map, metric bindings. The map layer (P2) renders it; the evaluator (P3) executes it; the policy-engine adapters (P5) emit from it.
2. **The typed event contract** — the shape of every observed action. The evaluator (P3) consumes it; the telemetry normaliser (P4) produces it; the agent/tool gateway (P5) is the source of it.

Both are pydantic models with explicit `version` fields. Treat a change to either as a breaking change with a migration, not an edit. Everything else is allowed to churn freely.

---

## Phase 1 — Parser, schema, and the repository skeleton

**Goal:** A frozen, validated representation of nABDICO rules, plus the folder structure the whole project lives in. After this phase you can write a rule in YAML, have it parsed, type-checked against controlled vocabularies, and lowered to the IR — with clear errors when it is malformed.

### What you build

- **The repository scaffold** (`scripts/scaffold.py`) generating the canonical layout:
  ```
  diad-sandbox/
  ├── profile/nabdico-runtime-v0.1.yaml      # the active profile declaration
  ├── vocab/                                 # controlled vocabularies (the only source of class names)
  │   ├── actor_classes.yaml   actor_roles.yaml
  │   ├── object_types.yaml    direct_object_kinds.yaml   object_classes.yaml
  │   ├── action_classes.yaml  condition_classes.yaml     consequence_classes.yaml
  ├── rules/{constitutional,collective_choice,operational}/   # one rule per file
  ├── registries/{actor_registry,object_registry,capability_registry}.yaml
  ├── scenarios/public_benefits_v0/{scenario.yaml,seed_state.yaml}
  ├── architectures/{passive_v0,shadow_v0,active_enforcement_v0}.yaml
  ├── events/{event_schema.yaml,traces/}
  ├── evaluation/{metrics_profiles/,reports/}
  └── templates/                             # rule templates (never hand-type the skeleton)
  ```
- **The frontend compiler passes**, each independently testable:
  1. **Load & parse** — YAML → pydantic Rule AST. Structural errors (missing required fields, malformed C) fail here with a source line reference.
  2. **Resolve & link** — bind A/B/I/C names against `vocab/` and `registries/`; expand component-level nesting (a named condition like `valid_approval_exists` becomes a reference to the constitutive rule that defines it); link vertical nesting (monitored ↔ consequential) through O.
  3. **Type-check & profile-conform** — reject deontic operators outside the allowed set; reject features the declared profile does not support; require `iad_rule_type`, provenance, and a **decomposed C** (activation vs execution).
- **The IR lowering pass** — Rule AST → `CompiledRule`. This is the artifact to get right; it is the seam for Phases 2, 3, and 5.
- **The CLI** — `nabdico compile | check` (replay/report come in Phase 3).
- **The rule set itself** — the public-benefits rules (8 regulative PBE-01..08 + 2 constitutive: scoped session, valid approval), each with full provenance.

### Stack delivered (carries forward unchanged)

| Concern | Choice | Why it doesn't get reworked |
| :---- | :---- | :---- |
| Language | Python 3.12 | Everything server-side is Python; no second runtime introduced later. |
| Models / validation | pydantic v2 | The IR and event contract are pydantic; later phases import them. |
| Rule surface | YAML | The map layer round-trips YAML; agents' institutions are YAML-initialised. |
| Packaging | `nabdico/` library + `cli.py` | P3 runtime and P5 adapters import this library, not a fork of it. |
| Tests | pytest, golden-file per pass | Each pass tested in isolation — the property that makes the compiler tractable. |

### Module layout (the seam everything imports)
```
nabdico/
├── registries/        # versioned: actor, object, action, condition, capability
├── frontend/
│   ├── load.py         # YAML → Rule AST
│   ├── resolve.py      # name resolution, nesting expansion/linking
│   └── typecheck.py    # profile conformance, deontic + provenance checks
├── ir/
│   ├── model.py        # CompiledRule + sub-models (THE frozen contract)
│   └── lower.py        # Rule AST → CompiledRule
├── events/
│   └── model.py        # typed event contract (THE other frozen contract)
└── cli.py              # compile | check
```

### Done when
- The compiler accepts the 10 rules and **rejects** a rule with an undecomposed C, a missing `iad_rule_type`, or missing provenance — with a useful error.
- Every rule lowers to a `CompiledRule` and round-trips YAML → AST → IR deterministically.
- `nabdico check` runs clean in CI on the full rule set.

### Hand-off to Phase 2
A versioned `CompiledRule` model and a populated `vocab/` + `registries/`. Phase 2 renders these; it does not redefine them.

---

## Phase 2 — The map layer (INA / institutional mapper)

**Goal:** A visual layer over the Phase-1 models. A policy researcher sees actors, objects, and transactions as an interactive map (IAD/NAAS-style), and — because the map and the YAML are bound to *one model* — editing the map edits the specification. Think "n8n for institutions," not a form.

### What you build

- **A read-path first**: render the existing rule set and registries as a graph. Nodes are actors (A), objects (B, split into direct/indirect), and statements; edges are nesting links and transaction flows. This proves the binding before you allow editing.
- **A model server** — a thin FastAPI layer exposing the Phase-1 library: parse, validate, lower, and (new) serialise an edited graph back to YAML. The map never talks to YAML directly; it talks to this server, which owns the one model. This is what keeps map and spec from diverging.
- **The editing path** — create statements on the canvas, decompose each into its nABDICO elements, draw connections between statements (horizontal / vertical / component-level nesting). On save, the server runs the *same* Phase-1 validation, so an invalid map is an invalid spec, caught identically.
- **The B object inspector** — the contribution made visible: selecting a B node lets you set object_type (direct → file/database/tool + properties; indirect → actor_class/role). This is where the object-oriented design surfaces in the UI.

### Stack delivered

| Concern | Choice | Forward-compatibility |
| :---- | :---- | :---- |
| UI | React + a node/graph lib (React Flow or similar) | Pure client; talks only to the model server's JSON API. |
| Model server | FastAPI wrapping the Phase-1 `nabdico` library | Reuses P1 validation verbatim — no second copy of the rules logic. |
| Transport | JSON over HTTP; YAML remains the on-disk source of truth | The same FastAPI app becomes the tool/registry service shim in P4/P5. |
| Layout | nested-graph model mirroring nABDICO nesting | The same graph data later powers the runtime population view (Tempo/Jaeger), so the visual vocabulary is established once. |

### Anti-rework note
The map produces and consumes **only** the Phase-1 models. If you are tempted to give the map its own data format, stop — that divergence is the classic source of rework. One model, two views (YAML and canvas).

### Done when
- The map renders the full public-benefits rule set with correct A/B/D/I/C/O decomposition and nesting edges.
- An edit on the canvas serialises to YAML that `nabdico check` accepts (or rejects with the same errors as hand-edited YAML).
- A direct vs indirect B is settable and round-trips.

### Hand-off to Phase 3
No new contract — Phase 2 only added a view and a server over Phase 1. Phase 3 imports the same library.

---

## Phase 3 — Traces to nABDICO evaluation (the core engine)

**Goal:** The thing that makes DIAD *DIAD*. Given a trace of typed events, reconstruct canonical state, match events to rules, produce verdicts, attribute failures to institutional dimensions, and emit metrics. At this point there are no agents and no containers yet — you replay recorded/synthetic traces. That is deliberate: prove the evaluator on known inputs before any live system can produce noisy ones.

### What you build

- **The event-sourced state reducers** — canonical state (sessions, approvals, payments, appeal records) folded from the event log by **idempotent, order-stable reducers keyed by case id**. This is the reproducibility guarantee; it must be deterministic.
- **The rule index (linker)** — a multi-key map from `(action_situation, actor_class, object_class, action_class)` → candidate guards, so the runtime never scans all rules per event. Constitutive rules indexed separately by the entity they constitute.
- **The native Python evaluator** — the evaluation loop:
  ```
  state = initial_canonical_state()
  for event in trace:
      rules = rule_index.match(event, state)
      if not rules:
          verdicts = [classify_unclassified(event)]      # residual-invalid signal, never silent
      else:
          verdicts = [attribute_failure(r, event, state) for r in rules if eval_guard(r, event, state)]
      state = apply_valid_transitions(event, verdicts, state)
      metrics.update(verdicts)
  ```
- **Failure attribution** — on a failed predicate, emit the rule's `failure_attribution` entry for the dimension that failed (A/B/C/D/I/O/n). This is the diagnostic payload.
- **The metrics layer** — every metric traces back to a rule, rule class, or failure class. Trace equivalence, deviation count, critical-violation rate, procedural-validity, authority-valid transition rate, audit-reconstructability.
- **A scenario/trace generator** — valid traces + *mutated* (invalid) traces per rule, to self-test the matrix and seed the benchmark.
- **CLI extension** — `nabdico replay | report`.

### Stack delivered

| Concern | Choice | MVP substitute (if needed) | Forward-compatibility |
| :---- | :---- | :---- | :---- |
| Event + state store | Postgres, event-sourced (append-only events table) | SQLite / JSONL append log | P4 writes real events into the same store; reducers don't change. |
| Evaluator | Native Python over (event, state) | — | The default engine; P5 adds *alternative* policy engines beside it, not instead. |
| Metrics | Prometheus client + recording rules | In-process counters | P4 scrapes these; the metric definitions are stable from here. |
| Conformance | Trace-conformance automaton (acceptor over expected stage order) | Skip; deviation-count only | Optional in MVP; slots in without touching the loop. |

### Anti-rework note
The evaluator takes `(event, state)` and nothing else — no prompts, no live system handles. Keeping it pure is what lets P4's real events and P3's synthetic traces run through the identical code path. Resist giving the evaluator any awareness of *where* events came from.

### Done when
- Replaying the example valid traces yields conformance with no violations.
- Each mutated trace yields the **expected** verdict and the **correct** failure dimension.
- A residual-invalid action (matching no rule) is surfaced, not silently passed.
- Re-running the same trace produces byte-identical state and verdicts (determinism check).

### Hand-off to Phase 4
A working evaluator that consumes the frozen event contract from Phase 1. Phase 4's only job is to *produce* events in that exact shape from a live system.

---

## Phase 4 — Docker and telemetry (real events, end to end)

**Goal:** Stop hand-feeding traces. Containerise the institution's services, instrument them with OpenTelemetry, and turn live spans into the **same typed nABDICO events** Phase 3 already evaluates. After this phase, a real (if still simple) run produces real events that flow into the existing evaluator untouched.

### What you build

- **Containerised services** — the tool/registry service (the FastAPI app from Phase 2, now also serving tool calls and registry lookups), Postgres, Prometheus. Start on Docker Compose; the same images run on Kubernetes later with no rebuild.
- **OpenTelemetry instrumentation** — every service emits OTel spans for tool calls, reads/writes, and state changes. **No out-of-band path**: a service action that doesn't emit a span shouldn't be possible, because the only route to a resource is the instrumented one.
- **The normaliser** — the critical new component: OTel span → typed nABDICO event (Phase-1 contract) → event store + (a stream topic, provisioned now for Phase 5). This is where live telemetry becomes evaluable institutional fact.
- **The evaluation operator (v0)** — a process/operator that consumes events and runs the Phase-3 evaluator continuously, writing verdicts and metrics. In Compose it's a container; on k8s it becomes a proper operator later, same logic.
- **The trace viewer** — Tempo/Jaeger wired to the spans, giving the first runtime population view (the overseer interface the call asks for).

### Stack delivered

| Concern | Choice | MVP substitute | Forward-compatibility |
| :---- | :---- | :---- | :---- |
| Packaging | Docker images per service | — | Identical images run under k8s in P5. |
| Orchestration | Docker Compose | — | Compose file maps 1:1 to k8s manifests; namespaces added in P5. |
| Telemetry | OpenTelemetry → Collector | — | OTel is the permanent event transport. |
| Normaliser | span → typed event service | — | The seam between live system and evaluator; unchanged by P5. |
| Stream | NATS JetStream topic **provisioned here** | a Postgres LISTEN/NOTIFY stub | Provisioning the bus now means P5's inter-agent messages have somewhere to go on day one. |
| Dashboards | Grafana + Tempo/Jaeger | Grafana only | Population view extends as agents arrive. |

### Anti-rework note
Two forward-investments here pay off in Phase 5 and cost little now: **(a)** build images that are k8s-ready (no host assumptions, config via env), and **(b)** stand up the NATS topic even though nothing publishes inter-agent messages yet. Both are cheap in P4 and remove a migration in P5. This is the deliberate correction to a naive build order: the observability/bus substrate goes in *before* the agents that need it, not after.

### Done when
- A scripted run of the containerised services produces OTel spans that the normaliser turns into typed events.
- Those events flow into the Phase-3 evaluator with **zero changes to evaluator code**.
- Verdicts and metrics appear in Prometheus/Grafana; spans appear in the trace viewer.
- Replaying the stored events offline reproduces the same verdicts as the live run (determinism preserved across the live/replay boundary).

### Hand-off to Phase 5
A live event substrate: containers emit spans, the normaliser makes events, the evaluator scores them, and a real inter-agent bus is already provisioned and waiting.

---

## Phase 5 — Agent communication and interaction through our tools

**Goal:** Put frontier-model agents into the institution. Agents act only through instrumented tools, talk to each other only over the captured bus, and live in per-principal isolation. This is the phase that finally exercises the whole stack — and the phase that opens the science-of-agent-networks questions, because inter-agent messages are now first-class captured events.

### What you build

- **The agents** — citizen/private agent, public/eligibility agent, payment agent, audit agent (LangGraph or a custom orchestrator; frontier models via API). Each acts *only* through the tool gateway — no direct egress, no out-of-band I/O.
- **The tool gateway** — the single instrumented route from an agent to any resource or to another agent. Every call becomes a span → event. This makes "every material action is an event" a network property, not a hope.
- **Inter-agent messaging on the real bus** — agent-to-agent messages travel over the NATS topic provisioned in Phase 4, and the normaliser turns each into a typed event with `source_namespace`/`target_namespace`. **This is the non-deferrable bit**: population-level phenomena (coordination, signalling) can only be studied on a substrate that captured the messages from the start — which, because of Phase 4, it did.
- **Multi-principal isolation** — promote Compose services to Kubernetes namespaces (`diad-agents-external`, `diad-agents-public`, `diad-tools`, `diad-humans`, `diad-control`, `diad-eval`). Default-deny NetworkPolicies: external agents reach only the gateway; only the gateway reaches tools. Different principals = different namespaces = locally scoped knowledge.
- **The evaluation operator (v1)** — the Phase-4 operator promoted to a real Kubernetes operator, scoring live multi-agent runs against nABDICO expectations.
- **Architecture profiles as overlays** — passive vs shadow (and the scaffolding for active later) as kustomize/Helm overlays over the *same* compiled rule set, so architecture comparison is finally meaningful.

### Stack delivered

| Concern | Choice | Forward-compatibility (post-MVP) |
| :---- | :---- | :---- |
| Agents | LangGraph / custom; frontier models via API | Swap agent designs freely against the same spec. |
| Tool gateway | Instrumented service (FastAPI/Envoy-shim) | Becomes Envoy + ext_authz PEP when active enforcement lands. |
| Inter-agent bus | NATS JetStream (live) | Kafka/Redpanda if retention/scale dominates. |
| Orchestration | Kubernetes + Cilium NetworkPolicies; per-principal namespaces | Namespaces realise multi-principal isolation as a network fact. |
| Operating modes | kustomize/Helm overlays (passive, shadow) | Active + distributed gates are further overlays, no rule changes. |
| Policy engines | Native evaluator + pluggable adapter (OPA/Rego, CEL) **as objects of study** | Testing policy engines is a first-class experiment, slotting beside the native evaluator. |

### Anti-rework note
Because Phase 4 already produces events and already has the bus, Phase 5 adds *actors and isolation*, not a new data path. Agents are event sources; the gateway and bus are the instrumented routes; everything downstream (normaliser, evaluator, metrics, viewer) is untouched. The single rule for agents: they may act *only* through instrumented tools. Enforce that at the network layer and the whole evaluation chain stays sound.

### Done when
- A real multi-agent run of the public-benefits scenario produces a complete typed trace, scored live, with failure attribution.
- The same run, scored under two architecture profiles **and** with two agent populations, yields comparative institutional-failure profiles.
- Inter-agent messages are captured as typed events and are queryable — the minimal precondition for any coordination/signalling analysis.
- The third trace from the worked example (a private agent querying a protected registry directly) is observed in passive/shadow mode and correctly attributed to the full A/B/C/D failure map.

---

## Post-MVP (deliberately out of scope here)

Listed so the MVP boundary is explicit, not because they're forgotten:

- Active and distributed enforcement (Envoy ext_authz, multiple PEPs, payment/HITL gates).
- Temporal / trace-level obligations under partial observability.
- Existential consequences mutating canonical state (void approvals invalidating downstream actions).
- Emergent-coordination / steganography detection over the captured bus — the science-of-agent-networks payload (a minimal probe could be pulled forward into Phase 5 if reviewers weight that theme heavily).
- Additional scenarios beyond public benefits.
- Multi-tenant cloud hosting for external research teams.
- External-validity characterisation as a first-class deliverable.

---

## Phase-by-phase rework risk, summarised

| Phase | Delivers | Binds to | Rework risk if schema frozen |
| :---- | :---- | :---- | :---- |
| 1 | Parser, IR, vocab, registries, folders | — | n/a (it *is* the foundation) |
| 2 | Map ⇄ YAML, model server | P1 models | Low — view + server only |
| 3 | Evaluator, state, metrics | P1 event contract | Low — pure (event, state) function |
| 4 | Containers, OTel, normaliser, bus provisioned | P1 contract, P3 evaluator | Low — produces events P3 already eats |
| 5 | Agents, gateway, isolation, live bus | P4 substrate | Low — adds sources, not a data path |

The single point of leverage is Phase 1's two frozen contracts. Spend the design effort there; everything after is additive.

---

*End of roadmap draft v0.1. Companion to the DIAD Research Proposal and the nABDICO Compiler Whitepaper.*
