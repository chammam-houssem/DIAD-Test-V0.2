from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .inspect_rules import inspect_rules, format_summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m nabdico.cli",
        description=(
            "DIAD nABDICO rule inspection (static summary only; no event evaluation)."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    inspect_parser = subparsers.add_parser(
        "inspect", help="Inspect rule files and print a static summary."
    )
    inspect_parser.add_argument(
        "sandbox_dir",
        help="Path to the DIAD sandbox directory containing rules/.",
    )
    inspect_parser.add_argument(
        "--json",
        action="store_true",
        help="Emit the inspection summary as JSON.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command != "inspect":
        parser.print_help()
        return 1

    sandbox_path = Path(args.sandbox_dir)
    rules_path = sandbox_path / "rules"
    if not rules_path.exists():
        print(f"ERROR: sandbox rules directory not found: {rules_path}")
        return 1

    result = inspect_rules(rules_path)
    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    print("DIAD nABDICO rule inspection (static summary only; no event evaluator).")
    print(f"Rules inspected: {result['rule_count']}")
    print("Counts:")
    for category, counts in result["counts"].items():
        print(f"  {category}:")
        for key, value in counts.items():
            print(f"    {key}: {value}")
    print("")
    print("Rule details:")
    for summary in result["rules"]:
        print(format_summary(summary))
        print("")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
