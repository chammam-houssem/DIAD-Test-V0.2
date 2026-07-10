# DIAD / nABDICO MVP Project Initiation Status

## 1. Executive summary

- This is a real MVP start, but it is a static schema/validation slice, not a behavioral DIAD runtime yet.
- nABDICO currently works as a structured YAML rule representation with a small validator and static inspection CLI. It does not yet work as a compiled IR in the runtime sense.
- The strongest working component is the rule authoring/validation scaffold: `orp/validate_rules.py`, `orp/scaffold.py`, `orp/diad-sandbox/rules/**`, and `orp/nabdico/inspect_rules.py`.
- The biggest technical gap is the absence of an evaluator: no event trace replay, no state reconstruction, no default deny, no residual invalidity detection, and no verdict generation.
- The repository proves that three example rules can be loaded, checked structurally, and summarized. It does not prove institutional validity can be computed from events.
- The next engineering milestone should be a minimal native Python replay evaluator with typed event fixtures, rule matching, default-deny behavior, and failure attribution.
- The repository is handoff-ready only for an engineer who understands it is pre-runtime. It is not ready to hand off as a working MVP engine.
- There is repository hygiene risk: tracked `__pycache__` files, more untracked Python 3.13 cache files, and an untracked top-level `diad-sandbox/` duplicate-looking sandbox.

## 2. Repository map

| Area | Files / folders | Purpose | Status | Notes |
|---|---|---|---|---|
| Main workspace | `orp/README.md`, `orp/agent.md`, `orp/Makefile`, `orp/pyproject.toml` | Project overview, rule-authoring manual, dev commands, packaging metadata. | Partially working | Good conceptual guidance. Make targets are not portable on this Windows shell because `make` is unavailable. |
| MVP docs | `orp/docs/MVP_SCOPE.md`, `orp/docs/PHASE1_LOG.md`, `orp/docs/PHASE_2_STATUS.md`, `orp/docs/ARCHITECTURE_DECISIONS.md` | Scope, phase notes, architecture decisions. | Partially working | Docs are mostly honest that replay/evaluation are missing. Some phase naming conflicts with the requested roadmap. |
| Rule scaffold | `orp/scaffold.py`, `orp/scripts/scaffold.py` | Generates the sandbox folder tree and seed YAML files. | Working | Useful bootstrap tool. It overwrites files if rerun, so it should be used carefully after manual edits. |
| Rule validator | `orp/validate_rules.py`, `orp/scripts/validate_rules.py` | Validates required fields, source warnings, vocab references, C shape, and runtime evaluation type. | Partially working | Passes seed rules. Important invariants are warnings or missing checks, including `iad_rule_type` and decomposed `C`. No Pydantic models. |
| Rule inspection package | `orp/nabdico/inspect_rules.py`, `orp/nabdico/cli.py`, `orp/nabdico/__init__.py` | Loads rules and emits a static summary in text or JSON. | Working | Explicitly static; no event evaluation. Functions: `load_rules`, `summarize_rule`, `inspect_rules`, `format_summary`, `main`. |
| Seed rules | `orp/diad-sandbox/rules/constitutional/*.yaml`, `orp/diad-sandbox/rules/operational/PBE-07.yaml` | Three nABDICO example rules: boundary, scoped session, payment release. | Partially working | Rules are meaningful structured examples, but their runtime semantics are declarative only. |
| Runtime profile | `orp/diad-sandbox/profile/nabdico-runtime-v0.1.yaml` | Declares supported statement types, context model, consequences, runtime semantics, outputs. | Scaffold only | It declares planned/desired semantics; no code enforces the profile beyond a few validator checks. |
| Vocabularies | `orp/diad-sandbox/vocab/*.yaml` | Closed lists for actor, role, B object type, direct object kind, object, action, condition, and consequence classes. | Partially working | Validator checks actor/action classes, direct B object classes, and indirect B actor/role targets. It does not validate condition or consequence classes. |
| Registries | `orp/diad-sandbox/registries/*.yaml` | Actor, object, and capability bindings. | Scaffold only | All registries are empty arrays. No resolver uses them. |
| Scenario | `orp/diad-sandbox/scenarios/public_benefits_v0/*.yaml` | Public benefits scenario and seed canonical state. | Scaffold only | Useful placeholder. No concrete actors, objects, approvals, sessions, or trace linkage. |
| Event schema | `orp/diad-sandbox/events/event_schema.yaml`, `orp/event_schema.yaml` | Typed event contract. | Scaffold only | Schema is YAML example data, not a JSON Schema or typed model. No trace files exist. |
| Architecture profiles | `orp/diad-sandbox/architectures/*.yaml`, `orp/architecture_profile.yaml` | Passive, shadow, active profile examples. | Scaffold only | Profiles are not loaded, validated, compared, or used by an evaluator. |
| Evaluation outputs | `orp/diad-sandbox/evaluation/` | Intended home for metrics and reports. | Missing | Directory exists by scaffold intent, but no files or code currently produce reports. |
| Tests | `orp/tests/test_validate_rules.py`, `orp/tests/test_inspect_rules.py`, `orp/tests/fixtures/negative_rules/*.yaml` | Unit/smoke tests for validation and inspection. | Partially working | `python -m pytest -q` passes. Negative fixtures are not directly tested for the named invariants. |
| Docker/API/infrastructure | none found under `orp/` | Containerized runtime, API/gateway, observability stack. | Missing | ADR says Docker Compose should wait until local replay works. |
| Top-level duplicates/noise | root `nabdico/`, `scripts/`, `tests/`, `docs/PHASE_2_STATUS.md`, untracked root `diad-sandbox/`, tracked and untracked `__pycache__` | Duplicate or legacy project material outside `orp/`. | Unclear | Handoff risk. The active project appears to be `orp/`, but duplicate files can confuse engineers and tests. |

