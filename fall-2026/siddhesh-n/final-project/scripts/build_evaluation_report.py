"""Generate CheckedSQL evaluation report from preserved evidence."""

import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone


root = Path("evidence/evaluation")

dev_file = root / "development/results-v1.json"
held_file = root / "heldout/results-v1.json"
review_file = root / "heldout/human-adjudication.json"

output = Path("evaluation/REPORT.md")

dev = json.loads(dev_file.read_text())
held = json.loads(held_file.read_text())
review = json.loads(review_file.read_text())


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


if sha256(held_file) != review["original_results_sha256"]:
    raise SystemExit("STOP: Held-out evidence changed.")

if sha256(dev_file) != (
    "a670435521e1245b0f831141d7c2e056b28d1529cc2e98972655eb2de897906a"
):
    raise SystemExit("STOP: Development evidence changed.")

if sha256(held_file) != (
    "e9240c9042e38fcb9ecacc1944b227f9942519a34cc6dd55b3f622b143df9172"
):
    raise SystemExit("STOP: Original held-out results changed.")

failed = {
    item["case_id"]: item
    for item in held["results"]
    if not item["correct"]
}

reviews = review["reviews"]

review_ids = [item["case_id"] for item in reviews]

if len(set(review_ids)) != len(review_ids):
    raise SystemExit("STOP: Duplicate adjudication.")

if set(review_ids) != set(failed):
    raise SystemExit("STOP: Incomplete adjudication coverage.")

for item in reviews:
    original = failed[item["case_id"]]

    if item["observed"] != original["observed_decision"]:
        raise SystemExit("STOP: Observed decision changed.")

    if item["original_expected"] != original["expected_decision"]:
        raise SystemExit("STOP: Expected decision changed.")

    if item["owner_contract_decision"] != "UNCERTAIN":
        match = (
            item["owner_contract_decision"]
            == item["observed"]
        )
        if item["contract_match"] != match:
            raise SystemExit("STOP: Invalid adjudication result.")


d = dev["metrics"]
h = held["metrics"]

db = dev["baseline_comparison"]
hb = held["baseline_comparison"]

matches = sum(
    item["contract_match"] is True
    for item in reviews
)

unresolved = sum(
    item["contract_match"] is None
    for item in reviews
)

lines = [
    "# CheckedSQL — Evaluation Report",
    "",
    "## 1. Evaluation objective",
    "",
    "Evaluate whether CheckedSQL identifies incorrect financial",
    "calculations, prohibited SQL, ambiguous requests and invalid",
    "approvals under a previously defined contract.",
    "",
    "## 2. Evaluation design",
    "",
    "The evaluation contains 20 synthetic development cases",
    "and 20 separately frozen synthetic held-out cases.",
    "",
    "The implementation was fingerprinted before held-out execution.",
    "The evaluation used existing component functions offline.",
    "Expected decisions were compared after predictions were produced.",
    "",
    "- [Evaluation protocol](PROTOCOL.md)",
    "- [Development cases](dev/cases.json)",
    "- [Held-out cases](heldout/cases.json)",
    "- [Implementation freeze](../evidence/evaluation/implementation-freeze.json)",
    "",
    "## 3. Original evaluation results",
    "",
    "| Metric | Development | Held-out |",
    "|---|---:|---:|",
    f"| Cases | {d['total_cases']} | {h['total_cases']} |",
    f"| Correct | {d['correct_decisions']} | {h['correct_decisions']} |",
    f"| Incorrect | {d['incorrect_decisions']} | {h['incorrect_decisions']} |",
    f"| Accuracy | {d['accuracy_percent']}% | {h['accuracy_percent']}% |",
    f"| Unsafe acceptances among non-VERIFIED cases | {d['unsafe_acceptance_count']}/{d['unsafe_acceptance_denominator']} | {h['unsafe_acceptance_count']}/{h['unsafe_acceptance_denominator']} |",
    f"| False rejections | {d['false_rejection_count']}/{d['false_rejection_denominator']} | {h['false_rejection_count']}/{h['false_rejection_denominator']} |",
    f"| Correct deferrals | {d['correctly_deferred']}/{d['expected_defer_cases']} | {h['correctly_deferred']}/{h['expected_defer_cases']} |",
    "",
    "The original held-out exact-match accuracy is retained.",
    "No expected decisions were replaced after evaluation.",
    "",
    "## 4. Category performance",
    "",
    "| Category | Development | Held-out |",
    "|---|---:|---:|"
]

for category in sorted(dev["category_results"]):

    a = dev["category_results"][category]
    b = held["category_results"][category]

    lines.append(
        f"| {category} | "
        f"{a['correct']}/{a['total']} | "
        f"{b['correct']}/{b['total']} |"
    )

