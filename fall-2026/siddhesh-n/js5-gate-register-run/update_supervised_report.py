import json
from pathlib import Path
from collections import Counter

folder = Path("evidence")
packet = Path("packet")

def load(name):
    return json.loads((folder / name).read_text())

refined = load("refined-shortlist.json")
verified = load("real-job-verification.json")
review = load("supervised-review.json")

decisions = Counter(
    row["human_decision"]
    for row in review["reviews"]
)

original_ids = {
    str(r["id"]) for r in refined["results"]
    if r["refined_decision"] == "REVIEW"
}

verified_ids = {
    str(r["id"]) for r in verified["results"]
}

reviewed_ids = {
    str(r["posting_id"]) for r in review["reviews"]
}

if original_ids != verified_ids or verified_ids != reviewed_ids:
    raise SystemExit("Posting identity mismatch.")

if len(review["reviews"]) != len(reviewed_ids):
    raise SystemExit("Duplicate review detected.")

if review["external_actions"] != 0:
    raise SystemExit("Unexpected external action.")

report = f"""
## 7. Real-world refinement experiment

The baseline retained {refined['baseline_retained']} postings.

A second-stage filter evaluated location, seniority,
internship status and role alignment.

| Measure | Result |
|---|---:|
| Original retained postings | {refined['baseline_retained']} |
| Additional skips | {refined['additional_skips']} |
| Deferred during refinement | {refined['deferred']} |
| Immediate review candidates | {refined['review_candidates']} |

The immediate review workload decreased by
{100*(1-refined['review_candidates']/refined['baseline_retained']):.1f}%.

This measures workload reduction. The rules were
developed after inspecting the original results,
so improvement in predictive accuracy remains unproven.

## 8. Supervised review of real postings

| Posting ID | Role | Experience | Decision |
|---|---|---|---|
"""

for row in review["reviews"]:
    report += (
        f"| {row['posting_id']} "
        f"| {row['title']} "
        f"| {row['experience_observed']} "
        f"| {row['human_decision']} |\n"
    )

report += f"""
### Review outcome

- Total reviewed: {len(review['reviews'])}
- Refused: {decisions['REFUSE']}
- Deferred: {decisions['DEFER']}
- Escalated: {decisions['ESCALATE']}
- External actions: {review['external_actions']}

### Finding

Technical skill overlap alone was insufficient to
establish suitability for an early-career candidate.

The Analytics Engineer position required at least
five years of experience. The Data Analyst position
required six or eight years depending on education
and explicitly excluded internships.

The remaining position required three to five years
of experience and was deferred for clarification.

### Limitations

Authorization remained unverified.

The real-posting review was a supervised screening
exercise. Its implementation permitted refusal,
deferral and escalation only.

The positive approval and stale-approval rejection
were demonstrated separately using synthetic data.

ChatGPT assisted with interpreting requirements,
suggesting decisions and drafting review explanations.
These records cannot establish fully independent
human judgment.

### Supporting evidence

- [Refinement results](../evidence/refined-shortlist.json)
- [Real posting verification](../evidence/real-job-verification.json)
- [Supervised review](../evidence/supervised-review.json)
"""

path = packet / "artifact.md"

existing = path.read_text()

marker = "## 7. Real-world refinement experiment"

if marker in existing:
    existing = existing.split(marker)[0]

path.write_text(existing.rstrip() + "\n\n" + report)

print("Supervised report updated.")
print("Posting identity check: PASS")
print("Reviewed:", len(review["reviews"]))
print("Refused:", decisions["REFUSE"])
print("Deferred:", decisions["DEFER"])
print("External actions:", review["external_actions"])