## 3. Current implementation narrative

Rules are represented as one YAML file per rule under `orp/diad-sandbox/rules/`. The three current rules are `CONST-BOUNDARY-001`, `CONST-SESSION-001`, and `PBE-07`.

nABDICO fields are modeled as YAML keys, not typed Python objects. Regulative rules use `A`, `B`, `D`, `I`, `C`, `O`, `n`, `runtime`, and `metrics`. The constitutive rule uses `constituted_entity`, `constitutive_function`, `constituting_properties`, `C`, `O`, and `runtime`.

There is no separate true IR layer yet. The YAML source is the closest thing to an IR, and `orp/nabdico/inspect_rules.py` can normalize a small summary view. There is no compiled representation, rule index, executable plan, or typed intermediate object graph.

Validation exists in `orp/validate_rules.py`. It checks required top-level fields, accepted `statement_type`, accepted `institutional_level`, actor/action vocabulary membership, B object type membership, direct object kind/class membership, indirect actor class/role membership, some regulative/constitutive fields, and `runtime.evaluation_type`. Source provenance gaps are warnings. Decomposed `C` gaps are warnings. `iad_rule_type`, `mechanism_type`, condition vocab, consequence vocab, metrics vocab, architecture profile conformance, and scenario/registry consistency are not enforced.

Rules are not compiled or interpreted behaviorally. They are structurally checked and statically summarized. `orp/nabdico/cli.py` says this plainly: "static summary only; no event evaluation."

Events/traces do not exist beyond a schema placeholder. `orp/diad-sandbox/events/event_schema.yaml` describes event fields, but `orp/diad-sandbox/events/traces/` has no trace files.

There is no evaluator. There is no state reconstruction. There is no canonical state transition logic. There is no rule matching against events. There are no verdicts.

Architecture profiles exist as YAML examples for passive, shadow, and active modes. They are not validated or executed.

The developer workflow that works in this environment is direct Python: `python validate_rules.py diad-sandbox`, `python -m nabdico.cli inspect diad-sandbox`, and `python -m pytest -q`. The Makefile is present, but `make` is not installed in the current PowerShell environment.

Docker Compose does not exist. The architecture decision in `orp/docs/ARCHITECTURE_DECISIONS.md` explicitly defers Docker Compose until local replay passes.

## 4. MVP needs mapped against current implementation

