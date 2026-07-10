#!/usr/bin/env python3
"""Compatibility wrapper for `nabdico check <sandbox_dir>`."""

import sys
from pathlib import Path

from nabdico.compiler import check_sandbox


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: python validate_rules.py <sandbox_dir>", file=sys.stderr)
        return 2

    reports = check_sandbox(Path(sys.argv[1]))
    failures = 0
    for report in reports:
        if report.ok:
            print(f"OK    {report.rule_id}")
        else:
            failures += 1
            print(f"FAIL  {report.rule_id}")
            for error in report.errors:
                print(f"      error: {error}")
    print(f"\n{len(reports)} rules checked, {failures} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
