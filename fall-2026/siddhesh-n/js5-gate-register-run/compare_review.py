import csv
import json
import math
import hashlib
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

folder = Path("evidence")

manifest = json.loads(
    (folder / "sample_manifest.json").read_text()
)

baseline = json.loads(
    (folder / manifest["source"]).read_text()
)

lookup = {
    (r["company"], str(r["id"])): r
    for r in baseline["results"]
}

review_file = folder / "human_review.csv"

with review_file.open(
    encoding="utf-8-sig", newline=""
) as f:
    rows = list(csv.DictReader(f))

expected = {
    (company, str(job_id))
    for company, job_id in manifest["sampled_ids"]
}

actual = {
    (r["company"], r["posting_id"])
    for r in rows
}

if len(rows) != 20 or actual != expected:
    raise SystemExit("Sample integrity check failed.")

valid = {"KEEP", "SKIP", "DEFER"}

for row in rows:
    verdict = row["human_verdict"].strip().upper()
    reason = row["human_reason"].strip()

    if verdict not in valid or not reason:
        raise SystemExit(
            f"Complete your review for row {row['sample_id']}."
        )

def wilson_interval(successes, total):
    if total == 0:
        return None

    z = 1.96
    p = successes / total
    denominator = 1 + z*z/total
    center = (p + z*z/(2*total)) / denominator

    margin = (
        z * math.sqrt(
            p*(1-p)/total + z*z/(4*total*total)
        ) / denominator
    )

    return [
        round(100*(center-margin), 2),
        round(100*(center+margin), 2)
    ]

counts = Counter()
comparisons = []
agreements = 0

for row in rows:
    key = (row["company"], row["posting_id"])

    agent = lookup[key]["decision"].upper()
    human = row["human_verdict"].strip().upper()

    counts[f"agent_{agent}_human_{human}"] += 1

    if agent == human:
        agreements += 1

    comparisons.append({
        "company": row["company"],
        "posting_id": row["posting_id"],
        "title": row["title"],
        "agent": agent,
        "human": human,
        "human_reason": row["human_reason"],
        "agreement": agent == human
    })

total = len(rows)

summary = {
    "reviewed": total,
    "agreements": agreements,
    "disagreements": total - agreements,
    "agreement_percent": round(100*agreements/total, 2),
    "wilson_95_percent_interval": wilson_interval(
        agreements, total
    ),
    "agent_skipped_human_kept":
        counts["agent_SKIP_human_KEEP"],
    "agent_kept_human_skipped":
        counts["agent_KEEP_human_SKIP"],
    "decision_matrix": dict(counts),
    "review_sha256": hashlib.sha256(
        review_file.read_bytes()
    ).hexdigest(),
    "compared_at": datetime.now(timezone.utc).isoformat()
}

output = folder / "human_comparison.json"

with output.open("x", encoding="utf-8") as f:
    json.dump({
        "summary": summary,
        "comparisons": comparisons
    }, f, indent=2)

print("\n===== HUMAN VS AGENT AUDIT =====")
print(json.dumps(summary, indent=2))

print("\n===== DISAGREEMENTS =====")

for item in comparisons:
    if not item["agreement"]:
        print(
            item["title"],
            "| Agent:", item["agent"],
            "| Human:", item["human"]
        )

print("\nEvidence saved:", output)
