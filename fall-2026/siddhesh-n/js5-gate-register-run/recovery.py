import json
from pathlib import Path
from datetime import datetime, timezone
from gate import verify_approval, fingerprint

folder = Path("evidence/controlled-failure")

def load(name):
    return json.loads((folder / name).read_text())

original = load("original.json")
modified = load("modified.json")
approval = load("approval.json")
independent = load("independent-check.json")
failure = load("failure-result.json")

output = folder / "recovery.json"

if output.exists():
    raise SystemExit("Recovery already recorded.")

if not independent["predicted_failure_detected"]:
    raise SystemExit("Independent verification failed.")

if failure["original_result"]["decision"] != "APPROVE":
    raise SystemExit("Original approval not established.")

if failure["modified_result"]["decision"] != "REFUSE":
    raise SystemExit("Stale approval was not refused.")

result = verify_approval(modified, approval)

if result["decision"] != "REFUSE":
    raise SystemExit("Unsafe recovery state.")

if "Fingerprint mismatch" not in result["reason"]:
    raise SystemExit("Unexpected refusal reason.")

print("\n===== HUMAN RECOVERY REVIEW =====")

print("Job:", modified["jobs"][0]["title"])
print("Original experience:",
      original["jobs"][0]["experience"])

print("Modified experience:",
      modified["jobs"][0]["experience"])

print("Previous approval:", result["decision"])
print("Reason:", result["reason"])

print("\nReview the modified posting.")

decision = input(
    "Enter REFUSE, DEFER or ESCALATE: "
).strip().upper()

if decision not in {"REFUSE", "DEFER", "ESCALATE"}:
    raise SystemExit("Invalid recovery decision.")

reason = input(
    "Explain your personal decision: "
).strip()

if not reason:
    raise SystemExit("A reason is required.")

record = {
    "mode": "Synthetic failure with human recovery",
    "reviewed_at": datetime.now(timezone.utc).isoformat(),
    "reviewer": "local owner",
    "posting_id": modified["jobs"][0]["id"],
    "original_experience":
        original["jobs"][0]["experience"],
    "modified_experience":
        modified["jobs"][0]["experience"],
    "original_fingerprint": fingerprint(original),
    "modified_fingerprint": fingerprint(modified),
    "old_approval_result": result,
    "independent_detection": True,
    "human_recovery_decision": decision,
    "human_reason": reason,
    "automatic_reapproval": False,
    "external_action": False
}

with output.open("x") as f:
    json.dump(record, f, indent=2)

print("\nRecovery decision saved.")
print("Final decision:", decision)
print("No automatic reapproval.")
print("No external action taken.")
