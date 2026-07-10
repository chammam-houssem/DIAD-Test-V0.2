ADR-001: Native Python evaluator before OPA/Rego

Decision: Implement a native Python evaluator for the DIAD nABDICO MVP.

Rationale: Python enables fast iteration, direct access to existing YAML and
JSON tooling, and minimal infra dependencies. A native evaluator makes the core
semantics explicit and testable; policy-engine backends (OPA/Rego) may be
added later as adapters if needed.

ADR-002: Local deterministic traces before live agents

Decision: Use local, deterministic JSONL traces for evaluation and testing.

Rationale: Deterministic traces allow reproducible testing and regression
analysis. Live agents (or networked integrations) are out-of-scope for the
initial MVP and are handled later as adapters.

ADR-003: JSONL or in-memory event store first

Decision: JSONL (file-per-run) or in-memory event stores are the primary
storage mechanisms for traces in the MVP. Postgres or other durable stores may
be introduced later behind a storage interface.

ADR-004: Docker Compose only after local replay passes

Decision: Do not produce Docker Compose orchestrations until local replay and
validation pass reliably. Containerization is an operational convenience, not
part of the core semantics.

ADR-005: Future technologies as adapters/backends, not rewrites

Decision: Any future runtime (OPA, Postgres, remote agents, cloud metrics)
must implement adapter interfaces that preserve core nABDICO semantics and
behavior; do not rewrite core evaluator semantics in another platform without
explicit migration ADRs and test coverage.
