"""Command-line interface for Phase 1A nABDICO validation and compilation."""

import argparse
import json
import sys
from pathlib import Path

from nabdico.compiler import check_sandbox, compile_sandbox, compile_sandbox_detailed
from nabdico.exceptions import NabdicoError
from nabdico.frontend.registries import validate_registries
from nabdico.frontend.resolve import load_vocab
from nabdico.frontend.scenarios import list_scenario_manifests
from nabdico.ir.graph import build_component_graph
from nabdico.mapper_bundle import write_mapper_bundle
from nabdico.runtime.cis import validate_cis
from nabdico.runtime.evaluator import evaluate_trace


def _cmd_check(args: argparse.Namespace) -> int:
    sandbox = Path(args.sandbox)
    try:
        reports = check_sandbox(sandbox, args.scenario)
    except NabdicoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    failures = 0
    for report in reports:
        if report.ok:
            print(f"OK    {report.rule_id}")
        else:
            failures += 1
            print(f"FAIL  {report.rule_id}")
            for error in report.errors:
                print(f"      error: {error}")

    registry_errors = validate_registries(sandbox, load_vocab(sandbox))
    for error in registry_errors:
        failures += 1
        print(f"FAIL  registries: {error}")

    gap_count = 0
    if args.strict and not failures:
        compilation = compile_sandbox_detailed(sandbox, args.scenario)
        for gap in compilation.gaps:
            gap_count += 1
            print(f"GAP   {gap.rule_id}: {gap.detail}")
        # CIS manifests validate against the whole corpus: modules are
        # sandbox-level and may bind rules from any scenario.
        full_rules = (
            list(compilation.rules)
            if args.scenario is None
            else list(compile_sandbox_detailed(sandbox).rules)
        )
        for error in validate_cis(sandbox, full_rules):
            failures += 1
            print(f"FAIL  cis: {error}")

    summary = f"\n{len(reports)} rules checked, {failures} failures"
    if args.strict:
        summary += f", {gap_count} link gaps"
    print(summary)
    return 1 if failures or gap_count else 0


def _cmd_compile(args: argparse.Namespace) -> int:
    try:
        compiled = [
            rule.stable_dict() for rule in compile_sandbox(Path(args.sandbox), args.scenario)
        ]
    except NabdicoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(compiled, indent=2, sort_keys=True))
    return 0


def _cmd_graph(args: argparse.Namespace) -> int:
    try:
        compilation = compile_sandbox_detailed(Path(args.sandbox), args.scenario)
    except NabdicoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    graph = build_component_graph(compilation)
    print(graph.stable_json(), end="")
    return 0


def _cmd_evaluate(args: argparse.Namespace) -> int:
    try:
        report = evaluate_trace(Path(args.sandbox), Path(args.trace))
    except NabdicoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(report.stable_json(), end="")
    return 0


def _cmd_mapper_bundle(args: argparse.Namespace) -> int:
    try:
        target = write_mapper_bundle(Path(args.sandbox), Path(args.output), check=args.check)
    except (NabdicoError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Mapper bundle {'validated' if args.check else 'wrote'}: {target}")
    return 0


def _cmd_scenarios_list(args: argparse.Namespace) -> int:
    try:
        manifests = list_scenario_manifests(Path(args.sandbox))
    except NabdicoError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for manifest in manifests:
        print(manifest.scenario_id)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="nabdico")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scenario_help = "select a validated scenario manifest (default: union of all manifests)"

    scenarios_cmd = subparsers.add_parser("scenarios", help="inspect validated scenarios")
    scenario_subparsers = scenarios_cmd.add_subparsers(dest="scenario_command", required=True)
    scenarios_list = scenario_subparsers.add_parser("list", help="list validated scenario IDs")
    scenarios_list.add_argument("sandbox")
    scenarios_list.set_defaults(func=_cmd_scenarios_list)

    check = subparsers.add_parser("check", help="validate all rule YAML files in a sandbox")
    check.add_argument("sandbox")
    check.add_argument("--scenario", default=None, help=scenario_help)
    check.add_argument(
        "--strict",
        action="store_true",
        help="also fail on link gaps (unregistered condition labels in cross-rule links)",
    )
    check.set_defaults(func=_cmd_check)

    compile_cmd = subparsers.add_parser("compile", help="compile all sandbox rules to stable IR JSON")
    compile_cmd.add_argument("sandbox")
    compile_cmd.add_argument("--scenario", default=None, help=scenario_help)
    compile_cmd.set_defaults(func=_cmd_compile)

    graph_cmd = subparsers.add_parser(
        "graph", help="compile all sandbox rules and emit the global component graph JSON"
    )
    graph_cmd.add_argument("sandbox")
    graph_cmd.add_argument("--scenario", default=None, help=scenario_help)
    graph_cmd.set_defaults(func=_cmd_graph)

    evaluate_cmd = subparsers.add_parser(
        "evaluate",
        help="evaluate a typed trace into observed/canonical state and institutional verdicts",
    )
    evaluate_cmd.add_argument("sandbox")
    evaluate_cmd.add_argument("trace")
    evaluate_cmd.set_defaults(func=_cmd_evaluate)

    bundle_cmd = subparsers.add_parser("mapper-bundle", help="generate or validate mapper-bundle/v0.2")
    bundle_cmd.add_argument("sandbox")
    bundle_cmd.add_argument("--output", required=True, help="directory that will contain bundle.json")
    bundle_cmd.add_argument("--check", action="store_true", help="fail if the committed bundle is stale")
    bundle_cmd.set_defaults(func=_cmd_mapper_bundle)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
