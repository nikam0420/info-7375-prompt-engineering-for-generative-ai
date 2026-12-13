import json
from pathlib import Path
from datetime import datetime, timezone
from gate import fingerprint

folder = Path("evidence")

verification = json.loads(
    (folder / "real-job-verification.json").read_text()
)

jobs = verification["results"]

output = folder / "supervised-review.json"

if output.exists():
    raise SystemExit("Existing review preserved.")

if not jobs or len(jobs) > 5:
    raise SystemExit("Review budget or proposal size invalid.")

reviews = []

print("\n===== REAL SUPERVISED REVIEW =====")
print("Candidate: Morgan")
print("Purpose: Personal job investigation")
print("Total postings:", len(jobs))

for job in jobs:

    print("\n===================================")
    print("Company:", job["company"])
    print("Posting ID:", job["id"])
    print("Title:", job["title"])
    print("Location:", job["location"])
    print("Status:", job["status"])
    print("URL:", job["url"])

    experience = input(
        "\nEnter observed experience requirement: "
    ).strip()

    if not experience:
        experience = "Unknown"

    while True:
        decision = input(
            "Enter REFUSE, DEFER or ESCALATE: "
        ).strip().upper()

        if decision in {
            "REFUSE", "DEFER", "ESCALATE"
        }:
            break

        print("Invalid decision. Please try again.")

    while True:
        reason = input(
            "Enter your own review reason: "
        ).strip()

        if reason:
            break

        print("A reason is required.")

    review = {
        "posting_id": job["id"],
        "company": job["company"],
        "title": job["title"],
        "location": job["location"],
        "url": job["url"],
        "source_checked_at": job["checked_at"],
        "source_status": job["status"],
        "source_record_fingerprint": fingerprint(job),
        "experience_observed": experience,
        "authorization": "UNVERIFIED",
        "human_decision": decision,
        "human_reason": reason,
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "external_action": False
    }

    reviews.append(review)

report = {
    "mode": "Real public posting supervised screening",
    "reviewer": "Local student operator",
    "total_reviewed": len(reviews),
    "refused": sum(
        r["human_decision"] == "REFUSE"
        for r in reviews
    ),
    "deferred": sum(
        r["human_decision"] == "DEFER"
        for r in reviews
    ),
    "escalated": sum(
        r["human_decision"] == "ESCALATE"
        for r in reviews
    ),
    "automatic_approvals": 0,
    "external_actions": 0,
    "reviews": reviews,
    "limitation": (
        "Manual screening of real postings. "
        "Authorization remains unverified. "
        "No positive approval is issued by this script."
    )
}

with output.open("x") as f:
    json.dump(report, f, indent=2)

print("\n===== SUPERVISED REVIEW COMPLETE =====")
print("Total reviewed:", report["total_reviewed"])
print("Refused:", report["refused"])
print("Deferred:", report["deferred"])
print("Escalated:", report["escalated"])
print("External actions: 0")
print("Evidence saved:", output)
