# Sources

This mapper (`map/`) is an independent implementation, but its "Nested
Statement Network" and "Component Level Network" viewers deliberately adapt a
few structural and visual ideas from the **INA Mapper** (institutional
statement mapper) tool, which was vendored for reference at
`INA-Mapper-Raw/Mapper-tool-main/` during development and has since been
removed from this repository (nothing here ever imported it; it was
source-only, read-only reference material).

## What was adapted

- **Parent-container / child-node pattern.** Rendering each institutional
  statement as a parent "statement" node with its A/B/I/C components as real,
  independently-addressable child nodes inside it — rather than one opaque
  box with component labels drawn as plain text. See
  `map/src/lib/nestedTransform.js` and `map/src/components/nestedNodes.jsx`.
- **Statement-box styling.** The rounded statement container with a
  type/level legend tag, distinguishing regulative vs constitutive statements
  by background/border color (`.nested-statement`, `.nested-statement--constitutive`
  in `map/src/index.css`).
- **Position-preservation idea.** The principle that a layout algorithm should
  be able to accept prior node positions and preserve them across data
  reloads, rather than recomputing a fresh layout every time (referenced as a
  future extension point in `map/src/lib/transform.js`'s docstring; not
  implemented today since all three of our viewers are read-only).

## Full analysis

The detailed structural comparison between INA Mapper's component network and
ours — what we adopted, what we deliberately diverged on (e.g.
`derivation.mode` in place of INA's `driven_by`), and why — is in
[`docs/COMPONENT_LEVEL_NETWORK_COMPARISON.md`](../docs/COMPONENT_LEVEL_NETWORK_COMPARISON.md).

For the interactive-editing patterns INA Mapper has that we do not (draggable
component nodes, live edge rerouting, a table/form rule-authoring view feeding
the same store as the network views) — kept as a design reference for a
possible future editing path, not something in use today — see
[`docs/fix_mapper.md`](../docs/fix_mapper.md), written just before the
vendored copy was deleted from this repository.

## License note

INA Mapper is a third-party open-source project; only ideas/patterns
described above were adapted, no code was copied into this repository.
