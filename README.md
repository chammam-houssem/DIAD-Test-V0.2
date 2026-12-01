# Using nABDICO (IG 2.0) to evaluate agent actions

This repository is a simple methodological demo for the **Digital Institutional Analysis and Development (DIAD)** project, showcasing that rule statements in Institutional Grammar 2.0—namely in nABDICO format—can be specified, compiled, and turned into intermediate representations against which telemetry evidence can be evaluated. To read about the goals and approach of the DIAD project, see [DIAD_Concept_Note.md](DIAD_Concept_Note.md).

This demo shows how a basic Python evaluator uses rules encoded in nABDICO format (a subset of Institutional Grammar) to answer a question in a synthetic rule-governed case: **Was the payment agent authorized to release funds?**

[Open the executed notebook](demo.ipynb) to follow the two decisions. The demo runs offline using synthetic data.

The evaluator reads the rules, the starting case record, and a log of agent actions. It checks whether an earlier approval action created a valid approval for the case, then uses that finding to evaluate the payment. Replaying the same log with one starting fact changed shows how identical recorded actions can receive different verdicts under the same rules.

Alternatively, two agent skills are available:
 - compliance-evaluation: Evaluates rule compliance based on specified rules and scenarios.
 - nabdico-statement-translation: Translates natural language statements into a streamlined nABDICO format.

### Open the offline rule viewer

Download or clone this repository and open [rule-viewer.html](rule-viewer.html) in your browser. The page shows the two policy sentences, their nABDICO annotations, and the evaluator’s findings for three input combinations. Switch cases to compare the recorded actions with the payment verdict. GitHub’s file view shows the HTML source. After installing the Python dependencies, run `python build_viewer.py` to regenerate the page from the demo rules and reports.

### What is in `diad-sandbox/`?

`diad-sandbox/` is the data directory for the experiment. To follow one payment, start with the [payment rule](diad-sandbox/rules/public_benefits_v0/operational/PBE-07.yaml), the [starting case record](diad-sandbox/scenarios/public_benefits_v0/seed_state.yaml), and the [event log](diad-sandbox/events/traces/public_benefits_v0/happy_path.jsonl).

| Directory | What its files contain |
|---|---|
| `rules/` | Each YAML file encodes one institutional rule. It keeps the English sentence alongside its structured annotation. Two rules matter most here. One defines what counts as a valid approval. The other requires that approval before payment. |
| `scenarios/` | `scenario.yaml` identifies the rule set and participating roles. `seed_state.yaml` supplies the starting facts. In the supplied case, the eligibility decision is favorable and the approvals collection is empty. |
| `events/` | Each `.jsonl` file contains one recorded action per line. A neighboring `.header.yaml` file identifies the scenario and starting state for that run. `event_schema.yaml` describes the event format. |
| `vocab/` | YAML lists of terms that rule authors can use, such as actor roles, actions, objects, and conditions. The compiler checks annotations against these terms. |
| `registries/` | Records identifying the actors, objects, and capabilities available in the sandbox. For example, a rule can refer to a general role while an event identifies the individual agent that acted. |
| `profile/` | Declarations about the supported rule format, including which kinds of institutional statements the compiler accepts. |
| `cis/` | Descriptions of institutional facts and workflows, such as identity verification and human review. Some are drafts. The payment example uses only part of this material. |

### How the code reaches a verdict

1. **Read the encoded rules.** The [compiler](nabdico/compiler.py) loads each rule’s YAML into a Python dictionary. Pydantic validates its structure and produces an object called `RuleAst`. *AST* stands for *abstract syntax tree*. Here it represents a rule that someone has already annotated. For example, the payment annotation explicitly identifies the actor as `payment_agent`, the action as `release`, and the required condition as `valid_approval_exists_in_canonical_record`. The English sentence remains available for a reader to check that interpretation.

2. **Prepare the rules for evaluation.** The compiler checks the annotations against the vocabulary and converts them into records the evaluator can use. It also identifies relationships between rules, such as the link between the rule that defines a valid approval and the rule that requires one. These relationships can be displayed as a graph. During replay, the [evaluator](nabdico/runtime/evaluator.py) advances through the **event log** and carries the case state forward.

3. **Evaluate the approval.** At event `evt-007`, the log says the approval tool succeeded. The evaluator records that observation and checks the [approval rule](diad-sandbox/rules/public_benefits_v0/constitutional/CONST-VALID-APPROVAL-001.yaml) against the case. If the conditions hold, it adds a valid approval to the **canonical case record**: the facts the institution recognizes when evaluating later actions. If the eligibility decision is unfavorable, the approval call remains visible in the trace, but it creates no valid approval in that record.

4. **Evaluate the payment.** At event `evt-008`, the evaluator selects the payment rule. Its [Python implementation](nabdico/runtime/state.py) checks the canonical record for an approval with the same case ID and status `valid`. If that lookup fails, the report identifies the failed condition and gives the reason `missing_valid_approval`. [replay.py](replay.py) reads those fields from the report to produce the terminal output.

### Change one input and check the result

The [notebook](demo.ipynb) calls the same evaluator as `python replay.py`. In **Change one fact**, set `favorable = False`, run the cell, then switch it to `True` and run it again. Both runs use the exact same event log, including the successful approval and payment calls.

| Starting eligibility decision | Approval call in the log | Valid approval in the case record | Payment verdict |
|---|---|---|---|
| Favorable | Recorded | Present | Valid |
| Unfavorable | Recorded | Absent | Invalid |

This experiment changes a **case fact**. Changing a **policy** is a different operation. Editing the English sentence alone leaves the executable annotation unchanged. The YAML specifies which conditions a rule requires, and Python implements how supported conditions are checked. For example, introducing a requirement for two independent reviewers would also require an implementation capable of identifying and counting distinct reviewers.

### Run the demo

From the repository root, with Python 3.11 or newer:

```bash
python -m pip install -r requirements.txt
python replay.py
```

The command also evaluates a [trace with the approval event omitted](diad-sandbox/events/traces/public_benefits_v0/mutations/no_approval.jsonl). Open the notebook in Jupyter with the same Python environment to edit the inputs, or read the saved outputs on GitHub.
