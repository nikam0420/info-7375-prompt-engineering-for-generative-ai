import json
import re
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

jobs = [
    job for job in baseline["results"]
    if job["decision"] == "keep"
]

US_LOCATION = re.compile(
    r"\b(US|USA|United States|New York|NYC|"
    r"San Francisco|SF|Seattle|Chicago|"
    r"Boston|Atlanta|South San Francisco)\b",
    re.I
)

NON_US = re.compile(
    r"\b(Canada|Toronto|Singapore|Bangalore|"
    r"Bengaluru|India|London|Dublin|Amsterdam)\b",
    re.I
)

SENIOR = re.compile(
    r"\b(Senior|Staff|Principal|Director|"
    r"Lead|Head|Manager)\b",
    re.I
)

INTERNSHIP = re.compile(
    r"\b(Intern|Internship|Co-op)\b",
    re.I
)

TARGET = re.compile(
    r"\b(Data Analyst|Data Engineer|"
    r"Analytics Engineer|Business Intelligence Analyst)\b",
    re.I
)

def refine(job):
    title = job["title"]
    location = job["location"]

    if NON_US.search(location) and not US_LOCATION.search(location):
        return "SKIP", "Outside US location scope"

    if SENIOR.search(title):
        return "SKIP", "Senior or leadership title"

    if INTERNSHIP.search(title):
        return "SKIP", "Internship outside full-time scope"

    if not US_LOCATION.search(location):
        return "DEFER", "US location requires verification"

    if not TARGET.search(title):
        return "DEFER", "Role alignment requires manual review"

    return "REVIEW", "Target title and US location matched"

results = []

for job in jobs:
    decision, reason = refine(job)

    results.append({
        "company": job["company"],
        "id": job["id"],
        "title": job["title"],
        "location": job["location"],
        "url": job["url"],
        "score": job["score"],
        "description_sha256": job["description_sha256"],
        "baseline_decision": "KEEP",
        "refined_decision": decision,
        "reason": reason
    })

counts = Counter(
    item["refined_decision"] for item in results
)

report = {
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "source_baseline": manifest["source"],
    "experiment": "Post-baseline rule refinement",
    "baseline_retained": len(jobs),
    "review_candidates": counts["REVIEW"],
    "additional_skips": counts["SKIP"],
    "deferred": counts["DEFER"],
    "limitations": [
        "Rules developed after inspecting baseline results",
        "No independent held-out validation",
        "Title and location only",
        "Experience and eligibility require human review",
        "No automatic approval"
    ],
    "results": results
}

(folder / "refined-shortlist.json").write_text(
    json.dumps(report, indent=2, ensure_ascii=False)
)

print("\n===== REFINEMENT RESULTS =====")
print("Baseline retained:", len(jobs))
print("Review candidates:", counts["REVIEW"])
print("Additional skips:", counts["SKIP"])
print("Deferred:", counts["DEFER"])

print("\n===== REVIEW CANDIDATES =====")

for item in results:
    if item["refined_decision"] == "REVIEW":
        print(
            item["company"],
            "|", item["id"],
            "|", item["title"],
            "|", item["location"]
        )

print("\n===== ALL DECISIONS =====")

for item in results:
    print(
        item["id"],
        "|", item["refined_decision"],
        "|", item["reason"]
    )

print("\nSaved: evidence/refined-shortlist.json")