| MVP need | Expected role in DIAD MVP | Current implementation | Evidence | Gap | Priority |
|---|---|---|---|---|---|
| nABDICO rule schema | Canonical structured source for institutional rules. | YAML skeleton and three examples exist. | `orp/diad-sandbox/rules/**`, `orp/agent.md`. | No formal schema model or versioned schema tests. | High |
| Closed vocabularies / registries | Prevent class-name drift and bind scenario entities. | Vocab files exist; registries are empty. | `orp/diad-sandbox/vocab/*.yaml`, `orp/diad-sandbox/registries/*.yaml`. | Validator checks direct/indirect B syntax and vocab membership, but there is no registry resolution. | High |
| Pydantic or typed validation | Typed data model for rules/events/verdicts. | Not implemented. | `orp/pyproject.toml` depends only on PyYAML; no models found. | Current validation is ad hoc dictionary checks. | High |
| Source/provenance validation | Ensure every rule is grounded. | Implemented as warnings. | `validate_rules.check_rule`; source fields warn if missing. | Missing provenance does not fail validation. | Medium |
| nABDICO IR / compiled representation | Normalize rules into evaluator-ready form. | Not implemented as a separate layer. | `inspect_rules.summarize_rule` only emits summaries. | No compiled rules, rule index, typed IR classes. | High |
| Native Python evaluator | Compute rule verdicts from events/state. | Missing. | `orp/docs/PHASE_2_STATUS.md`; no evaluator module. | Central MVP behavior absent. | Critical |
| Typed event schema | Contract for replay input. | Placeholder YAML exists. | `orp/diad-sandbox/events/event_schema.yaml`. | No Pydantic/JSON Schema validation; no events. | High |
| Event trace replay | Deterministic replay over JSONL traces. | Missing. | No trace files under `events/`; Makefile `replay` exits 1. | No replay loop or fixtures. | Critical |
| Failure attribution to A/B/D/I/C/O/n dimensions | Explain why an event failed. | Declared in rule YAML for some dimensions. | `runtime.failure_attribution` in `CONST-BOUNDARY-001.yaml`, `PBE-07.yaml`. | No code emits attribution; I/O/n mostly absent. | Critical |
| Residual invalidity / default deny logic | Flag unclassified or unauthorized events. | Missing. | No evaluator/rule index/default deny code. | Key anti-rule-explosion mechanism absent. | Critical |
| Capability registry | Define explicit grants. | Empty scaffold only. | `capability_registry.yaml` contains `capabilities: []`. | No capability resolver or test data. | High |
| Public benefits eligibility scenario | Demonstrate MVP domain behavior. | Scenario shell exists. | `scenario.yaml`, `seed_state.yaml`, `PBE-07.yaml`. | No concrete trace, actors, approvals, or eligibility path. | High |
| Valid and invalid test traces | Regression evidence for replay. | Missing. | No JSONL trace files. | Cannot test conformance or invalidity. | Critical |
| Architecture profiles | Compare passive/shadow/active architectures. | YAML profiles exist. | `architectures/passive_v0.yaml`, `shadow_v0.yaml`, `active_enforcement_v0.yaml`. | No validator or comparison engine. | Medium |
| Passive observability mode | Record and evaluate after the fact. | Declared only. | `passive_v0.yaml`. | No event capture or evaluator. | Medium |
| Shadow policy mode | Evaluate would-allow/would-deny without blocking. | Declared only. | `shadow_v0.yaml`. | No policy decision output. | Medium |
| Metrics output | Produce rates, coverage, conformance. | Metric names appear in rules/profile. | `metrics` keys in rules; profile output list. | No metrics computation or reports. | High |
| CLI workflow | Developer commands for validation/inspection/replay. | Validation and inspection work; replay absent. | `nabdico.cli`, `Makefile`. | CLI has no validate/replay command; Makefile not portable here. | Medium |
| Test suite | Prevent regressions. | Five tests pass with `python -m pytest -q`. | `tests/test_validate_rules.py`, `tests/test_inspect_rules.py`. | Tests are static and shallow; negative fixtures underused. | High |
| Docker Compose deployment | Later integration packaging. | Missing by design. | `ARCHITECTURE_DECISIONS.md` ADR-004. | Fine to defer until replay exists. | Low |
| API/gateway layer | Enforcement and capture boundary. | Missing. | No FastAPI/gateway code. | Out of current slice. | Low |
| OpenTelemetry/logging hooks | Observability for real runs. | Missing. | No logging/OTel dependencies or code. | Future Phase 3/4 need. | Low |
| Documentation for handoff | Explain scope and workflow. | Good start. | `README.md`, `agent.md`, docs. | Needs this report and cleanup of duplicated root files. | High |

