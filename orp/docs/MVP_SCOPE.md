MVP Thesis

nABDICO rules can be encoded as typed source, compiled or normalized into an
evaluator-ready form, and replayed over typed event traces to produce
deterministic verdicts with failure attribution. The MVP provides a minimal
runtime contract: rules are machine-readable YAML files grounded in a controlled
vocabulary and provenance, traces are typed (JSONL) event streams, and the
evaluator deterministically emits verdicts and failure-attribution labels for
each event or canonical-state transition.

Out of scope (explicit)

- Kubernetes orchestration (clusters, k8s manifests)
- OPA / Rego policy engines as a required runtime
- Envoy or network proxy integrations
- OpenTelemetry Collector, Grafana dashboards, or hosted metrics stacks
- Live LLM agents, LangGraph orchestrations, or persistent external LLM
  processes as part of the core MVP
- Authentication/authorization of real users or integration with real
  government APIs
- Storage/processing of real citizen data or personally-identifiable data
- Browser-based UI or production frontends

Non-negotiable MVP invariants

1. Rule validation: every rule file must pass `validate_rules.py` (presence of
   required fields; provenance; vocab classes; decomposed `C`; runtime
   evaluation type).
2. Closed vocabularies: actor, object, action, condition, and consequence class
   names live in `vocab/` and are authoritative; rules may only reference these
   classes.
3. Decomposed C: every rule must split context into `activation_conditions`
   and `execution_constraints` (no bundled `C` lists allowed).
4. Provenance: `source` block (document, section, source_text, coder,
   confidence) must be present; missing provenance marks the rule as a draft.
5. Typed events: event schema is the contract; traces are JSONL lines matching
   the event schema; the evaluator must be able to reach a verdict from typed
   events plus reconstructed canonical state.
6. Golden traces: provide canonical, append-only example traces that exercise
   the rule set for regression and deterministic replay.
7. Failure attribution: every verdict must include labels describing which
   nABDICO dimension (A/B/C/D) failed or which existential consequence applied.
8. Residual-invalid handling: unclassified or unexpected events must be
   surfaced (residual_invalid) as matrix-improvement signals rather than
   ignored.
9. Deterministic replay: given the same ruleset, same trace, and same profile,
   the evaluator produces identical verdicts and metrics.

These invariants define what the MVP will deliver; everything else can be an
adapter or future enhancement.
