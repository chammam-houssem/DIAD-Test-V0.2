# Mapper V0.2 data and views

The mapper consumes exactly one generated, versioned data contract:
`map/src/data/mapper-bundle/v0.2/bundle.json`.

```text
Sandbox YAML + vocab + scenarios + CIS + architectures
  → nabdico mapper-bundle diad-sandbox
  → mapper-bundle/v0.2 (manifest, policy, graph, scenarios, CIS)
  → DIAD Policy Evidence Studio
```

The manifest carries the source and bundle checksums, strict-check result, full
and scenario rule counts, compiler/profile versions, and generation time. Run
the command with `--check` in CI to prevent stale data from being presented as
policy evidence.

The current bundle is scenario-led, not test-structure-led. Optional focused
filters remain presentation-only and may never redefine scenario membership.
Rules, graph endpoints, CIS modules, workflows, and binding evidence all retain
their compiler or manifest provenance. The mapper does not invent modules from
text matching or infer object types from labels.

V0.2 P0–P1 includes policy design reading only. Evaluation-report import,
observed/canonical-state overlays, and architecture/run comparison are P2/P3
work and are intentionally absent from this data contract’s UI.
