# Technical Debt Register

Audit date: 2026-07-10

## Cleanup resolution (2026-07-10)

The previous scaffold, duplicate-ID, manifest-selection, happy-path, wrapper,
obsolete-test, mapper-staleness, and legacy-prototype blockers are resolved.
The canonical corpus is the 24-rule union owned by three validated manifests;
strict checking is clean and 122 tests pass. The original audit rows below are
retained as diagnosis history, not as statements of current behavior.

## Resolved audit blockers (historical)

| Priority | Debt item | Evidence | User impact | Architectural impact | Recommended action |
| ---: | --- | --- | --- | --- | --- |
| P0 | Scaffold overwrites populated sandboxes | `scripts/scaffold.py:70-78`, `:347-353`; isolated overlay caused 8 rule failures | Normal quick-start command can break a valid corpus | Source-of-truth inversion and vocabulary loss | Refuse non-empty target by default; add explicit `--force`; seed every vocab consistently |
| P0 | Duplicate rule IDs are accepted | 27 compiled records, 24 unique IDs; duplicates at root and public-benefits paths | Counts/goldens disagree; ambiguous rule selection | IR identity and graph semantics are unsafe | Add duplicate-ID compiler error; decide root legacy disposition |
| P0 | Graph silently collapses duplicate IDs | `nabdico/ir/graph.py:102-143` | UI can hide compiled records | Compile/graph no longer describe same corpus | Fail before graph construction |
| P0 | Scenario manifests are not executed | `nabdico/frontend/load.py:37-47` | Users cannot trust manifest selection/dependencies | Scenarios are folders, not institutional experiment packages | Add manifest loader/schema and dependency resolution |
| P1 | “Happy path” contradicts default seed | Header expectation at `happy_path.header.yaml:6-7`; empty seed at `seed_state.yaml:1`; verified 1/4/3 result | Researcher misreads a failing baseline as success | Fixture cannot serve as a truthful oracle | Add a valid stored seed or rename/restate fixture; preserve negative fixture separately |
| P1 | Validation wrapper is not runnable from checkout | `scripts/validate_rules.py:7`; verified `ModuleNotFoundError` | Documented compatibility command fails | Duplicate unsupported CLI surface | Prefer module CLI; make wrapper bootstrap root path or require installation explicitly |

## Resolved cleanup debt (historical)

| Priority | Debt item | Evidence | User impact | Architectural impact | Recommended action |
| ---: | --- | --- | --- | --- | --- |
| P1 | Fixed 24-rule expectations | `tests/test_scenarios.py:80-82`, `tests/test_phase1a.py:48`, `:172-183` | Four current test failures | Tests encode layout accident | Assert manifest/unique-ID contracts after duplicate decision |
| P1 | Stale compiled golden | `tests/test_phase1a.py:85-88` | One failure | Regeneration now would bless duplicate/stale rules | Do not regenerate until canonical corpus is settled |
| P1 | Removed `inspect` still tested | `tests/test_inspect_rules.py:26-47`; CLI choices at `nabdico/cli.py:96-130` | Three failures/confusing docs | Two inspection models coexist | Decide: restore as compiled-IR inspect or retire module/tests |
| P1 | Deleted root validator still tested | `tests/test_validate_rules.py:7-53` | Two failures | Compatibility surface drift | Point to supported CLI/script and update assertions |
| P1 | Windows tests hardcode `python3` | `tests/test_inspect_rules.py:28`, `tests/test_validate_rules.py:9,48` | Alias may not exist on Windows | Non-portable subprocess tests | Use `sys.executable` |
| P2 | Root docs report old counts/status | `README.md:14-16`; `map/README.md:183-195`; `docs/MAPPER_VIEWS.md:22-28` | Conflicting claims | Evidence ledger drifts | Update after corpus decision, with physical/unique distinction |
| P2 | `orp/` duplicates obsolete project | `orp/nabdico/`, `orp/tests/`, `orp/diad-sandbox/`; excluded by `pyproject.toml:23-25` | Users can run wrong CLI | Maintenance duplication | Archive clearly or rely on Git history |
| P2 | Legacy B shapes silently accepted | `frontend/model.py:26-32` allows extras; root boundary/payment use nested B | Invalid semantic data passes check | Missing objects in IR | Reject legacy nested B in current profile or migrate explicitly |

## Remaining architectural debt

