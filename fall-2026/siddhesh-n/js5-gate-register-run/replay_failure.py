import json
import hashlib
from copy import deepcopy
from pathlib import Path
from datetime import datetime, timezone

from gate import verify_approval

folder = Path("evidence/controlled-failure")

def load(name):
    return json.loads((folder / name).read_text())

original = load("original.json")
approval = load("approval.json")
recorded = load("modified.json")

clock = datetime.fromisoformat(
    approval["approved_at"]
)

modified = deepcopy(original)

job = modified["jobs"][0]

if job["experience"] != "2 years":
    raise SystemExit("Unexpected original experience")

job["experience"] = "7 years"

job["evidence"] = (
    "Data Engineer requiring 7 years of experience "
    "with SQL and ETL."
)

job["description_sha256"] = hashlib.sha256(
    job["evidence"].encode()
).hexdigest()

before = verify_approval(original, approval, clock)
after = verify_approval(modified, approval, clock)

checks = {
    "original_approved":
        before["decision"] == "APPROVE",

    "modified_refused":
        after["decision"] == "REFUSE",

    "fingerprint_mismatch":
        "Fingerprint mismatch" in after["reason"],

    "same_posting_id":
        original["jobs"][0]["id"] == job["id"],

    "matches_recorded_mutation":
        modified == recorded,

    "original_preserved":
        original == load("original.json")
}

report = {
    "mode": "Retrospective synthetic replay",
    "executed_at": datetime.now(timezone.utc).isoformat(),
    "replay_clock": clock.isoformat(),
    "clock_explanation":
        "Original approval time used for deterministic replay.",
    "checks": checks,
    "passed": all(checks.values())
}

output = Path("evidence/failure-replay.json")

output.write_text(
    json.dumps(report, indent=2)
)

for name, passed in checks.items():
    print(name, ":", "PASS" if passed else "FAIL")

if not all(checks.values()):
    raise SystemExit("Replay verification failed.")

print("\nPASS: Controlled failure reproduced.")
