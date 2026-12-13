import json
from pathlib import Path

folder = Path("evidence")

def load(path):
    return json.loads(path.read_text())

manifest = load(folder / "sample_manifest.json")
baseline = load(folder / manifest["source"])
summary = baseline["summary"]

comparison = load(folder / "human_comparison.json")
review = comparison["summary"]

failure = load(
    folder / "controlled-failure/failure-result.json"
)

recovery = load(
    folder / "controlled-failure/recovery.json"
)

interval = review["wilson_95_percent_interval"]

report = f"""# 08 — Final Evaluation Report

## Executive summary

This project evaluates a supervised job-search agent
that combines public job-board collection, deterministic
relevance scoring and fingerprint-bound human approval.

The public-board evaluation and synthetic approval
experiment are reported separately.

## 1. Public-board evaluation

| Metric | Observed result |
|---|---:|
| Total postings evaluated | {summary['total_evaluated']} |
| Retained by baseline | {summary['kept']} |
| Skipped | {summary['skipped']} |
| Deferred | {summary['deferred']} |
| Skip rate | {summary['skip_rate_percent']}% |
| Meets 50% skip target | {summary['meets_skip_target']} |

The skip rate measures filtering selectivity.
It does not independently establish recommendation quality.

## 2. Review comparison

| Metric | Result |
|---|---:|
| Sample size | {review['reviewed']} |
| Agreements | {review['agreements']} |
| Disagreements | {review['disagreements']} |
| Agreement rate | {review['agreement_percent']}% |
| Wilson 95% interval | {interval[0]}% to {interval[1]}% |
| Agent skipped, reviewer kept | {review['agent_skipped_human_kept']} |
| Agent kept, reviewer skipped | {review['agent_kept_human_skipped']} |

### Evaluation limitations

The review worksheet initially concealed the agent's
decisions. ChatGPT subsequently provided screening
suggestions and example reasoning for the worksheet.

Consequently, these judgments are AI-assisted and cannot
be treated as fully independent human ground truth.

The sample contains only 20 postings. The Wilson interval
illustrates sampling uncertainty and does not account for
labeling bias or systematic review errors.

## 3. Individual disagreements

"""

for item in comparison["comparisons"]:
    if not item["agreement"]:
        report += (
            f"### Posting {item['posting_id']}\n\n"
            f"- Role: {item['title']}\n"
            f"- Agent decision: {item['agent']}\n"
            f"- Worksheet decision: {item['human']}\n"
            f"- Recorded rationale: {item['human_reason']}\n\n"
        )

if review["disagreements"] == 0:
    report += "No disagreements were recorded in this sample.\n\n"

report += f"""
## 4. Controlled failure

A synthetic posting was modified after approval while
retaining its original posting identifier.

| Property | Result |
|---|---|
| Original experience | {recovery['original_experience']} |
| Modified experience | {recovery['modified_experience']} |
| Original approval | {failure['original_result']['decision']} |
| Modified approval | {failure['modified_result']['decision']} |
| Gate explanation | {failure['modified_result']['reason']} |
| Recovery decision | {recovery['human_recovery_decision']} |
| Automatic reapproval | {recovery['automatic_reapproval']} |

The experiment demonstrates the behavior of the approval
gate for this particular controlled modification.

It does not establish that every employer update will
be discovered automatically.

## 5. Remaining limitations

- The scorer depends on predefined title and keyword patterns.
- Keyword relevance does not establish job suitability.
- Public postings may change after collection.
- Local reviewer identity is not independently authenticated.
- The controlled failure used synthetic data.
- The worksheet contains AI-assisted screening judgments.
- A final approved shortlist cannot be inferred from
  baseline retention counts alone.

## 6. Evidence references

- [Claim-to-evidence graph](evidence.md)
- [Approval policy](../APPROVAL.md)
- [Governance register](../REGISTER.md)
- [Baseline evaluation](../evidence/{manifest['source']})
- [Review comparison](../evidence/human_comparison.json)
- [Failure report](../evidence/controlled-failure/failure-result.json)
- [Independent check](../evidence/controlled-failure/independent-check.json)
- [Recovery record](../evidence/controlled-failure/recovery.json)
"""

Path("packet/artifact.md").write_text(
    report,
    encoding="utf-8"
)

print("FINAL REPORT GENERATED")
print("Total evaluated:", summary["total_evaluated"])
print("Kept:", summary["kept"])
print("Skipped:", summary["skipped"])
print("Skip rate:", summary["skip_rate_percent"], "%")
print("Review agreement:", review["agreement_percent"], "%")
print("Disagreements:", review["disagreements"])
print("95% interval:", interval)
print("Recovery:", recovery["human_recovery_decision"])
print("Saved: packet/artifact.md")