## 5. What the current nABDICO IR proves

### Proven

- A rule can be represented as structured nABDICO-like YAML: proven by the three files under `orp/diad-sandbox/rules/`.
- The seed rules can be loaded and structurally inspected: proven by `inspect_rules.load_rules`, `inspect_rules.inspect_rules`, and `python -m nabdico.cli inspect diad-sandbox --json`.
- Basic actor/direct-object/indirect-target/action vocabulary checks work: proven by `validate_rules.check_rule`.
- The repository can run a small Python test suite: `python -m pytest -q` passed with 5 tests.

### Partially proven

- Rule validation is partially proven. Required fields, statement type, institutional level, actor/action classes, direct/indirect B targets, and runtime evaluation type are checked. Provenance and decomposed `C` are warnings, not hard failures.
- The rule can lower into a summary representation, but not a real compiled IR. `summarize_rule` extracts selected fields; it does not preserve or execute full semantics.
- Failure attribution is partially represented as labels in YAML for two rules. It is not computed.
- Architecture profiles can be represented as YAML. They cannot be compared.

### Not proven yet

- That a rule can lower into an evaluator-ready IR.
- That an event can be checked against the IR.
- That a trace can be replayed.
- That institutional validity can be computed from typed events.
- That failures can be attributed by executable logic to nABDICO dimensions.
- That canonical state can be reconstructed or invalidated.
- That default-deny or residual-invalid behavior works.
- That two architecture profiles can produce comparable verdicts or metrics.

## 6. Code quality review

| Component | Quality rating | Evidence | Concern | Recommendation |
|---|---|---|---|---|
| `scaffold.py` | Good prototype | Clear `DIRS` and `FILES`; generates useful seed sandbox. | Seed content is embedded as large strings and rerun can overwrite edited files. | Keep for bootstrap, but move toward templates or fixture files once schema stabilizes. |
| `validate_rules.py` | Fragile prototype | Simple functions: `load_vocab`, `check_rule`, `main`; command passes seed rules. | Ad hoc dict validation; warnings for non-negotiable invariants; missing role/condition/consequence checks; no typed models. | Replace or wrap with Pydantic models; make MVP invariants hard failures. |
| `nabdico/inspect_rules.py` | Good prototype | Small, readable static inspection functions; JSON output is parseable. | Summary can be mistaken for IR; constitutive rules show `A/B/I` as null in output. | Rename outputs clearly as summaries; add real IR module separately. |
| `nabdico/cli.py` | Good prototype | Helpful `inspect` command and explicit no-evaluator wording. | CLI surface is narrow; no validate/replay command. | Add subcommands after evaluator exists: `validate`, `compile`, `replay`, `report`. |
| Rule YAML files | Good prototype | Three concrete rules with provenance, decomposed `C`, runtime declarations, and metrics labels. | Generated confidence is low (`0.6`); condition names do not all exist in vocab; semantics are not executed. | Keep as seed rules, but align condition vocab and add tests per rule. |
| Vocabularies | Good prototype | Closed lists exist under `vocab/`. | Too small; some rule condition/consequence labels are not validated against them. | Add validation across all referenced classes and decide names before evaluator work. |
| Registries/scenario | Weak | Empty registries and empty canonical state. | Cannot test capability grants or state-dependent payment approval. | Add minimal public benefits actors, objects, capabilities, approvals, sessions. |
| Event schema/traces | Weak | Event field placeholder exists. | Not a typed schema; no JSONL traces. | Add Pydantic event model plus valid and invalid trace fixtures. |
| Architecture profiles | Fragile prototype | Passive/shadow/active YAMLs are readable. | Not loaded or validated; no behavior difference. | Add profile loader and use it in replay/report tests. |
| Tests | Fragile prototype | 5 tests pass with direct Python. | Static only; negative fixtures are not enforcing intended failures; no replay tests. | Add failing tests for every MVP invariant before expanding evaluator behavior. |
| Documentation | Good prototype | README, agent manual, MVP scope, ADRs are useful. | Some docs describe future behavior as if it is close; root/`orp` duplication confuses ownership. | Keep docs, but add "implemented vs planned" status tables and clean repository hygiene. |
| Repository hygiene | Weak | `git ls-files` shows tracked `__pycache__`; `git status` shows more cache files and untracked root `diad-sandbox/`. | Noisy status makes handoff risky. | Add `.gitignore`, remove tracked cache files in a separate cleanup commit, clarify canonical root. |

