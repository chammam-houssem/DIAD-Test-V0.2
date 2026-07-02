# nABDICO Changes Log

Every touch to `nabdico/` core, `rules/`, `vocab/`, or `registries/` is recorded
here with what changed, why, and whether it is additive or semantics-modifying.

## 2026-07-02 — Document-disclosure demo scenario (6 statements, red in-progress files)

**`registries/`: ZERO changes.** All changes below are additive; no existing
rule file or vocabulary entry was modified or removed.

### rules/demo/document_disclosure/ — 6 new rule files (additive)

- `DOC-INTAKE-001`, `DOC-REDACT-001`, `DOC-APPROVE-001`, `DOC-PUBLISH-001`
  (regulative, operational) and `CONST-REDACTION-001`, `CONST-CLEARANCE-001`
  (constitutive, constitutional).
- Why: a requested mapper showcase — an object-oriented public-records
  disclosure pipeline. The four operational statements chain through generated
  `emit_<x>` → activation `event_activation` edges (intake → redaction →
  release approval → publication); approval and publication each hang off a
  constitutive institution through registry-resolved `component_condition`
  links (`valid_redaction_exists`, `release_clearance_exists`).
- Object-oriented: every B is a direct `file` object with validity-relevant
  properties. Three files carry `canonical_status: in_progress` ("being worked
  on"); the published record carries `canonical_status: published`.
- New view manifest `views/document_disclosure_demo.yaml` (additive).

### vocab/ — additive appends only (no existing entry touched)

- `action_classes`: + register, redact, approve_release, publish.
- `actor_roles`: + records_clerk, redaction_officer, review_counsel,
  publication_agent.
- `object_classes`: + records_request_file, working_document, release_package,
  public_disclosure_record.
- `direct_object_kinds`: + file — aligns vocab with agent.md §5's canonical
  `object_kind: file | database | tool` (the vocab previously lacked `file`).
- `condition_classes`: + 16 entries for the pipeline's activation conditions,
  execution constraints, constituting properties, and constituted conditions
  (records_request_received … no_open_privacy_hold). Required because
  vocabulary is law: rules may only use registered class names, and the
  component/event links only wire through registry entries.

### nabdico/ir/lower.py — additive

- The B component endpoint in `expanded_edges` now carries the rule's B
  `properties` (when present). Why: the frontend colors in-progress files red
  from compiled endpoint metadata instead of guessing; B properties were
  previously dropped during lowering. Additive: a new optional key inside an
  endpoint dict; no existing key changed.

### nabdico/ir/graph.py — additive

- Component graph nodes copy endpoint `properties` into `GraphNode.data` so
  the nested viewer sees them. No model field changes.

### Outside nabdico core (for completeness)

- `map/src/`: object nodes/chips with compiled `canonical_status: in_progress`
  render red in all three viewers; the nested view now orders statements by
  the compiled workflow chain (topological over `event_activation`).
- `tests/`: corpus counts updated 14 → 20; new pipeline test
  (`test_document_disclosure_pipeline_is_layered_and_marks_wip_files`);
  goldens regenerated.

## 2026-07-02 — Addressable component endpoints (`expanded_edges` + global component graph)

**`rules/`, `vocab/`, `registries/`: ZERO changes.** No rule file, vocabulary
file, or registry file was created, modified, or deleted. The entire change is
additive at the compiler/IR/mapper layers.

### nabdico/ir/model.py — additive

- Added one field to `CompiledRule`: `expanded_edges: list[dict] = []`.
- Why: the spec requires compiled JSON to carry endpoint-enriched edge data so
  the frontend never guesses institutional endpoints. A per-rule field next to
  the existing `map_edges` was the minimal way to serialize it.
- Additive: the field defaults to empty, `stable_dict()` output for all other
  fields is byte-identical to before (verified against the previous golden
  file), and pre-existing compiled JSON without the field still validates.
  No existing IR field changed meaning. `map_edges` and `component_links` are
  untouched and remain backward compatible.

### nabdico/ir/lower.py — additive

- `lower_rule` now also emits `expanded_edges`: the same institutional linkage
  it already serialized into `map_edges`, re-serialized with stable component
  ids (`rule::<rule_id>::<component>::<label>` for statement-owned endpoints,
  `<kind>::<name>` for shared vocabulary endpoints such as
  `actor_class::external_agent`), an `interface` classification
  (`resource` = A/B/I, `event_condition` = C.activation/C.execution/
  component_condition, `workflow` = event_activation), and
  `derivation: {mode: explicit | compiled}` (inferred/manual are reserved).
- Cross-rule links are **not re-derived** here: they arrive from the compiler's
  existing linking pass (`component_links` / event links) and are only
  serialized with endpoint metadata.
- Naming decision (per Task 5 amendment): the field is `derivation.mode`.
  No `driven_by` exists anywhere in `nabdico/` core (it appears only in the
  read-only `INA-Mapper-Raw/` reference sources), so `derivation` was adopted
  and `driven_by` was not introduced.

### nabdico/compiler.py — additive API; linking now registry-gated

- The pre-existing condition→constitutive-rule linking (`_component_index`,
  `_links_for_rule`) and `emit_<x>`→activation event linking (`_event_index`,
  `_event_links_for_rule`) stay where they were — the compiler keeps owning
  institutional semantics; nothing moved to the mapper/view layer.
- Correctness change (per the condition-matching amendment): a label-equality
  match now only wires an edge when the label resolves through the condition
  registry (`vocab/condition_classes`). A label exposed by a constitutive rule
  (constituted condition or synthesized `<entity>_exists`) that is **not** a
  registry entry is surfaced as a `LinkGap(kind="condition_not_in_registry")`
  instead of being indexed — the linking analogue of the evaluator's
  unclassified-action signal.
- On the current rule corpus this changes **nothing**: every linked label is
  already a `condition_classes` entry, so `map_edges`, `component_links`, and
  all compiled output are identical (verified against the previous golden
  file). The gate only affects future rules that would otherwise link on
  unregistered free text.
- New additive API: `compile_sandbox_detailed()` returning
  `SandboxCompilation(rules, gaps)`; `compile_sandbox()` is unchanged in
  signature and behavior.

### nabdico/ir/graph.py — new module (additive)

- `ComponentGraph` (versioned `component-graph/v0.1`): the global component
  graph over all compiled rules. Contains the nested per-statement graph
  (statement container nodes with component child nodes via `parent`) and the
  shared-vocabulary graph (one node per actor/object/action/condition class),
  plus all expanded edges and the link gaps.
- Built purely from `expanded_edges` — no condition matching is re-derived.
- `rules_referencing(global_id)` answers queries like "all rules referencing
  `actor_class::external_agent`" (tested).

### nabdico/cli.py — additive

- New subcommand `nabdico graph <sandbox>` emitting the global component graph
  JSON. `check` and `compile` are unchanged.

### Outside nabdico core (for completeness)

- `map/regen-data.py`: also writes `map/src/data/graph.json` (view-filtered
  when `--view` is used). Generated only; never hand-edited.
- `map/src/`: new read-only "Nested Statement Network" view (statement
  containers with component child nodes; cross-rule edges attach to compiled
  component endpoints). Existing views untouched.
- `tests/test_component_graph.py`: new tests for the output shape, endpoint
  attachment, registry-gap surfacing, demo-view component-level links, the
  global-graph query, determinism, and a golden `component_graph.json`.
- `tests/golden/compiled_rules.json`: regenerated — differs from the previous
  version **only** by the added `expanded_edges` field per rule.

### Known divergence flagged (not fixed)

- `agent.md` §6.1's worked example shows `CONST-BOUNDARY-001` with
  `object_class: protected_registry`; the repo rule binds
  `protected_internal_resource`. Left as-is (rules/ untouched); noted in
  `tests/test_component_graph.py`.
