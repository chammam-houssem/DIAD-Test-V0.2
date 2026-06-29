#!/usr/bin/env python
"""Regenerate map/src/data/rules.json as UTF-8.

Use this instead of:

    python -m nabdico.cli compile diad-sandbox > map/src/data/rules.json

On Windows PowerShell 5.1 the `>` redirect writes UTF-16, which Vite's JSON
loader cannot parse — the app shows a blank page and `npm run build` fails with
"Failed to parse JSON file". This script captures the compiler output and writes
it as clean UTF-8, regardless of shell.

Run it from anywhere:

    python map/regen-data.py        # from the repo root
    python regen-data.py            # from inside map/
    npm run regen-data              # from inside map/
"""
import json
import os
import subprocess
import sys
from pathlib import Path

MAP_DIR = Path(__file__).resolve().parent
REPO_ROOT = MAP_DIR.parent
OUT = MAP_DIR / "src" / "data" / "rules.json"


def main() -> int:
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
        return result.returncode

    text = result.stdout.decode("utf-8")

    # Fail loudly if the compiler ever emits something that isn't valid JSON,
    # so we never write a broken data file the UI imports.
    rules = json.loads(text)

    # Normalize to LF and write bytes directly: no BOM, no newline translation,
    # deterministic UTF-8 on every platform.
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    OUT.write_bytes(normalized.encode("utf-8"))
    print(f"Wrote {OUT} ({len(rules)} rules, UTF-8)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
