"""Human assessment of PUBLIC-CF02 recovery."""

import json
import hashlib
import subprocess

from datetime import datetime, timezone
from pathlib import Path


source = Path("evidence/public-data/rounding-recovery.json")

output = Path("evidence/public-data/human-recovery-review.json")

if output.exists():
    raise SystemExit("STOP: Review already recorded.")

raw = source.read_bytes()

record = json.loads(raw)

fingerprint = hashlib.sha256(raw).hexdigest()

print("===== PUBLIC FINANCIAL RECOVERY REVIEW =====")

print("Experiment:", record["experiment"])

print("Original value GBP:", record["original_faulty_value_gbp"])

print("Corrected value GBP:", record["corrected_value_gbp"])

print("Independent reference GBP:", record["reference_value_gbp"])

print("Invoices compared:", record["invoices_compared"])

print("Original mismatches:", record["original_mismatched_invoices"])

print("Corrected mismatches:", record["corrected_mismatched_invoices"])

print("Checks passed:", sum(record["checks"].values()))

print("\n===== CORRECTED SQL =====")

print(record["corrected_sql"])

print("\nEvidence fingerprint:", fingerprint)

print("\nThis review does not authorize financial actions.")

decision = input(
    "\nEnter ACCEPT, REFUSE or DEFER: "
).strip().upper()

if decision not in {"ACCEPT", "REFUSE", "DEFER"}:
    raise SystemExit("Invalid decision.")

if decision == "ACCEPT" and not all(record["checks"].values()):
    raise SystemExit("Cannot accept failed recovery.")

reason = input("Enter your review reason: ").strip()

lesson = input("What did you learn about rounding? ").strip()

limitation = input("Enter one remaining limitation: ").strip()

if not all([reason, lesson, limitation]):
    raise SystemExit("All review explanations are required.")

if hashlib.sha256(source.read_bytes()).hexdigest() != fingerprint:
    raise SystemExit("Evidence changed during review.")

review = {
    "experiment": "PUBLIC-CF02",
    "reviewer_role": "project_owner",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip(),
    "reviewed_evidence_sha256": fingerprint,
    "decision": decision,
    "human_reason": reason,
    "lesson": lesson,
    "remaining_limitation": limitation,
    "scope": "Educational real-data recovery assessment",
    "production_authorized": False,
    "export_authorized": False
}

with output.open("x", encoding="utf-8") as file:
    json.dump(review, file, indent=2)
    file.write("\n")

print("\nReview recorded successfully.")
print("Decision:", decision)
print("Production authorization: FALSE")
print("Evidence saved:", output)
