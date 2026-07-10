# CIS Doctrine — Compositional Institutional Semantics

*Status: adopted 2026-07-06. This document is the authoritative definition of
CIS in the DIAD project. If any other document conflicts with it, this one
wins.*

## 1. Definition

**CIS means Compositional Institutional Semantics.**

CIS is DIAD's method for composing nABDICO statements into reusable
institutional modules. A **CIS module** is a named, versioned matrix of rules
that exposes a stable public meaning — such as `scoped_session_exists`,
`valid_delegation_exists`, `authorized_tool_access`, or
`human_review_completed`. Modules may be referenced through **C** as validity
facts or through **O** as reusable consequence workflows.

CIS lets an operational rule say:

```yaml
C:
  execution_constraints: [scoped_session_exists]
```

instead of repeating the full rule chain for identity verification,
delegation, scope assignment, consent, session creation, trace logging,
expiry, and revocation.

### What CIS is not

- **Not a new grammar.** The grammar is nABDICO; CIS composes its statements.
- **Not a separate runtime engine.** The evaluator evaluates compiled nABDICO
  rules. CIS is a thin, explicit **binding layer** — manifests plus a registry
  — around the existing compiler, evaluator, canonical state, verdicts,
  metrics, and mapper.
- **Not a mapper visualization trick.** The mapper renders only
  manifest-declared modules; it never invents them from frontend heuristics.
- **Not** "Core Identity System" and **not** "Constitutive Institutional
  Statements". Both expansions circulated in earlier analysis and are wrong.
  No DIAD document may use them.

### Sources of truth

1. **Manifests** (`diad-sandbox/cis/modules/*.yaml`) are the source of truth
   for what a module means, which rules define it, and what implements it.
2. **`@cis_binding` decorators** on runtime functions are implementation
   evidence — the registry cross-checks them against the manifests.
3. **Tests and trace fixtures** declared by the manifest verify the binding.

## 2. What a CIS module declares

Each module has: a public institutional meaning; internal nABDICO rules that
define or maintain it; public outputs other rules can reference; dependencies
on facts, predicates, events, rules, or other modules; failure dimensions;
metrics; runtime code bindings; tests and trace fixtures; and a mapper
representation.

### Manifest schema (`cis-module/v0.1`)

```yaml
module_id: scoped_session_v0          # unique, versioned
module_type: fact_module              # fact_module | workflow_module
status: draft                         # design_only | draft | bound
version: v0

description: >
  Public institutional meaning of the module, in one paragraph.

public_interface:
  facts: [scoped_session_exists]      # must be registered condition labels
  workflows: []                       # reusable consequence workflows exposed

parameters: {}                        # module-level design parameters

dependencies:
  facts: []                           # other modules' public facts
  predicates: []                      # registered predicate labels
  events: []                          # registered event labels
  modules: []                         # other module_ids (one level; no deep nesting)

internal_rules: [CONST-SESSION-001]   # must exist in the compiled corpus

code_bindings:                        # importable once status is not design_only
  state_entities: []                  # e.g. CanonicalState.sessions
  reducers: []                        # import paths of @cis_binding reducers
  fact_resolvers: []                  # import paths of @cis_binding resolvers
  evaluator_hooks: []
  event_types: []                     # event condition labels this module folds
  tests: []                           # test files and trace fixtures

runtime_logging:
  verdict_metadata_field: cis_refs    # verdicts referencing this module carry it here

metrics: [scoped_session_failure_rate]  # >=1 unless status is design_only

used_by:
  scenarios: [public_benefits_v0]     # scenarios exercising the module
  rules: [PBE-01]                     # rules whose guards consume the public facts
```

`nabdico check --strict` validates every manifest: unique ids, public facts
registered in `condition_classes`, dependencies resolvable, internal and
`used_by` rules present in the corpus, code bindings importable when the
module is not `design_only`, and at least one metric (or `design_only`).

## 3. Condition kinds and module outputs

The condition vocabulary (`vocab/condition_classes.yaml`) is grouped, and the
compiler carries the grouping into the IR as `CompiledRule.condition_types`:

- **event** — matched against the current `TypedEvent`.
- **fact** — resolved from canonical state through a fact resolver. A fact
  that is a CIS module's public output is resolved by that module's bound
  resolver; `modules_for_fact(label)` traces it back.
- **predicate** — computed over (event, state) by a registered resolver.
- **semantic_judge** — reserved for model-judged conditions. Experimental,
  non-deterministic, and **not part of deterministic CIS**; not implemented
  at MVP.

A missing resolver yields `not_evaluable` — loud, never a silent false.

## 4. Consequence scopes

Not every consequence belongs to CIS. `O` blocks carry an optional
`consequence_scope`:

1. **`local`** (default) — one-off procedural details:
   ```yaml
   O:
     on_violation:
       consequence_scope: local
       actions: [request_clarification]
   ```
2. **`scenario`** — named but domain-specific workflows:
   ```yaml
   O:
     on_violation:
       consequence_scope: scenario
       workflow: missing_rent_document_response_v0
   ```
3. **`cis`** — reusable institutional responses, defined in
   `diad-sandbox/cis/workflows/`:
   ```yaml
   O:
     on_violation:
       consequence_scope: cis
       workflow: unauthorized_access_response_v0
   ```

**Promotion tests.** Promote a consequence to CIS only if it passes at least
one of: reused by multiple rules; portable across scenarios; worth measuring
as a recurring institutional behavior; comparable across simple and complex
variants; or expresses a recognizable governance principle (auditability,
default deny, right to appeal, human review, least privilege, trace
preservation).

At MVP level, consequences are **verdict metadata, not state-mutating
actions**. Existential consequences that mutate canonical state remain
post-MVP.

## 5. Runtime integration (the binding layer)

```text
nABDICO rules
  ↓
CIS module manifests
  ↓
compiled rule IR with typed conditions
  ↓
typed event trace
  ↓
canonical state and fact resolvers
  ↓
rule verdicts
  ↓
CIS module failure attribution
  ↓
module-level metrics and mapper overlays
```

- The registry (`nabdico/runtime/cis.py`) loads and validates manifests and
  answers: `get_module(id)`, `modules_for_fact(f)`, `modules_for_rule(r)`,
  `modules_for_function(path)`, `modules_for_event_type(e)`,
  `modules_for_metric(m)`.
- Runtime functions bind with decorators, e.g.:
  ```python
  @cis_binding(module_id="scoped_session_v0", role="fact_resolver",
               outputs=["scoped_session_exists"])
  def resolve_scoped_session_exists(state, event): ...
  ```
- Verdicts carry `cis_refs` (modules owning failed conditions) and
  `failed_cis_dependencies` (dependency modules whose outputs failed), so
  DIAD can say: *this was not merely a failed condition — it was a failure of
  the `scoped_session_v0` institutional module.*
- Reports aggregate module-level metrics: violations by module, failed
  dependency counts, module success/failure/not_evaluable rates,
  module-triggered consequence counts.
- Module **variants** (e.g. `identity_verified_minimal_v0` vs
  `identity_verified_high_assurance_v0`) select different resolver bindings
  or parameters for the same public fact, so identical traces can be scored
  under two institutional designs of the same module.

## 6. Non-goals

Do not build: a separate CIS execution engine; a package manager for
institutional modules; deep recursive module nesting; model-judged semantic
modules as core deterministic functionality; automatic event synthesis from
consequences.
