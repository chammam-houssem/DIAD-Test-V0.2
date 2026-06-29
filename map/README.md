# DIAD Rule Map

A standalone, read-only visualization of the compiled DIAD / nABDICO rules as a
component network (React + [React Flow](https://reactflow.dev)). No backend, no API.

## Workflow

Regenerate the data the UI reads, then start the UI:

```powershell
cd map
npm install
npm run regen-data   # writes src/data/rules.json as UTF-8 (see note below)
npm run dev
```

(`bash` / `zsh` / PowerShell 7+ users can chain with `&&`; PowerShell 5.1 cannot,
so run the lines separately.) Open the printed local URL (usually
http://localhost:5173).

### ⚠️ Do not use `>` to generate the data on Windows PowerShell 5.1

This looks correct but **breaks the app**:

```powershell
python -m nabdico.cli compile diad-sandbox > map/src/data/rules.json   # BAD on PS 5.1
```

PowerShell 5.1's `>` redirect writes **UTF-16**, which Vite's JSON loader cannot
parse — you get a blank page and `npm run build` fails with "Failed to parse JSON
file". Use `npm run regen-data` (or `python map/regen-data.py`) instead; it always
writes clean UTF-8. PowerShell 7+ writes UTF-8 by default, so the `>` form is fine
there.

## What you see

Two viewers, switchable from the tabs in the top bar:

### 1. Component Network (full relation graph)

- **Left panel** — all compiled rules, each with a `statement_type` badge
  (regulative / constitutive), `institutional_level`, `workflow_stage`,
  `iad_rule_type` tags, and nesting metadata. Click a rule to focus its subgraph
  (unrelated nodes/edges dim); click again to clear.
- **Canvas** — every grammar component is its own node. Nodes are the unique
  endpoints from each rule's `map_edges`, laid out in columns by type (actors →
  activation conditions → rules → objects/actions/execution conditions → nesting
  hubs).

### 2. Component Level Network (simpler, statement-centric)

Each rule is rendered as a single **statement box** with its grammar components
laid out inside in institutional order (activation condition → actor → deontic →
aim → objects, with execution constraints below). Constitutional institutions sit
in the left column; operational rules in the right column. The only cross-box
edges are the rule-to-rule constitutive links (`component_condition`), drawn in
green and labelled with the condition name — so you can see at a glance which
operational rules depend on which constitutional institutions.

### Edge colors

| Edge | Color | Meaning |
| --- | --- | --- |
| `A` | purple | actor → rule |
| `B` | blue | rule → object |
| `I` | teal | rule → action/aim |
| `C.activation` | orange dashed | condition → rule |
| `C.execution` | orange solid | rule → condition |
| `component_condition` | red (labelled) | rule → rule (constitutive link) |
| `n` | grey thin | rule → nesting hub |

## Known data gap (rendered honestly)

Four rules (PBE-03, PBE-04, PBE-06, PBE-08) declare horizontal nesting
(`before` / `after`) but name no partner rule anywhere in the data. Their `n`
edge therefore points to a shared generic `nesting:horizontal` hub node, and the
nesting type is shown as metadata on the rule card. No rule-to-rule nesting edges
are invented.

## Architecture

- `src/lib/transform.js` — converts `rules.json` → React Flow `{ nodes, edges }`
  plus a deterministic layered layout and a `relatedIds` focus helper.
- `src/components/nodeTypes.jsx` / `edgeTypes.jsx` — per-type node styles and the
  edge color vocabulary.
- `src/components/RuleList.jsx` / `RuleGraph.jsx` — the two panels.
- `src/App.jsx` — wiring (`useState` only; no state-management library).

The data is the only coupling to Phase 1 — regenerate `rules.json` whenever the
rules in `diad-sandbox/` change.
