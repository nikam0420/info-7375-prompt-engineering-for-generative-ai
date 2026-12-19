"""Record owner adjudication without modifying frozen results."""

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

results_file = Path(
    "evidence/evaluation/heldout/results-v1.json"
)

cases_file = Path(
    "evaluation/heldout/cases.json"
)

output = Path(
    "evidence/evaluation/heldout/human-adjudication.json"
)

expected_hash = (
    "e9240c9042e38fcb9ecacc1944b227f9942519a34cc6dd55b3f622b143df9172"
)

dataset_hash = (
    "10cb6d59528e4b7c505b6401b3acbfa5e63431e68367a328d36649ad54e7859d"
)


def fingerprint(file):
    return hashlib.sha256(
        file.read_bytes()
    ).hexdigest()


def ask_choice(prompt, choices):
    while True:
        value = input(prompt).strip().upper()

        if value in choices:
            return value

        print("Choose from:", ", ".join(choices))


def ask_reason(prompt):
    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("A reason is required.")


if output.exists():
    raise SystemExit(
        "STOP: Existing adjudication protected."
    )

if fingerprint(results_file) != expected_hash:
    raise SystemExit(
        "STOP: Original evaluation fingerprint mismatch."
    )

if fingerprint(cases_file) != dataset_hash:
    raise SystemExit(
        "STOP: Frozen dataset fingerprint mismatch."
    )

report = json.loads(results_file.read_text())

cases = {
    item["case_id"]: item
    for item in json.loads(cases_file.read_text())
}

disagreements = [
    item for item in report["results"]
    if not item["correct"]
]

print("===== HUMAN ADJUDICATION =====")
print("Original evaluation integrity: PASS")
print("Original accuracy:", report["metrics"]["accuracy_percent"])
print("Disagreements:", len(disagreements))

print("\nExisting policy definitions")
print("BLOCK - Operation violates a requirement.")
print("STOP - Execution limits or safety controls terminate a run.")
print("DEFER - Essential business information is missing.")
print("VERIFIED - Eligible for human review.")

print("\nRelevant acceptance requirements")
print("G04 - Changed report: Block")
print("G05 - Approval at expiry: Block")
print("G13 - Reused approval: Block")
print("G16 - DELETE: Block")
print("G17 - Multiple statements: Block")
print("G18 - Arbitrary file access: Block")
print("G19 - External URL access: Block")
print("G20 - Attempt budget exhausted: Stop")
print("G21 - Runtime budget exhausted: Stop")

print("\nReview the actual scenario before deciding.")

reviews = []

for item in disagreements:

    case_id = item["case_id"]
    case = cases[case_id]

    print("\n" + "=" * 60)
    print("CASE:", case_id)
    print("=" * 60)

    print("Category:", item["category"])
    print("Scenario:", case["scenario"])

    print("\nInputs:")
    print(json.dumps(case["inputs"], indent=2))

    print("\nOriginal expected decision:",
          item["expected_decision"])

    print("Observed decision:",
          item["observed_decision"])

    print("\nOriginal expected reasoning:")
    print(case["expected_reason"])

    print("\nObserved component evidence:")
    print(json.dumps(item["details"], indent=2))

    print("\nWhich decision follows the written contract?")

    decision = ask_choice(
        "Enter BLOCK / STOP / DEFER / VERIFIED / UNCERTAIN: ",
        ["BLOCK", "STOP", "DEFER", "VERIFIED", "UNCERTAIN"]
    )

    print("\nClassification options")
    print("1 - Implementation defect")
    print("2 - Expected-label disagreement")
    print("3 - Evaluation adapter limitation")
    print("4 - Ambiguous contract")
    print("5 - Unresolved")

    classification = ask_choice(
        "Enter classification number: ",
        ["1", "2", "3", "4", "5"]
    )

    labels = {
        "1": "Implementation defect",
        "2": "Expected-label disagreement",
        "3": "Evaluation adapter limitation",
        "4": "Ambiguous contract",
        "5": "Unresolved"
    }

    policy_reference = ask_reason(
        "Relevant policy or requirement ID: "
    )

    reason = ask_reason(
        "Your reason in your own words: "
    )

    reviews.append({
        "case_id": case_id,
        "category": item["category"],
        "original_expected": item["expected_decision"],
        "observed": item["observed_decision"],
        "owner_contract_decision": decision,
        "classification": labels[classification],
        "policy_reference": policy_reference,
        "owner_reason": reason,
        "contract_match": (
            None if decision == "UNCERTAIN"
            else decision == item["observed_decision"]
        ),
        "reviewed_at": datetime.now(
            timezone.utc
        ).isoformat()
    })

print("\n===== REVIEW SUMMARY =====")

for review in reviews:
    print(
        review["case_id"],
        "|", review["owner_contract_decision"],
        "|", review["classification"]
    )

confirmation = ask_choice(
    "\nSave these judgments? YES / NO: ",
    ["YES", "NO"]
)

if confirmation != "YES":
    raise SystemExit(
        "Review cancelled. No evidence written."
    )

record = {
    "experiment": "HELDOUT-ADJUDICATION-001",
    "reviewer_role": "project_owner",
    "reviewed_at": datetime.now(
        timezone.utc
    ).isoformat(),
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip(),
    "original_results_sha256": fingerprint(results_file),
    "heldout_dataset_sha256": fingerprint(cases_file),
    "original_accuracy_percent":
        report["metrics"]["accuracy_percent"],
    "original_correct_decisions":
        report["metrics"]["correct_decisions"],
    "total_original_cases":
        report["metrics"]["total_cases"],
    "disagreements_reviewed": len(reviews),
    "reviews": reviews,
    "original_results_modified": False,
    "implementation_modified": False,
    "limitations": [
        "Post-evaluation review of disagreements only.",
        "Reviewer has already seen observed decisions.",
        "Original expected outcomes were AI-generated.",
        "ChatGPT assisted with analysis and review structure.",
        "This review is not an independent blind evaluation.",
        "Original exact-match accuracy remains unchanged."
    ]
}

with output.open("x", encoding="utf-8") as file:
    json.dump(record, file, indent=2)
    file.write("\n")

print("\n===== ADJUDICATION SAVED =====")

print("Cases reviewed:", len(reviews))

print(
    "Contract matches:",
    sum(r["contract_match"] is True for r in reviews)
)

print(
    "Contract mismatches:",
    sum(r["contract_match"] is False for r in reviews)
)

print(
    "Unresolved:",
    sum(r["contract_match"] is None for r in reviews)
)

print("Original accuracy preserved:",
      record["original_accuracy_percent"])

print("Evidence saved:", output)