| Priority | Debt item | Evidence | User impact | Architectural impact | Recommended action |
| ---: | --- | --- | --- | --- | --- |
| P1 | Global vocabulary for all domains | `frontend/resolve.py:32-38` loads every vocab file | Adding domains increases collisions and scaffold risk | No domain/scenario isolation | Introduce core/domain/scenario/CIS imports without weakening validation |
| P1 | Scoped strict check validates unrelated CIS modules | `nabdico/cli.py:45-52` | One domain can block another scenario check | Repository and scenario integrity are conflated | Provide repository strict check plus scenario dependency-closure check |
| P1 | Profile support is pooled | `compiler.py:48-54`; `typecheck.py:37-43` | Rule profile name itself is not enforced | v0.1/v0.2 semantics can blur | Resolve and validate each rule's declared profile |
| P1 | Obligations are rule-ID hardcoded | `runtime/evaluator.py:146-189` | Only three PBE obligations work | Runtime duplicates authored semantics | Add obligation signatures to versioned IR at concrete migration trigger |
| P1 | Event/fact/predicate/state tables are code-global | `evaluator.py:192-273`, `:347-471`; `state.py:266-327` | New domain requires code edits | CIS/module ownership remains partial | Move reviewed adapters/resolvers to versioned registries/bindings |
| P1 | Architecture profiles are labels, not treatments | `architectures/*.yaml`; no loader; evaluator copies header value | “passive/shadow/active” can be overclaimed | No comparison semantics | Add profile loader, treatment fidelity, and separate behavioral/counterfactual modes |
| P2 | O consequences are not executed | Evaluator only copies `rule.consequence` (`evaluator.py:690-768`) | Report says what should happen, not whether it happened | Nested/consequence semantics unresolved | Decide response-event evaluation versus executable enforcement separately |
| P2 | Metrics labels are uncontrolled/unaggregated | `frontend/model.py:82`; report fields `evaluator.py:99-126` | Cannot obtain named policy metrics | Comparison layer absent | Add metrics vocabulary, definitions, denominators, aggregation |
| P2 | No general temporal `n` | Typecheck/lowering only; three obligation specs | Sequence claims are bounded | Temporal semantics live outside grammar | Version temporal/obligation IR and tests |
| P2 | No retroactive/dependency invalidation | `runtime/state.py:9-12` | Cannot model later-voided authority | Canonical history is prospective only | Adopt status intervals and versioned dependency policy after TBD decision |

## Map and user-experience debt

| Priority | Debt item | Evidence | User impact | Architectural impact | Recommended action |
| ---: | --- | --- | --- | --- | --- |
| P1 | Mapper regeneration is whole-only | `map/regen-data.py:62-71` | Cannot open a generated scenario graph directly | UI views and scenario operations are separate systems | Add scenario bundle input/output or manifest-aware generator |
| P2 | No CLI output option | Compile/graph/evaluate print only | PowerShell 5.1 redirection risks UTF-16 | Artifact workflow is shell-dependent | Add `--output` with UTF-8/no-BOM writes |
| P2 | No `serve-map` convenience command | Vite command exists; no Python/server CLI | User must know Node/Vite | Minor UX gap | Document Vite first; add wrapper only if useful |
| P2 | Trace fixtures hard to discover | Only public-benefits has trace folder; other scenario manifests do not list traces | Unclear what can be evaluated | Scenario packages incomplete | Add manifest trace index and expected-result metadata |
| Resolved in this audit | Missing user-facing repository/terminal documentation | Five guides added under `docs/` | Previous workflow was spread across stale READMEs | Documentation now distinguishes integrity, scenario, map, and evaluation | Maintain the five guides when CLI/corpus contracts change |

## Future enhancements

| Priority | Item | Why it is not an immediate fix |
| ---: | --- | --- |
| P3 | Real-agent execution and OTel/MCP/A2A adapters | Deterministic institutional core should remain independently testable |
| P3 | Runtime trace overlays in mapper | Structural graph must be stable first |
| P3 | Behavioral architecture comparison harness | Requires genuine treatments, matched runs, metrics, and fidelity checks |
| P3 | Cross-domain CIS reuse proof | Requires at least two research-grade domains and stable module interfaces |
| P3 | `serve-map` and run-bundle commands | Useful after scenario/output contracts are settled |

## Scenario and legacy disposition

| Item | Current classification | Recommended disposition |
| --- | --- | --- |
| `public_benefits_v0` | Runtime regression fixture | Keep canonical; repair seed/trace truthfulness |
| `simple_identity_activation_v0` | CIS/compiler/mapper fixture | Keep; label demonstration; add traces only if promoted |
| `document_disclosure_v0` | Compiler/mapper fixture | Keep; label demonstration; add CIS manifests/traces only if promoted |
| Root duplicate rule directories | Archived history | Kept under `examples/legacy/root_rules/`, outside compiler scans |
| `orp/` | Removed obsolete prototype | History remains available through Git |
| View manifests | UI lenses | Keep; do not call scenarios |
| Architecture YAML | Design examples | Keep but mark non-executable until loader exists |
