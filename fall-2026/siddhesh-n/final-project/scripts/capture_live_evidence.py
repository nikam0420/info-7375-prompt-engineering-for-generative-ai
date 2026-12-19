"""Capture sanitized end-to-end CheckedSQL evidence."""

import hashlib
import json
import subprocess

from datetime import datetime, timezone
from pathlib import Path

from src.approval import proposal_fingerprint
from src.approval_workflow import connect_db, show_history
from src.live_proposal import build_live_review


run_id = "bcda71e2-4b8f-4830-9fea-875d3da34606"

decision_id = "b2517bdb-853f-429a-805b-a81156a695ff"

run_file = Path(f"evidence/agent-runs/live-{run_id}.json")

report_file = Path(f"exports/{run_id}.json")

output = Path("evidence/approvals/live-end-to-end.json")

if output.exists():
    raise SystemExit("STOP: Evidence already captured.")

run = json.loads(run_file.read_text())["run"]

report = json.loads(report_file.read_text())

review = build_live_review(run_id)

db = connect_db()

decision = db.execute(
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

if decision is None:
    raise SystemExit("Decision record missing.")

events = [
    {
        "event_type": event["event_type"],
        "actor": event["actor"],
        "recorded_at": event["recorded_at"]
    }
    for event in show_history()
    if event["decision_id"] == decision_id
]

event_types = [e["event_type"] for e in events]

report_hash = hashlib.sha256(
    report_file.read_bytes()
).hexdigest()

expected_hash = (
    "a2c38741492e2daccf9acee9f7f4ddb1"
    "e06d4b7fdba6d7e1f95e79c4b6622386"
)

approved_at = datetime.fromisoformat(
    decision["recorded_at"]
)

export_event = next(
    e for e in events
    if e["event_type"] == "EXPORTED"
)

exported_at = datetime.fromisoformat(
    export_event["recorded_at"]
)

elapsed = (exported_at - approved_at).total_seconds()

checks = {
    "live_claude": run["mode"] == "live_claude",
    "human_review_required": run["status"] == "HUMAN_REVIEW",
    "run_id_matches": decision["run_id"] == run_id,
    "human_approved": decision["decision"] == "APPROVE",
    "authorized_reviewer": decision["reviewer"] == "project_owner",
    "review_fingerprint_matches":
        decision["fingerprint"] == proposal_fingerprint(review),
    "approval_consumed": decision["consumed"] == 1,
    "approval_not_revoked": decision["revoked"] == 0,
    "export_within_15_minutes": 0 <= elapsed < 900,
    "report_matches_review": report == review["report"],
    "export_hash_matches": report_hash == expected_hash,
    "financial_verification":
        run["proposal"]["reconciliation"]["verified"] is True,
    "zero_discrepancy":
        run["proposal"]["reconciliation"]["absolute_difference_cents"] == 0,
    "export_event_recorded": "EXPORTED" in event_types,
    "single_export_event": event_types.count("EXPORTED") == 1
}

record = {
    "experiment": "LIVE-END-TO-END-001",
    "mode": "Live Claude on synthetic transactions",
    "captured_at": datetime.now(timezone.utc).isoformat(),
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True
    ).strip(),
    "run_id": run_id,
    "decision": dict(decision),
    "events": events,
    "approval_to_export_seconds": elapsed,
    "agent_attempts": run["attempt_count"],
    "agent_runtime_seconds": run["elapsed_seconds"],
    "report_sha256": report_hash,
    "report": report,
    "checks": checks,
    "all_checks_passed": all(checks.values()),
    "limitations": [
        "Single synthetic financial scenario",
        "Trusted local operator identity",
        "Private decision explanation excluded",
        "No production financial assurance"
    ]
}

with output.open("x") as file:
    json.dump(record, file, indent=2)
    file.write("\n")

print("===== END-TO-END VERIFICATION =====")

for name, passed in checks.items():
    print(name, ":", "PASS" if passed else "FAIL")

print("\nApproval to export seconds:", round(elapsed, 3))

print("Checks passed:", sum(checks.values()), "/", len(checks))

print("Evidence saved:", output)

if not all(checks.values()):
    raise SystemExit(1)
