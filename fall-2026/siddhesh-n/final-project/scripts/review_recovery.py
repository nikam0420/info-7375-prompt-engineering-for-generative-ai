"""Record a human assessment of the CF01 recovery."""

import json
import hashlib
import subprocess
from pathlib import Path
from datetime import datetime, timezone

source = Path("evidence/failures/recovery-verification.json")
output = Path("evidence/failures/human-recovery-review.json")

if output.exists():
    raise SystemExit("STOP: Review already recorded.")

raw = source.read_bytes()
record = json.loads(raw)
fingerprint = hashlib.sha256(raw).hexdigest()

print("===== HUMAN RECOVERY REVIEW =====")
print("Experiment:", record["experiment"])
print("Mode:", record["mode"])
print("Original revenue: $", record["original_revenue_cents"]/100)
print("Corrected revenue: $", record["corrected_revenue_cents"]/100)
print("Reference revenue: $", record["reference_revenue_cents"]/100)
print("Verification:", record["verification_passed"])
print("Source unchanged:", record["source_fingerprints_match"])

print("\nCorrected SQL:")
print(record["corrected_sql"])

print("Reconciliation:")
print(json.dumps(record["reconciliation"], indent=2))

print("\nEvidence fingerprint:", fingerprint)

print("\nThis decision assesses recovery only.")
print("It does not authorize report export.")

decision = input(
    "\nEnter ACCEPT, REFUSE or DEFER: "
).strip().upper()

if decision not in {"ACCEPT", "REFUSE", "DEFER"}:
    raise SystemExit("Invalid decision.")

if decision == "ACCEPT" and not record["verification_passed"]:
    raise SystemExit("Cannot accept failed verification.")

reason = input("Enter your own review reason: ").strip()

if not reason:
    raise SystemExit("A review reason is required.")

limitation = input(
    "Enter one remaining limitation: "
).strip()

if not limitation:
    raise SystemExit("A limitation is required.")

if hashlib.sha256(source.read_bytes()).hexdigest() != fingerprint:
    raise SystemExit("STOP: Evidence changed during review.")

review = {
    "experiment": "CF01",
    "reviewer_role": "project_owner",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "reviewed_evidence_sha256": fingerprint,
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True
    ).strip(),
    "decision": decision,
    "human_reason": reason,
    "remaining_limitation": limitation,
    "scope": "Synthetic controlled recovery only",
    "export_authorized": False
}

with output.open("x") as file:
    json.dump(review, file, indent=2)
    file.write("\n")

print("\nReview saved:", output)
print("Decision:", decision)
print("Export authorized: FALSE")
