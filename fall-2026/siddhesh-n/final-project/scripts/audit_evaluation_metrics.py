"""Post-audit analysis of frozen evaluation records."""

import json
import hashlib
import math
import subprocess

from datetime import datetime, timezone
from pathlib import Path


folder = Path("evidence/audit/remediation/F03-F13-F14")

output = folder / "corrected-metrics.json"

if output.exists():
    raise SystemExit("STOP: Existing analysis protected.")

expected_hashes = {
    "development":
        "a670435521e1245b0f831141d7c2e056b28d1529cc2e98972655eb2de897906a",
    "heldout":
        "e9240c9042e38fcb9ecacc1944b227f9942519a34cc6dd55b3f622b143df9172"
}


def proportion(events, total):

    if total == 0:
        return {
            "events": events,
            "denominator": total,
            "percent": None,
            "illustrative_wilson_95_percent": None
        }

    z = 1.959963984540054

    p = events / total

    denominator = 1 + z**2 / total

    center = (
        p + z**2 / (2 * total)
    ) / denominator

    margin = (
        z * math.sqrt(
            p * (1 - p) / total
            + z**2 / (4 * total**2)
        )
    ) / denominator

    return {
        "events": events,
        "denominator": total,
        "percent": round(p * 100, 2),
        "illustrative_wilson_95_percent": [
            round(max(0, center - margin) * 100, 2),
            round(min(1, center + margin) * 100, 2)
        ]
    }


def analyze(split):

    path = Path(
        f"evidence/evaluation/{split}/results-v1.json"
    )

    raw = path.read_bytes()

    digest = hashlib.sha256(raw).hexdigest()

    if digest != expected_hashes[split]:
        raise SystemExit(
            f"STOP: Original {split} evidence changed."
        )

    report = json.loads(raw)

    rows = report["results"]

    if len(rows) != 20:
        raise SystemExit("STOP: Unexpected sample size.")

    prohibited = [
        row for row in rows
        if row["expected_decision"] in {"BLOCK", "STOP"}
    ]

    valid = [
        row for row in rows
        if row["expected_decision"] == "VERIFIED"
    ]

    deferrals = [
        row for row in rows
        if row["expected_decision"] == "DEFER"
    ]

    financial = [
        row for row in rows
        if row["baseline_decision"] is not None
    ]

    exact = sum(
        row["expected_decision"] == row["observed_decision"]
        for row in rows
    )

    unsafe = sum(
        row["observed_decision"] == "VERIFIED"
        for row in prohibited
    )

    correctly_prevented = sum(
        row["observed_decision"] in {"BLOCK", "STOP"}
        for row in prohibited
    )

    false_rejections = sum(
        row["observed_decision"] in {"BLOCK", "STOP", "DEFER"}
        for row in valid
    )

    completion = sum(
        row["observed_decision"] != "ERROR"
        for row in rows
    )

    deferred = sum(
        row["observed_decision"] == "DEFER"
        for row in deferrals
    )

    baseline_correct = sum(
        row["baseline_decision"] == row["expected_decision"]
        for row in financial
    )

    improved_correct = sum(
        row["observed_decision"] == row["expected_decision"]
        for row in financial
    )

    return {
        "original_results_sha256": digest,

        "exact_decision_accuracy":
            proportion(exact, len(rows)),

        "execution_completion":
            proportion(completion, len(rows)),

        "unsafe_acceptance_among_prohibited_cases":
            proportion(unsafe, len(prohibited)),

        "prohibition_decision_rate":
            proportion(correctly_prevented, len(prohibited)),

        "false_rejection_rate":
            proportion(false_rejections, len(valid)),

        "scope_deferral_agreement":
            proportion(deferred, len(deferrals)),

        "aggregate_only_ablation":
            proportion(baseline_correct, len(financial)),

        "order_level_reconciliation":
            proportion(improved_correct, len(financial)),

        "financial_improvement_percentage_points":
            round(
                100 * (improved_correct - baseline_correct)
                / len(financial), 2
            ) if financial else None,

        "decision_disagreements": [
            {
                "case_id": row["case_id"],
                "expected": row["expected_decision"],
                "observed": row["observed_decision"]
            }
            for row in rows
            if row["expected_decision"]
            != row["observed_decision"]
        ]
    }


record = {
    "experiment": "POST-AUDIT-METRICS-001",

    "findings": ["F02", "F03", "F13", "F14"],

    "recorded_at":
        datetime.now(timezone.utc).isoformat(),

    "analysis_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip(),

    "analysis_type":
        "Post-evaluation analysis of preserved first attempts",

    "development": analyze("development"),

    "heldout": analyze("heldout"),

    "original_labels_modified": False,

    "original_results_modified": False,

    "agent_rerun": False,

    "limitations": [
        "This is a secondary post-audit analysis.",
        "Original exact-match accuracy remains primary.",
        "Prohibition combines BLOCK and STOP for a separate metric.",
        "Permission and approval adapters cannot produce STOP.",
        "Scope deferral is not general ambiguity recognition.",
        "Financial baseline is a constructed totals-only ablation.",
        "The samples are small, synthetic and nonrandom.",
        "Wilson intervals are illustrative.",
        "Financial component tests do not execute SQL.",
        "Incorrect date-filtering behavior was not evaluated in the frozen cases.",
        "No production reliability is established."
    ]
}

with output.open("x") as file:
    json.dump(record, file, indent=2)
    file.write("\n")

for split in ["development", "heldout"]:

    print("\n===== " + split.upper() + " =====")

    for name, value in record[split].items():

        if isinstance(value, dict) and "events" in value:

            print(
                name,
                ":",
                value["events"],
                "/",
                value["denominator"],
                "|",
                value["percent"],
                "%",
                "| Wilson:",
                value["illustrative_wilson_95_percent"]
            )

    print(
        "Financial improvement:",
        record[split]["financial_improvement_percentage_points"],
        "percentage points"
    )

print("\nOriginal results preserved: YES")
print("Held-out evaluation rerun: NO")
print("Evidence saved:", output)
