#!/usr/bin/env python
"""Regenerate map/src/data/rules.json (and view.json) as UTF-8.

Use this instead of:

    python -m nabdico.cli compile diad-sandbox > map/src/data/rules.json

On Windows PowerShell 5.1 the `>` redirect writes UTF-16, which Vite's JSON
loader cannot parse — the app shows a blank page and `npm run build` fails with
"Failed to parse JSON file". This script captures the compiler output and writes
it as clean UTF-8, regardless of shell.

Full library (all compiled rules):

    python map/regen-data.py        # from the repo root
    python regen-data.py            # from inside map/
    npm run regen-data              # from inside map/

A selected mapper view (a subset of rule IDs from a view manifest):

    python map/regen-data.py --view diad-sandbox/views/simple_identity_activation_demo.yaml
    python map/regen-data.py --view diad-sandbox/views/pbe_identity_demo.yaml

The compiler always runs over the whole sandbox; --view only filters the
compiled output down to the manifest's rule_ids. Generated map_edges and
component_links are preserved exactly — nothing is hand-authored here.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

MAP_DIR = Path(__file__).resolve().parent
REPO_ROOT = MAP_DIR.parent
OUT = MAP_DIR / "src" / "data" / "rules.json"
VIEW_OUT = MAP_DIR / "src" / "data" / "view.json"
GRAPH_OUT = MAP_DIR / "src" / "data" / "graph.json"


def _write_utf8(path: Path, data) -> None:
    # Deterministic UTF-8, LF only, no BOM — what Vite's JSON loader expects.
    text = json.dumps(data, indent=2, sort_keys=True) + "\n"
    path.write_bytes(text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8"))


def _compile_sandbox() -> list:
    # Force the child process to emit UTF-8 so decoding is unambiguous.
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
    result = subprocess.run(
        [sys.executable, "-m", "nabdico.cli", "compile", "diad-sandbox"],
        cwd=REPO_ROOT,
        capture_output=True,
        env=env,
    )
    if result.returncode != 0:
        sys.stderr.write(result.stderr.decode("utf-8", errors="replace"))
        raise SystemExit(result.returncode)
    # Fail loudly if the compiler ever emits something that isn't valid JSON,
    # so we never write a broken data file the UI imports.
    return json.loads(result.stdout.decode("utf-8"))


def _compile_graph() -> dict:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}
    result = subprocess.run(
        [sys.executable, "-m", "nabdico.cli", "graph", "diad-sandbox"],
        cwd=REPO_ROOT,
        capture_output=True,
        env=env,
    )
    if result.returncode != 0:
        sys.stderr.write(result.stderr.decode("utf-8", errors="replace"))
        raise SystemExit(result.returncode)
    return json.loads(result.stdout.decode("utf-8"))


def _filter_graph(graph: dict, wanted: set) -> dict:
    """Restrict the global component graph to the view's rules.

    Keeps statement/component nodes owned by the view's rules, edges whose
    rule-owned endpoints all belong to the view, and only the global
    vocabulary nodes those edges still reference.
    """
    edges = [
        edge
        for edge in graph.get("edges", [])
        if all(
            endpoint.get("rule_id") in wanted
            for endpoint in (edge["source"], edge["target"])
            if endpoint.get("rule_id")
        )
    ]
    referenced = {endpoint["id"] for edge in edges for endpoint in (edge["source"], edge["target"])}
    nodes = [
        node
        for node in graph.get("nodes", [])
        if (node.get("rule_id") in wanted) or (not node.get("rule_id") and node["id"] in referenced)
    ]
    gaps = [gap for gap in graph.get("gaps", []) if gap.get("rule_id") in wanted]
    return {**graph, "nodes": nodes, "edges": edges, "gaps": gaps}


def _resolve(view_arg: str) -> Path:
    path = Path(view_arg)
    if path.exists():
        return path
    candidate = REPO_ROOT / view_arg
    if candidate.exists():
        return candidate
    sys.stderr.write(f"error: view manifest not found: {view_arg}\n")
    raise SystemExit(1)


def main() -> int:
    parser = argparse.ArgumentParser(description="Regenerate mapper data from compiled nABDICO rules.")
    parser.add_argument(
        "--view",
        default=None,
        help="path to a view manifest YAML (selects a subset of rule_ids)",
    )
    args = parser.parse_args()

    rules = _compile_sandbox()
    graph = _compile_graph()

    if args.view is None:
        _write_utf8(OUT, rules)
        _write_utf8(GRAPH_OUT, graph)
        _write_utf8(
            VIEW_OUT,
            {
                "view_id": None,
                "name": "Full Rule Library",
                "description": "All compiled nABDICO rules in diad-sandbox.",
                "rule_ids": [rule["rule_id"] for rule in rules],
            },
        )
        print(f"Wrote {OUT} ({len(rules)} rules, full library, UTF-8)")
        print(f"Wrote {GRAPH_OUT} ({len(graph['nodes'])} nodes, {len(graph['edges'])} edges)")
        return 0

    view_path = _resolve(args.view)
    view = yaml.safe_load(view_path.read_text(encoding="utf-8")) or {}
    wanted = list(view.get("rule_ids") or [])
    if not wanted:
        sys.stderr.write(f"error: view '{view_path}' lists no rule_ids\n")
        return 1

    by_id = {rule["rule_id"]: rule for rule in rules}
    missing = [rule_id for rule_id in wanted if rule_id not in by_id]
    if missing:
        sys.stderr.write(
            f"error: view '{view.get('view_id', view_path.name)}' references unknown rule ids: "
            f"{', '.join(missing)}\n"
        )
        return 1

    selected = [by_id[rule_id] for rule_id in wanted]
    _write_utf8(OUT, selected)
    filtered_graph = _filter_graph(graph, set(wanted))
    _write_utf8(GRAPH_OUT, filtered_graph)
    _write_utf8(
        VIEW_OUT,
        {
            "view_id": view.get("view_id"),
            "name": view.get("name"),
            "description": view.get("description"),
            "rule_ids": wanted,
            "show_edges": view.get("show_edges"),
            "layout_mode": view.get("layout_mode"),
        },
    )
    print(f"Wrote {OUT} ({len(selected)} rules) for view '{view.get('view_id', view_path.name)}'")
    print(
        f"Wrote {GRAPH_OUT} ({len(filtered_graph['nodes'])} nodes, "
        f"{len(filtered_graph['edges'])} edges, filtered)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