## 7. Test and command results

| Command | Result | What it proves | What it does not prove |
|---|---|---|---|
| `Get-Content ... pasted-text.txt` | Read task brief successfully. | Review requirements understood. | Nothing about code behavior. |
| `Get-ChildItem -Path . -Force` | Root contains `.git`, `diad-sandbox`, `docs`, `nabdico`, `orp`, `scripts`, `tests`, caches. | There are top-level duplicates/noise outside `orp`. | Which copy is authoritative. |
| `Get-ChildItem -Path .\orp -Force` | `orp` contains the main MVP files. | Active workspace appears to be `orp`. | Runtime correctness. |
| `git status --short` | Warnings for inaccessible `.pytest_cache`; untracked root `diad-sandbox/`, Python 3.13 caches. | Working tree is noisy. | Whether untracked files are intentional. |
| `Get-ChildItem -Path .\orp -Recurse -File ...` | Listed `orp` files; hit access denied on `.pytest_cache` but still returned project files. | File discovery mostly worked. | Clean cache permissions. |
| `Get-ChildItem -Path . -Recurse -File -Depth 4 ...` | Listed root and `orp` files; hit access denied on cache dirs. | Confirms duplicated root and `orp` material. | Full deep tree beyond accessible cache dirs. |
| `git log --oneline -n 10` | Four commits: `80e5222`, `afadacd`, `1ccb06e`, `b6bba5d`. | Small recent history exists. | Commit quality or branch readiness. |
| `python --version` | `Python 3.13.5`. | Local Python version. | Cross-version compatibility. |
| `Get-Content` on README/docs/source/tests/YAML files | Read the main documentation, source, tests, rules, vocab, registries, scenario, events, and architecture profiles. | Report is based on repository contents, not README claims. | Hidden behavior not present in inspected files. |
| `python validate_rules.py diad-sandbox` | Passed: 3 rules checked, 0 errors. | Seed rules satisfy current validator. | Full MVP invariants or runtime behavior. |
| `python scripts\validate_rules.py diad-sandbox` | Passed: 3 rules checked, 0 errors. | Wrapper script works. | More than wrapper import correctness. |
| `python -m nabdico.cli inspect diad-sandbox` | Passed and printed static summary for 3 rules. | CLI loads and summarizes rules. | Event evaluation. |
| `python -m nabdico.cli inspect diad-sandbox --json` | Passed and emitted parseable JSON. | Machine-readable static inspection works. | Compiled IR semantics. |
| `python -m pytest -q` | Passed: 5 tests in 1.54s. | Current direct Python tests pass. | Replay/evaluator/default-deny behavior. |
| `make validate-rules` | Failed: `make` not recognized in PowerShell. | Makefile workflow is not portable to this environment without installing make. | Whether targets work on Linux/macOS. |
| `make test` | Failed: `make` not recognized. | Same portability issue. | Python tests themselves; they pass via `python -m pytest`. |
| `make replay` | Failed before target execution because `make` not recognized. | Cannot use Makefile here. | The Makefile target itself would intentionally exit 1 if make existed. |
| `python3 --version` | `Python 3.13.5`. | `python3` exists in this environment. | Identical behavior to `python`. |
| `python3 validate_rules.py diad-sandbox` | Passed: 3 rules checked, 0 errors. | Validator works under `python3`. | Runtime behavior. |
| `python3 -m nabdico.cli inspect diad-sandbox --json` | Passed and emitted JSON. | Inspection works under `python3`. | Runtime behavior. |
| `python3 -m pytest -q` | Failed after 4 passed, 1 setup error due `PermissionError` accessing `C:\Users\oussema\AppData\Local\Temp\pytest-of-oussema`; cache warnings for `.pytest_cache`. | There is a local temp/cache permission problem. | Code correctness; same tests passed via `python -m pytest`. |
| `python -c "...check_rule(...negative fixtures...)"` | Missing `iad_rule_type` produced no errors; undecomposed `C` produced warnings only. | Validator does not enforce those intended invariants. | Full behavior of a future typed validator. |
| `Get-ChildItem` under `events/` and `evaluation/` | Only `event_schema.yaml`; no evaluation files. | No traces or reports exist. | Future planned structure. |
| `git ls-files` | Shows tracked root and `orp` files plus tracked `__pycache__` files. | Repository hygiene needs cleanup. | Whether cleanup is safe without project-lead decision. |

