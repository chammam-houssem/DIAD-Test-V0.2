#!/usr/bin/env python
"""Regenerate the compiler-owned ``mapper-bundle/v0.2`` for the Vite app.

Run from the repository root or the ``map`` directory:

    python map/regen-data.py
    npm run regen-data

The generator delegates to ``nabdico mapper-bundle`` so policy rules, graph
links, scenarios, CIS manifests, and freshness metadata always share one
compiler-owned source of truth.
"""

import subprocess
import sys
from pathlib import Path


MAP_DIR = Path(__file__).resolve().parent
REPO_ROOT = MAP_DIR.parent
OUT = MAP_DIR / "src" / "data" / "mapper-bundle" / "v0.2"


def main() -> int:
    result = subprocess.run(
        [sys.executable, "-m", "nabdico.cli", "mapper-bundle", "diad-sandbox", "--output", str(OUT)],
        cwd=REPO_ROOT,
    )
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
