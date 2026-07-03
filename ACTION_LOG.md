# DIAD Implementation Action Log

Session date: 2026-06-28

## Repository Guide

- Created `AGENTS.md` as a contributor guide titled "Repository Guidelines".
- Documented repository structure, local commands, coding style, testing expectations, PR guidance, and agent-specific notes.

## Sandbox Initiation

- Read `agent.md` and used its folder-structure guidance as the source of truth.
- Ran the scaffold process to create `diad-sandbox/`.
- Generated the initial sandbox folders for profile, vocab, rules, registries, scenarios, architectures, events, and evaluation.
- Validated the initial 3 seed rules:
  - `CONST-BOUNDARY-001`
  - `CONST-SESSION-001`
  - `PBE-07`

## Phase 1A Implementation

- Added Python project metadata in `pyproject.toml`.
- Added the `nabdico/` package with compiler-facing modules:
  - YAML loading and Pydantic Rule AST models.
  - Vocabulary resolution.
  - Type/profile checks.
  - Versioned `CompiledRule` model.
  - Rule lowering from YAML AST to stable IR JSON.
  - Versioned `TypedEvent` model.
  - CLI commands: `nabdico check` and `nabdico compile`.
- Replaced `validate_rules.py` with a compatibility wrapper over the new compiler path.
- Added Phase 1A tests for:
  - successful validation of seed rules;
  - deterministic compilation;
  - malformed rule rejection;
  - CLI behavior;
  - typed event contract validation.
- Installed local dependency `pydantic>=2` to run the compiler and tests.
- Verification result at the end of Phase 1A:
  - `python -m nabdico.cli check diad-sandbox`: 3 rules checked, 0 failures.
  - `python validate_rules.py diad-sandbox`: 3 rules checked, 0 failures.
  - `python -m pytest -q`: 6 passed.

## Phase 1B Implementation

- Expanded the public-benefits rule corpus.
- Added operational rules:
  - `PBE-01`
  - `PBE-02`
  - `PBE-03`
  - `PBE-04`
  - `PBE-05`
  - `PBE-06`
  - `PBE-08`
- Kept existing `PBE-07`.
- Added constitutive rule:
  - `CONST-VALID-APPROVAL-001`
- Kept existing constitutional rules:
  - `CONST-SESSION-001`
  - `CONST-BOUNDARY-001`
- Clarified the rule-count state:
  - The roadmap core is 10 rules: 8 PBE rules plus 2 constitutive rules.
  - The sandbox currently validates 11 total rule files because `CONST-BOUNDARY-001` is retained as an additional guard.
- Expanded controlled vocabularies for new actions, conditions, and consequences.
- Populated seed registries:
  - `actor_registry.yaml`
  - `object_registry.yaml`
  - `capability_registry.yaml`
- Hardened compiler behavior:
  - Added `constituted_conditions` to the rule AST.
  - Added component-condition linking.
  - Added map-ready `CompiledRule` fields:
    - `component_links`
    - `map_edges`
  - Added map edges for A, B, I, C activation, C execution, n nesting, and component-condition links.
  - Added validation for malformed nesting fields.
- Added golden compiled output:
  - `tests/golden/compiled_rules.json`
- Updated tests to cover:
  - the full rule corpus;
  - the 10-rule roadmap core inside the 11-file sandbox corpus;
  - golden compiled JSON stability;
  - component links for scoped session and valid approval;
  - malformed nesting rejection;
  - unknown vocabulary rejection;
  - required `TypedEvent` fields.
- Updated `scaffold.py` so future generated sandboxes reuse the Phase 1B seed files.

## Final Verified Commands

- `python -m nabdico.cli check diad-sandbox`
  - Result: 11 rules checked, 0 failures.
- `python validate_rules.py diad-sandbox`
  - Result: 11 rules checked, 0 failures.
- `python -m nabdico.cli compile diad-sandbox`
  - Result: 11 compiled rules.
- `python -m pytest -q`
  - Result: 11 passed.

## Current Phase Status

- Phase 1A is complete.
- Phase 1B is implemented and passing.
- The project is still in Phase 1 until contracts are formally frozen and a CI-style command/check is added.
- Recommended next step: Phase 1C, focused on contract freeze documentation, schema stability checks, and a single repeatable validation command for Phase 2 handoff.

## Closing note

This file stops at Phase 1B. Every round of work since (Phase 2 mapper
viewers, expanded edges + global component graph, the document-disclosure
demo, the repository cleanup that split rules into scenario-scoped rule sets
and added `--scenario` compiler scoping) is recorded in
**`NABDICO_CHANGES_LOG.md`**, which is now the ongoing ledger for changes to
`nabdico/` core, `rules/`, `vocab/`, and `registries/`. Consult that file for
anything after 2026-06-28.