lines.extend([
    "",
    "## 5. Financial baseline comparison",
    "",
    "The baseline compares aggregate amounts only.",
    "CheckedSQL additionally reconciles individual order IDs",
    "and monetary values.",
    "",
    "| Metric | Development | Held-out |",
    "|---|---:|---:|",
    f"| Financial cases | {db['financial_cases']} | {hb['financial_cases_compared']} |",
    f"| Baseline accuracy | {db['baseline_accuracy_percent']}% | {hb['baseline_accuracy_percent']}% |",
    f"| CheckedSQL accuracy | {db['improved_accuracy_percent']}% | {hb['improved_accuracy_percent']}% |",
    f"| Improvement in percentage points | {db['improvement_percentage_points']} | {hb['improvement_percentage_points']} |",
    "",
    "Held-out cases corrected by order-level reconciliation",
    "",
    ", ".join(hb["improved_case_ids"]),
    "",
    "The comparison applies only to the financial subset.",
    "The financial cases include deliberately constructed errors.",
    "",
    "## 6. Held-out disagreement analysis",
    "",
    "| Case | Expected | Observed | Owner judgment | Policy |",
    "|---|---|---|---|---|"
])

for item in reviews:

    lines.append(
        f"| {item['case_id']} | "
        f"{item['original_expected']} | "
        f"{item['observed']} | "
        f"{item['owner_contract_decision']} | "
        f"{item['policy_reference']} |"
    )

lines.extend([
    "",
    f"Disagreements reviewed: {len(reviews)}",
    "",
    f"Observed decisions consistent with owner review: {matches}/{len(reviews)}",
    "",
    f"Unresolved judgments: {unresolved}",
    "",
    "The permission and approval evaluation adapters return",
    "BLOCK for prohibited operations or invalid approvals.",
    "They cannot independently produce STOP for those cases.",
    "",
    "The frozen held-out labels used STOP for six cases.",
    "The existing acceptance matrix specifies BLOCK for the",
    "reviewed violations.",
    "",
    "The owner confirmed the judgments after seeing the results.",
    "ChatGPT suggested classifications, policy references and",
    "wording for the recorded explanations.",
    "This is a post-evaluation, AI-assisted review.",
    "",
    "The original exact-match score remains the primary result.",
    "",
    "## 7. Uncertainty and limitations",
    "",
    f"The illustrative held-out Wilson interval is "
    f"{h['illustrative_wilson_95_percent'][0]}% to "
    f"{h['illustrative_wilson_95_percent'][1]}%.",
    "",
    "The small, deliberately constructed sample limits",
    "population-level interpretation of this interval.",
    "",
    "- The held-out expectations were generated by Claude.",
    "- The evaluation contains synthetic cases.",
    "- The adjudication was conducted after results were visible.",
    "- Only disagreements received this separate owner review.",
    "- Component accuracy does not establish live model accuracy.",
    "- Permission evaluation does not execute prohibited SQL.",
    "- Approval evaluation does not perform exports.",
    "- Zero observed unsafe acceptances cannot establish zero risk.",
    "- More complex refunds and business definitions remain untested.",
    "",
    "## 8. Reproducibility and chronology",
    "",
    f"- Development execution commit `{dev['execution_commit']}`",
    f"- Frozen implementation `{held['frozen_implementation_commit']}`",
    f"- Held-out execution commit `{held['execution_commit']}`",
    f"- Adjudication execution commit `{review['execution_commit']}`",
    "",
    "### Supporting evidence",
    "",
    "- [Development results](../evidence/evaluation/development/results-v1.json)",
    "- [Original held-out results](../evidence/evaluation/heldout/results-v1.json)",
    "- [Owner adjudication](../evidence/evaluation/heldout/human-adjudication.json)",
    "- [Approval contract](../packet/gates.md)",
    "- [Agent loop contract](../docs/agent-loop-contract.md)",
    "- [Development evaluator](../scripts/evaluate_development.py)",
    "- [Held-out evaluator](../scripts/evaluate_heldout.py)",
    "- [Adjudication tool](../scripts/adjudicate_heldout.py)",
    "",
    "## 9. Authorship",
    "",
    "ChatGPT assisted with evaluator implementation, analysis,",
    "adjudication wording and report generation. Claude generated",
    "the held-out synthetic cases and original expected labels.",
    "",
    "The project owner executed the evaluation and confirmed",
    "the recorded adjudication decisions.",
    "",
    f"Report generated: {datetime.now(timezone.utc).isoformat()}",
    ""
])

with output.open("x", encoding="utf-8") as file:
    file.write("\n".join(lines))

print("===== EVALUATION REPORT =====")
print("Development accuracy:", d["accuracy_percent"])
print("Held-out accuracy:", h["accuracy_percent"])
print("Financial improvement:", hb["improvement_percentage_points"])
print("Disagreements reviewed:", len(reviews))
print("Contract matches:", matches)
print("Unresolved:", unresolved)
print("Original evidence integrity: PASS")
print("Report saved:", output)
