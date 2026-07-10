# Orp Workspace

This folder is the organized nABDICO / DIAD Sandbox environment. It contains the
rule-authoring guide, validation tools, example sandbox content, and test suite
for the MVP workflow.

## What DIAD and nABDICO are

DIAD stands for Digital Institutional Analysis and Development. It is the
sandbox environment for modeling how institutions behave when rules are encoded
in a machine-readable form and replayed against typed event traces.

nABDICO is the execution-oriented profile used inside DIAD. It adapts the
Institutional Grammar idea of institutional statements into a form that can be
validated, inspected, and eventually evaluated deterministically. In practice,
this means:

- rules are written as structured YAML rather than loose prose
- actor, direct/indirect object, action, condition, and consequence classes are grounded in a
  controlled vocabulary
- context is decomposed into activation conditions and execution constraints
- provenance is recorded so a rule can be traced back to a source sentence
- the same rule set can be replayed over traces to produce consistent verdicts

The core idea is simple: turn institutional rules into a machine-checkable form,
then test whether observed events conform to those rules.

## How the system works

1. A policy or institutional rule is translated into an nABDICO statement.
2. That statement is encoded as YAML in the sandbox.
3. The validator checks whether the rule satisfies the MVP invariants.
4. The rule can be inspected or later evaluated against typed events and
   reconstructed canonical state.
5. The resulting verdicts can be used to measure compliance, identify failures,
and compare institutional architectures.

## Repository schema

```text
orp/
├── README.md                 # workspace overview and schema
├── agent.md                  # operating manual for rule authoring
├── scaffold.py               # creates the sandbox structure
├── validate_rules.py         # validates rule files against the MVP contract
├── pyproject.toml            # Python packaging metadata
├── diad-sandbox/             # generated sandbox content
│   ├── README.md
│   ├── profile/
│   ├── vocab/
│   ├── rules/
│   ├── registries/
│   ├── scenarios/
│   ├── architectures/
│   ├── events/
│   └── evaluation/
├── docs/                     # project notes and status documents
├── nabdico/                  # inspection/CLI package
├── scripts/                  # helper copies of scaffold/validator entrypoints
└── tests/                    # validation and inspection tests
```

## Core data schema

- Rules are YAML files under [diad-sandbox/rules](diad-sandbox/rules) and must include:
  - `rule_id`
  - `statement_type`
  - `institutional_level`
  - `source`
  - `A`, `B`, `I`, `C`, `runtime`
- Controlled vocabularies live in [diad-sandbox/vocab](diad-sandbox/vocab) and are
  the authoritative source for actor/object/action/condition/consequence classes,
  including B object type (`direct` or `indirect`) and direct object kind
  (`file`, `database`, or `tool`).
- Event traces are defined by [diad-sandbox/events/event_schema.yaml](diad-sandbox/events/event_schema.yaml).
- Scenarios and registries bind the rules to concrete cases in
  [diad-sandbox/scenarios](diad-sandbox/scenarios) and
  [diad-sandbox/registries](diad-sandbox/registries).

## Quick start

```bash
python3 -m pip install --user pyyaml pytest
python3 scaffold.py diad-sandbox
python3 validate_rules.py diad-sandbox
python3 -m pytest -q
```

## Current status

The environment currently supports:

- sandbox scaffolding
- rule validation against the MVP invariants
- rule inspection and static summaries
- automated tests for validation and inspection

The runtime evaluator and replay engine are still the next milestone beyond the
current static validation layer. In other words, the workspace already has the
institutional rule schema and validation machinery; it is now poised to add the
next step: replaying event traces and generating verdicts from them.
