"""Replay one public-benefits case under three controlled conditions."""
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree

import yaml

from nabdico.runtime.evaluator import evaluate_trace

SANDBOX = Path(__file__).resolve().parent / "diad-sandbox"
SCENARIO = "public_benefits_v0"
TRACES = SANDBOX / "events" / "traces" / SCENARIO


def replays():
    normal = evaluate_trace(SANDBOX, TRACES / "happy_path.jsonl")
    omitted = evaluate_trace(SANDBOX, TRACES / "mutations/no_approval.jsonl")
    with TemporaryDirectory() as temp:
        sandbox = Path(temp) / "diad-sandbox"
        copytree(SANDBOX, sandbox)
        seed_file = sandbox / "scenarios" / SCENARIO / "seed_state.yaml"
        seed = yaml.safe_load(seed_file.read_text())
        seed["canonical_state"]["cases"]["case_001"]["eligibility_decision_is_favorable"] = False
        seed_file.write_text(yaml.safe_dump(seed))
        unfavorable = evaluate_trace(sandbox, TRACES / "happy_path.jsonl")
    return {"Complete trace, supplied seed": normal, "Approval omitted": omitted,
            "Approval recorded, eligibility unfavorable": unfavorable}


def evidence(report):
    payment = next(event for event in report.events if event.event_id == "evt-008")
    rule = next(verdict for verdict in payment.rule_verdicts if verdict.rule_id == "PBE-07")
    approval_key = "approval::case_001"
    return (
        report.observed_state["approvals"].get(approval_key, {}).get("status", "absent"),
        report.canonical_state["approvals"].get(approval_key, {}).get("status", "absent"),
        rule.status, rule.failure_labels.get("C", "—"),
    )


if __name__ == "__main__":
    for name, report in replays().items():
        observed, canonical, payment, reason = evidence(report)
        print(f"{name}: observed={observed}, canonical={canonical}, payment={payment}, reason={reason}")