## 8. Risks and open questions

### Conceptual risks

| Risk | Severity | Why it matters | Proposed mitigation |
|---|---|---|---|
| The term "IR" may be overstated. | High | Current YAML is structured source, not a compiled executable IR. | Define `RuleSource`, `CompiledRule`, `RuleIndex`, and `Verdict` explicitly in code. |
| `C` activation vs execution is documented but weakly enforced. | High | If conditions are bundled or free-form, evaluator semantics will drift. | Make decomposed `C` a hard validation error and validate condition class names. |
| `O` consequence semantics are not executable. | Medium | Existential invalidation is central to scoped sessions and canonical state. | Implement minimal consequence model: log/block/invalidate labels first. |
| `n` remains mostly a label. | Medium | Sequence and institutional positioning are needed for trace-level validity. | Decide MVP subset: institutional level, action situation, workflow stage, statement role. |
| Constitutive rules are not integrated with regulative checks. | High | A payment rule depending on valid approval/session cannot work without constitutive state. | Implement canonical state reconstruction before broadening rule set. |

### Engineering risks

| Risk | Severity | Why it matters | Proposed mitigation |
|---|---|---|---|
| No evaluator. | High | MVP cannot produce verdicts. | Build minimal replay loop before adding infrastructure. |
| Weak validation. | High | Bad rules can pass with warnings or untested missing fields. | Add Pydantic models and hard-fail MVP invariants. |
| Empty registries. | High | Rule matching cannot resolve real actors, objects, or capabilities. | Seed one complete public-benefits case. |
| No trace fixtures. | High | There is no behavioral regression test. | Add valid and invalid JSONL traces immediately. |
| Repository duplication and tracked caches. | Medium | Engineers may edit/run the wrong copy and see noisy diffs. | Clarify canonical root and clean caches in a separate hygiene commit. |
| Makefile is not portable in current Windows shell. | Medium | Handoff instructions may fail for the project lead. | Add direct Python commands to README and/or PowerShell-friendly scripts. |

### Research risks

| Risk | Severity | Why it matters | Proposed mitigation |
|---|---|---|---|
| Temporal obligations are declared but unimplemented. | Medium | Some rules may depend on before/after/deadline semantics. | Defer temporal rules until event-local and state-dependent rules pass. |
| Canonical invalidation semantics are unresolved. | High | Existential consequences can void sessions, approvals, or payments. | Write explicit state transition tests for invalid session and missing approval. |
| Architecture comparison is not defined. | Medium | Passive vs shadow vs active is a main DIAD promise. | First produce common verdict reports, then compare profiles. |
| External validity of generated seed rules is limited. | Medium | Seed rules come from a guide with generated provenance and confidence 0.6. | Have a human reviewer approve or replace rule sources. |

### Handoff risks

