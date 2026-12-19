"""Capture sanitized CF01 approval evidence."""

import json
import hashlib
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from src.approval import proposal_fingerprint
from src.approval_workflow import (
    connect_db,
    build_proposal,
    show_history
)

decision_id = "ad30d29c-8612-4456-93c6-6cf8f15207db"

report = Path("exports/CF01-revenue.json")
output = Path("evidence/approvals/CF01-approval.json")

output.parent.mkdir(parents=True, exist_ok=True)

if output.exists():
    raise SystemExit("STOP: Evidence already exists.")

db = connect_db()

row = db.execute(
    """
    SELECT decision_id, run_id, fingerprint,
           reviewer, decision, recorded_at,
           consumed, revoked
    FROM decisions
    WHERE decision_id = ?
    """,
    (decision_id,)
).fetchone()

db.close()

if row is None:
    raise SystemExit("Approval record missing.")

proposal = build_proposal()

fingerprint = proposal_fingerprint(proposal)

report_hash = hashlib.sha256(
    report.read_bytes()
).hexdigest()

expected_hash = (
    "97ed18440c68fe511a7003fe52be2c4579"
    "a9e4adb18bf0df5cfcf04bbb1ef372"
)

events = [
    {
        "event_type": event["event_type"],
        "actor": event["actor"],
        "recorded_at": event["recorded_at"]
    }
    for event in show_history()
    if event["decision_id"] == decision_id
]

checks = {
    "human_approved": row["decision"] == "APPROVE",
    "fingerprint_matches": row["fingerprint"] == fingerprint,
    "approval_consumed": row["consumed"] == 1,
    "not_revoked": row["revoked"] == 0,
    "report_integrity": report_hash == expected_hash,
    "report_matches_proposal":
        json.loads(report.read_text()) == proposal["report"],
    "export_event_recorded": any(
        event["event_type"] == "EXPORTED"
        for event in events
    )
}

record = {
    "experiment": "CF01",
    "mode": "Synthetic report with human approval",
    "captured_at": datetime.now(timezone.utc).isoformat(),
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True
    ).strip(),
    "approval": dict(row),
    "report_sha256": report_hash,
    "checks": checks,
    "events": events,
    "all_checks_passed": all(checks.values()),
    "limitations": [
        "Trusted local reviewer identity",
        "Synthetic financial dataset",
        "Private SQLite database excluded",
        "Personal decision explanation omitted",
        "Blocked overwrite attempt absent from event history"
    ]
}

with output.open("x") as file:
    json.dump(record, file, indent=2)
    file.write("\n")

print("===== HUMAN APPROVAL EVIDENCE =====")

for name, passed in checks.items():
    print(name, ":", "PASS" if passed else "FAIL")

print("\nRecorded events:", len(events))
print("All checks passed:", all(checks.values()))
print("Evidence saved:", output)

if not all(checks.values()):
    raise SystemExit(1)
