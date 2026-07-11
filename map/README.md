# DIAD Policy Evidence Studio

Read-only policy-research workspace over a compiler-owned `mapper-bundle/v0.2`.
It is useful for ex ante institutional analysis; trace overlays and design
comparison are deliberately deferred to P2/P3.

## Run and verify

```powershell
cd map
npm install
npm run regen-data
npm run dev
```

`npm run regen-data` delegates to `nabdico mapper-bundle diad-sandbox` and
writes the one authoritative frontend input:
`src/data/mapper-bundle/v0.2/bundle.json`.

Validate a committed export without rewriting it:

```powershell
python -m nabdico.cli mapper-bundle diad-sandbox --output map/src/data/mapper-bundle/v0.2 --check
```

The command fails when source checksums, strict validation, rule counts,
scenario memberships, or the bundle checksum no longer match the compiler.

## Workspace

- **Research home** starts with scenario cards, compilation status, CIS coverage,
  and linked architecture manifests.
- **Policy map** coordinates actor responsibilities, typed institutional objects,
  and manifest-declared CIS module lifecycle information.
- **Statement** and **Nested statement** networks progressively disclose the
  compiler-derived component graph.
- The persistent **Evidence dossier** makes source text, provenance, formal
  decomposition, conditions, runtime metadata, metrics, consequences, and
  scenario membership inspectable without opening JSON or YAML.

The nested view reads in institutional order:

`Actor → Deontic → Aim → Conditions → Object/entity → Or else`

Activation and execution conditions remain distinct parallel lanes after Aim.
Only compiled components are rendered: missing components are disclosed as
“not declared” in the dossier, not synthesized as institutional facts.

## Data integrity

The bundle contains full compiled policy rules, the component graph, scenario
manifests, linked architecture profiles, and CIS module/workflow manifests.
Every graph node identifies compiler provenance; every graph edge preserves its
compiler derivation. CIS binding labels are manifest-declared evidence only,
never a runtime verdict. Object presentation follows `direct_object_kind`; no
browser text matching invents an object type or institutional module.

## Tests

```powershell
python -m pytest tests/test_mapper_bundle.py -q
npm run test
npm run test:browser
npm run build
```

The mapper tests cover scenario-home flow, accessibility, nested component
order, and a browser-level research-home-to-dossier path. Install Playwright’s
browser runtime in CI or locally before running `test:browser`.