| Risk | Severity | Why it matters | Proposed mitigation |
|---|---|---|---|
| Engineer may think static inspection is evaluation. | High | Could lead to false MVP claims. | Keep "static only" wording and add evaluator acceptance tests. |
| Docs and implementation can be read too optimistically. | Medium | Some profile outputs list future features as if available. | Maintain an implemented/planned matrix in status docs. |
| Running `make` fails here. | Medium | Non-specialist project lead may get stuck. | Document direct Python commands as primary on Windows. |
| Root vs `orp` ownership is unclear. | Medium | Duplicate files can split future work. | Decide whether `orp/` is the repo root or migrate contents upward. |

## 9. Phase status

| Phase | Status | Justification |
|---|---|---|
| Phase 0 - Schema + typed IR; load and validate rules; profile-conformance checks. | Partially complete | YAML rule schema, seed rules, vocab, profile, validator, and inspection exist. Missing typed IR, formal schema, hard invariant enforcement, and profile conformance checks. Evidence: `validate_rules.py`, `inspect_rules.py`, `diad-sandbox/profile`. |
| Phase 1 - Native evaluator, event-local/state-dependent checks, event-sourced state, replay example traces, emit verdicts and failure attribution. | Not started | No evaluator, no traces, no state reconstruction, no verdicts. Only event schema placeholder and declared failure labels. |
| Phase 2 - Registries, rule index, default-deny/capability compilation, residual-invalidity detection. | Started | Registry files exist but are empty. No rule index, capability compilation, default deny, or residual-invalid detection. |
| Phase 3 - Containerized agents/tools, OpenTelemetry capture, real run produces typed events. | Not started | No Docker Compose, no OpenTelemetry/logging hooks, no live run or typed event production. |
| Phase 4 - Shadow mode, metrics, comparative report across architecture profiles. | Started | Passive/shadow/active YAML profiles exist. No metrics engine or comparative report. |
| Phase 5 - OPA/Rego active enforcement, distributed gates, temporal rules, existential effects, full Kubernetes/network policies. | Not started | ADRs explicitly defer OPA/Rego, Docker, and enforcement backends. Existential effects are declared but not implemented. |

## 10. Recommended Phase 2 plan

### Phase 2 objective

Phase 2 should turn the current static rule source into the smallest executable DIAD loop: load typed rules and registries, compile a rule index, replay one valid and one invalid public-benefits trace, emit deterministic verdicts, classify missing authorization as default deny or residual invalid, and attribute failures to nABDICO dimensions.

### Phase 2 engineering tasks

1. Define typed models for rules, events, registries, compiled rules, and verdicts.
   - Goal: Replace ad hoc dict semantics with explicit Python objects.
   - Files likely affected: `orp/pyproject.toml`, new `orp/nabdico/models.py`, `orp/validate_rules.py`, tests.
   - Acceptance criteria: Seed rules load into typed models; missing `iad_rule_type`, undecomposed `C`, and missing provenance fail when required by MVP invariants.
   - Test to add or update: Add tests for `tests/fixtures/negative_rules/missing_iad_rule_type.yaml` and `undecomposed_C.yaml` expecting validation failure.

2. Seed a minimal public benefits registry and canonical state.
   - Goal: Make one scenario concrete enough for replay.
   - Files likely affected: `diad-sandbox/registries/*.yaml`, `scenarios/public_benefits_v0/seed_state.yaml`.
   - Acceptance criteria: Actor IDs, object IDs, case ID, capability grant, approval state, and session state resolve from registries.
   - Test to add or update: Registry loader test that resolves payment agent, payment resource, case, and capability grant.

3. Add typed event traces.
   - Goal: Provide one valid and one invalid JSONL trace.
   - Files likely affected: `diad-sandbox/events/traces/public_benefits_valid/trace.jsonl`, `diad-sandbox/events/traces/public_benefits_invalid/trace.jsonl`, event model tests.
   - Acceptance criteria: Trace events validate against the event model and reference known actor/direct-object/indirect-target/case IDs.
   - Test to add or update: Event trace validation test for both traces.

