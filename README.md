# nABDICO Orchestrator — skill package

The operating manual for the AI that runs the DIAD Sandbox using nABDICO. The
orchestrator authors institutional rules, encodes them, scaffolds the repo, and
wires rules to the trace evaluator. It is **not** a test agent.

## Contents

- **`agent.md`** — the skill. Read this first. Covers the component grammar,
  the sentence → nABDICO transformation procedure, statement-type classification,
  the rule file format, worked examples, folder structure, event/evaluator wiring,
  coding reliability, and the open-decision register.
- **`templates/`** — copy-don't-retype YAML skeletons:
  - `rule_regulative.yaml`, `rule_constitutive.yaml`
  - `event_schema.yaml`, `architecture_profile.yaml`
- **`scripts/`**
  - `scaffold.py [target]` — generate a working `diad-sandbox/` repo with the MVP
    vocabulary, profile, example rules, and three architecture profiles.
  - `validate_rules.py <sandbox>` — enforce the invariants (vocabulary is law,
    provenance present, C split, every rule checkable from typed events).
- **`references/`** — reserved for IG/IAD reference notes you add later.

## Quick start

```bash
python scripts/scaffold.py diad-sandbox
python scripts/validate_rules.py diad-sandbox
```

## Grounding

Built from the *nABDICO Guide Draft v0.1* and the *Reading the call deeply* deck.
nABDICO is an IG-compatible runtime/evaluation profile (ABDICO + nADICO + IG 2.0),
not a replacement grammar. Several design choices are intentionally open — see
§10 of `agent.md`; respect them, don't silently resolve them.
