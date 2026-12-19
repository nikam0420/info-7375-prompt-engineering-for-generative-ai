"""Interactive owner adjudication of independent audit findings."""

import hashlib
import json
import re

from datetime import datetime, timezone
from pathlib import Path


folder = Path("evidence/audit")

register_file = folder / "finding-register-v2.json"

review_file = folder / "claude-review-original.md"

prediction_file = folder / "pre-audit-predictions.md"

output = folder / "owner-adjudication.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def save(record):

    temporary = output.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(record, indent=2) + "\n"
    )

    temporary.replace(output)


def required_answer(prompt):

    while True:

        answer = input(prompt).strip()

        if answer:
            return answer

        print("Please enter a reason.")


def choose(prompt, allowed):

    while True:

        value = input(prompt).strip().upper()

        if value in allowed:
            return value

        print("Valid options:", ", ".join(allowed))


register = json.loads(register_file.read_text())

review = review_file.read_text()

if digest(review_file) != register["review_sha256"]:
    raise SystemExit(
        "STOP: Original Claude response changed."
    )

if len(register["findings"]) != 19:
    raise SystemExit(
        "STOP: Unexpected finding count."
    )

headings = list(
    re.finditer(
        r"^### (F\d{2}): (.+)$",
        review,
        re.MULTILINE
    )
)

sections = {}

for index, match in enumerate(headings):

    end = (
        headings[index + 1].start()
        if index + 1 < len(headings)
        else len(review)
    )

    sections[match.group(1)] = review[
        match.start():end
    ].strip()

if len(sections) != 19:
    raise SystemExit(
        "STOP: Reviewer finding extraction failed."
    )

if output.exists():

    record = json.loads(output.read_text())

    if record["register_sha256"] != digest(register_file):
        raise SystemExit(
            "STOP: Technical register changed."
        )

    if record["prediction_sha256"] != digest(prediction_file):
        raise SystemExit(
            "STOP: Prediction document changed."
        )

    print("Resuming previous adjudication.")

else:

    record = {
        "reviewer": "project_owner",
        "started_at": timestamp(),
        "register_sha256": digest(register_file),
        "review_sha256": digest(review_file),
        "prediction_sha256": digest(prediction_file),
        "total_findings": 19,
        "judgments": [],
        "completed": False,
        "limitations": [
            "Owner participated in system development.",
            "Owner can see the original Claude findings.",
            "ChatGPT assisted with review tooling and technical analysis.",
            "Owner adjudication is not independent external validation."
        ]
    }

completed = {
    item["finding_id"]
    for item in record["judgments"]
}

print("\n===== CHECKEDSQL OWNER AUDIT REVIEW =====")

print("Total findings:", 19)
print("Previously completed:", len(completed))
print("Remaining:", 19 - len(completed))

print("\n===== ORIGINAL PREDICTIONS =====")

predictions = prediction_file.read_text()

for line in predictions.splitlines():

    if re.match(r"^## P0[1-5]", line):
        print(line)

print("\nJudgment options")

print("G = Genuine finding")
print("F = False positive")
print("U = Unresolved, needs more investigation")
print("Q = Save and exit")

print("\nEvaluate whether the original finding was valid")
print("when Claude conducted the review.")
print("A subsequently corrected defect can still be genuine.")

for finding in register["findings"]:

    finding_id = finding["finding_id"]

    if finding_id in completed:
        continue

    print("\n" + "=" * 65)
    print("FINDING:", finding_id)
    print("=" * 65)

    print("\n===== ORIGINAL CLAUDE FINDING =====")

    print(sections[finding_id])

    print("\n===== TECHNICAL FOLLOW-UP =====")

    print("Status:", finding["technical_status"])

    print("\nAction:")
    print(finding["technical_followup"])

    print("\nObserved result:")
    print(finding["observed_result"])

    print("\nRemaining limitation:")
    print(finding["remaining_limitation"])

    print("\nSupporting evidence:")

    for path in finding["evidence"]:
        print("-", path)

    decision = choose(
        "\nYour judgment (G/F/U/Q): ",
        ["G", "F", "U", "Q"]
    )

    if decision == "Q":

        save(record)

        print("Progress saved.")
        raise SystemExit(0)

    print("\nPrediction comparison")

    print("P01 = Predefined business rules")
    print("P02 = Limited confidence in unsafe acceptance results")
    print("P03 = Shared business-definition errors")
    print("P04 = Evaluation validity and reviewer bias")
    print("P05 = Production readiness")
    print("NONE = Not anticipated")

    prediction = choose(
        "Closest original prediction: ",
        ["P01", "P02", "P03", "P04", "P05", "NONE"]
    )

    reason = required_answer(
        "\nWhy do you agree or disagree with this finding? "
    )

    verification = required_answer(
        "\nWhat did you personally inspect or verify? "
    )

    print("\nDisposition options")

    print("1 = Corrected and checked")
    print("2 = Partially corrected")
    print("3 = Accepted limitation")
    print("4 = Disputed with evidence")
    print("5 = Further investigation required")

    disposition = choose(
        "Select disposition: ",
        ["1", "2", "3", "4", "5"]
    )

    dispositions = {
        "1": "Corrected and checked",
        "2": "Partially corrected",
        "3": "Accepted limitation",
        "4": "Disputed with evidence",
        "5": "Further investigation required"
    }

    remaining = required_answer(
        "\nWhat remains unresolved or outside your verification? "
    )

    print("\nDid AI assist with your judgment or wording?")

    assistance = choose(
        "YES / NO: ",
        ["YES", "NO"]
    )

    entry = {
        "finding_id": finding_id,
        "finding_title": finding["reviewer_title"],
        "classification": {
            "G": "GENUINE",
            "F": "FALSE_POSITIVE",
            "U": "UNRESOLVED"
        }[decision],
        "prediction_match": prediction,
        "owner_reason": reason,
        "personal_verification": verification,
        "disposition": dispositions[disposition],
        "remaining_gap": remaining,
        "ai_assistance": assistance,
        "supporting_evidence": finding["evidence"],
        "recorded_at": timestamp()
    }

    record["judgments"].append(entry)

    record["completed_count"] = len(
        record["judgments"]
    )

    record["last_updated"] = timestamp()

    save(record)

    print("\nSaved:", finding_id)

    print(
        "Progress:",
        len(record["judgments"]),
        "/ 19"
    )

record["completed"] = True
record["completed_at"] = timestamp()

save(record)

print("\n===== OWNER ADJUDICATION COMPLETE =====")

for classification in [
    "GENUINE",
    "FALSE_POSITIVE",
    "UNRESOLVED"
]:

    count = sum(
        item["classification"] == classification
        for item in record["judgments"]
    )

    print(classification, ":", count)

print("Total judgments:", len(record["judgments"]))

print("Evidence saved:", output)