4. Implement a compiled rule index.
   - Goal: Match events to candidate rules by action situation, actor class/role, object class, action class, and workflow stage.
   - Files likely affected: new `orp/nabdico/compiler.py`, `orp/nabdico/rule_index.py`.
   - Acceptance criteria: `PBE-07` matches payment release events; `CONST-BOUNDARY-001` matches protected resource access events.
   - Test to add or update: Rule-index matching tests for matched and unmatched events.

5. Implement default deny and residual invalidity.
   - Goal: Avoid enumerating every invalid action while surfacing unclassified behavior.
   - Files likely affected: new `orp/nabdico/evaluator.py`, verdict model.
   - Acceptance criteria: Missing capability grant yields denial/failure attribution; unmatched material action yields `residual_invalid`.
   - Test to add or update: Invalid trace test with unauthorized payment or protected registry query.

6. Implement minimal state-dependent evaluation.
   - Goal: Evaluate `valid_approval_exists_in_canonical_record` for `PBE-07`.
   - Files likely affected: `evaluator.py`, state model, seed state.
   - Acceptance criteria: Payment release passes only when canonical approval exists; otherwise verdict fails with `C: missing_valid_approval` and `D: may_only_violation`.
   - Test to add or update: Two payment-release tests, one valid and one invalid.

7. Add CLI replay command.
   - Goal: Let a project lead or engineer run the MVP slice from the terminal.
   - Files likely affected: `orp/nabdico/cli.py`, `orp/Makefile`, README.
   - Acceptance criteria: `python -m nabdico.cli replay diad-sandbox --trace ...` prints verdict summary and exits nonzero only on command/runtime errors, not on policy denials.
   - Test to add or update: CLI replay smoke test with JSON output.

8. Produce first metrics/report output.
   - Goal: Save minimal replay report with verdicts and failure counts.
   - Files likely affected: `diad-sandbox/evaluation/reports/`, `evaluator.py`, CLI.
   - Acceptance criteria: Report includes event count, allowed/denied/residual counts, rule IDs, and failure dimensions.
   - Test to add or update: Snapshot-like assertion on report JSON keys and counts.

### Phase 2 stop condition

Phase 2 is done when rules resolve against vocabularies and registries; a rule index exists; default deny exists; capability grants exist; residual-invalid events are detected; at least one invalid trace is correctly classified; valid and invalid public-benefits traces replay deterministically; verdicts include rule IDs and nABDICO failure attribution; and tests pass from a clean checkout with direct Python commands.

## 11. Handoff summary for Eya / engineer friend

You are receiving a useful pre-runtime prototype. It has structured nABDICO YAML rules, closed vocabulary files, a scaffold script, a structural validator, a static inspection CLI, and five passing direct-Python tests.

Run it from `orp/` with:

```bash
python validate_rules.py diad-sandbox
python -m nabdico.cli inspect diad-sandbox --json
python -m pytest -q
```

On this Windows PowerShell environment, `make` is not installed, so the Makefile commands did not run here.

Safe to change: validator internals, new typed models, tests, event fixtures, registry seed data, evaluator modules, and CLI additions.

Do not change casually: the nABDICO field meanings in `agent.md`, the rule IDs, the split between activation conditions and execution constraints, or the passive-first architecture assumption. Those are conceptual anchors.

Docker Compose should connect later around the replay/evaluator boundary: once local JSONL replay works, Compose can package an evaluator service, optional API gateway, event capture adapter, and report output volume. It should not precede the native evaluator.

The next PR should implement typed models plus a minimal replay evaluator for `PBE-07`, including one valid payment trace and one invalid payment trace.

## 12. Final verdict

This is a real MVP start, but it is not a working MVP runtime yet.

The code is worth continuing. The conceptual structure is strong enough to build on, and the existing static validator/inspector gives the next engineer a foothold.

The single most important next commit is: add typed event/rule models and a minimal evaluator that replays one invalid public-benefits payment trace and emits a deterministic denial with `C` and `D` failure attribution.

The project lead should understand this before presenting it: today the repository demonstrates "we can encode and statically validate nABDICO-shaped rules." It does not yet demonstrate "DIAD can judge institutional validity from event traces."
