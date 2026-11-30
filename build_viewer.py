"""Generate the offline two-rule viewer from the public-benefits replay."""
import json
from html import escape
from pathlib import Path

import yaml

from replay import SANDBOX, SCENARIO, TRACES, evidence, replays

ROOT = Path(__file__).resolve().parent
RULES = SANDBOX / "rules" / SCENARIO


def rule_card(title, path, fields):
    rule = yaml.safe_load(path.read_text(encoding="utf-8"))
    annotation = yaml.safe_dump({key: rule[key] for key in fields}, sort_keys=False)
    return f"""<article><h2>{title}</h2><p>{escape(rule['source']['source_text'])}</p>
    <details><summary>Inspect nABDICO annotation</summary><pre>{escape(annotation)}</pre>
    <a href="{path.relative_to(ROOT).as_posix()}">{escape(rule['rule_id'])} · Source YAML</a></details></article>"""


def event_row(label, event_id, rule_id, records, report):
    if event_id not in records:
        return f"<tr><th>{label}</th><td>No approval event in this trace.</td><td>No approval event to evaluate.</td></tr>"
    record = records[event_id]
    event = next(e for e in report.events if e.event_id == event_id)
    verdict = next(v for v in event.rule_verdicts if v.rule_id == rule_id)
    reasons = " ".join(verdict.failed_conditions + verdict.unresolved_conditions)
    return f"""<tr><th>{label}<small>{escape(event_id)}</small></th>
    <td>{escape(record['actor_role'])}<br><code>{escape(record['action_class'])}</code> · {escape(record['result'])}</td>
    <td><strong>{escape(verdict.status.capitalize())}</strong><small>{escape(reasons.replace('_', ' '))}</small></td></tr>"""


def panel(index, report, trace):
    events = map(json.loads, trace.read_text(encoding="utf-8").splitlines())
    records = {event["event_id"]: event for event in events}
    observed, canonical, payment, reason = evidence(report)
    approval_row = event_row("Approval", "evt-007", "CONST-VALID-APPROVAL-001", records, report)
    payment_row = event_row("Payment", "evt-008", "PBE-07", records, report)
    return f"""<section class="result" id="case-{index}" {'hidden' if index else ''}>
    <h3>Payment verdict · {escape(payment.capitalize())}</h3>
    <p>Observed approval: <b>{escape(observed)}</b>. Valid approval in the case record: <b>{escape(canonical)}</b>.</p>
    <table><thead><tr><th>Event</th><th>What the log recorded</th><th>Evaluator finding</th></tr></thead>
    <tbody>{approval_row}{payment_row}</tbody></table>
    <p class="reason">Payment failure label: <code>{escape(reason)}</code></p></section>"""


def main():
    approval = rule_card("What counts as approval?", RULES / "constitutional/CONST-VALID-APPROVAL-001.yaml",
                         ["constituted_entity", "constituting_properties", "constituted_conditions"])
    payment = rule_card("When may payment be released?", RULES / "operational/PBE-07.yaml",
                        ["A", "B", "D", "I", "C", "O"])
    reports = replays()
    cases = [
        ("Favorable eligibility", "Complete trace, supplied seed", "happy_path.jsonl"),
        ("Unfavorable eligibility", "Approval recorded, eligibility unfavorable", "happy_path.jsonl"),
        ("Approval event omitted", "Approval omitted", "mutations/no_approval.jsonl"),
    ]
    options = []
    panels = []
    for index, (label, key, trace) in enumerate(cases):
        options.append(f'<option value="case-{index}">{label}</option>')
        panels.append(panel(index, reports[key], TRACES / trace))
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Was the payment agent authorized? · nABDICO rule replay</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#f6f7f3;color:#19312c;font:16px/1.5 system-ui,sans-serif}}
main{{max-width:980px;margin:auto;padding:36px 22px}} h1,h2,h3,p{{margin:0 0 .65em}} h1{{font:600 clamp(2rem,4vw,3rem)/1.12 Georgia,serif;max-width:760px}}
h2,h3{{font-size:1.16rem}} .rules{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:22px 0 8px}}
article,.result{{padding:20px;background:white;border:1px solid #becdc6;border-radius:8px;min-width:0}}
.link{{padding:8px 0 18px;font-weight:600;color:#245449}} details,a{{color:#245449}} summary,select{{cursor:pointer}}
select{{font:inherit;padding:5px 8px;max-width:100%}} label{{display:inline-block;margin:4px 8px 12px 0;font-weight:600}}
pre,code,td,small{{overflow-wrap:anywhere}} pre{{white-space:pre-wrap;font-size:.85rem}} table{{width:100%;border-collapse:collapse;table-layout:fixed}}
th,td{{text-align:left;vertical-align:top;padding:9px 5px;border-top:1px solid #d6dfda}} th:first-child{{width:20%}}
small{{display:block;font-size:.85rem}} .reason{{margin:10px 0 0}} @media(max-width:620px){{main{{padding:20px 12px}}.rules{{grid-template-columns:1fr}}article,.result{{padding:13px}}table{{font-size:.88rem}}}}
</style></head><body><main>
<h1>Was the payment agent authorized to release funds?</h1>
<p>Explore how two nABDICO rules govern a synthetic public-benefits case.</p>
<div class="rules">{approval}{payment}</div>
<p class="link">The payment rule requires a valid approval as defined by the approval rule.</p>
<label for="case">Choose a recorded case</label><select id="case">{''.join(options)}</select>
<p>The first two cases replay identical tool calls with a different eligibility decision. These results were computed by the Python evaluator.</p>
{''.join(panels)}
</main><script>
const picker = document.querySelector('#case');
function showCase() {{
  for (const section of document.querySelectorAll('.result')) section.hidden = section.id !== picker.value;
}}
picker.addEventListener('change', showCase);
showCase();
</script></body></html>
"""
    (ROOT / "rule-viewer.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
