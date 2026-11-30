#!/usr/bin/env python
"""Regenerate the full-library mapper data (rules.json, graph.json, views.json) as UTF-8.

Use this instead of:

    python -m nabdico.cli compile diad-sandbox > map/src/data/rules.json

On Windows PowerShell 5.1 the `>` redirect writes UTF-16, which Vite's JSON
loader cannot parse — the app shows a blank page and `npm run build` fails with
"Failed to parse JSON file". This script captures the compiler output and writes
it as clean UTF-8, regardless of shell.

    python map/regen-data.py        # from the repo root
    python regen-data.py            # from inside map/
    npm run regen-data              # from inside map/

The compiler always runs over the whole sandbox. The committed data is always
the full compiled rule library — there is no per-demo regen anymore. `views.json` is
an index of `diad-sandbox/views/*.yaml` manifests plus a synthetic "Full Rule
Library" entry; the running app (App.jsx) reads that index and filters the
full library client-side when the user picks a test structure from the
in-app selector. Generated map_edges/component_links/expanded_edges are
preserved exactly — nothing is hand-authored here.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

MAP_DIR = Path(__file__).resolve().parent
EXPERIMENTAL_ROOT = MAP_DIR.parent
REPO_ROOT = EXPERIMENTAL_ROOT.parent
SANDBOX_DIR = EXPERIMENTAL_ROOT / "diad-sandbox"
OUT = MAP_DIR / "src" / "data" / "rules.json"
GRAPH_OUT = MAP_DIR / "src" / "data" / "graph.json"
VIEWS_OUT = MAP_DIR / "src" / "data" / "views.json"
VIEWS_DIR = SANDBOX_DIR / "views"


def _write_utf8(path: Path, data) -> None:
    # Deterministic UTF-8, LF only, no BOM — what Vite's JSON loader expects.
    text = json.dumps(data, indent=2, sort_keys=True) + "\n"
    path.write_bytes(text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8"))


def _run_cli(*args: str) -> bytes:
    # Force the child process to emit UTF-8 so decoding is unambiguous.
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
    result = subprocess.run(
        [sys.executable, "-m", "nabdico.cli", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        env=env,
    )
    if result.returncode != 0:
        sys.stderr.write(result.stderr.decode("utf-8", errors="replace"))
        raise SystemExit(result.returncode)
    return result.stdout


def _compile_sandbox() -> list:
    stdout = _run_cli("compile", str(SANDBOX_DIR))
    # Fail loudly if the compiler ever emits something that isn't valid JSON,
    # so we never write a broken data file the UI imports.
    return json.loads(stdout.decode("utf-8"))


def _compile_graph() -> dict:
    stdout = _run_cli("graph", str(SANDBOX_DIR))
    return json.loads(stdout.decode("utf-8"))


def _build_views_index(all_rule_ids: list) -> list:
    views = [
        {
            "view_id": None,
            "name": "Full Rule Library",
            "description": "All compiled nABDICO rules in diad-sandbox.",
            "rule_ids": all_rule_ids,
        }
    ]
    for path in sorted(VIEWS_DIR.glob("*.yaml")):
        manifest = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        views.append(
            {
                "view_id": manifest.get("view_id", path.stem),
                "name": manifest.get("name", path.stem),
                "description": manifest.get("description", ""),
                "rule_ids": list(manifest.get("rule_ids") or []),
            }
        )
    return views


def main() -> int:
    rules = _compile_sandbox()
    graph = _compile_graph()
    all_rule_ids = [rule["rule_id"] for rule in rules]

    _write_utf8(OUT, rules)
    _write_utf8(GRAPH_OUT, graph)
    views = _build_views_index(all_rule_ids)
    _write_utf8(VIEWS_OUT, views)

    print(f"Wrote {OUT} ({len(rules)} rules, full library, UTF-8)")
    print(f"Wrote {GRAPH_OUT} ({len(graph['nodes'])} nodes, {len(graph['edges'])} edges)")
    print(f"Wrote {VIEWS_OUT} ({len(views)} test structures: {', '.join(v['name'] for v in views)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
