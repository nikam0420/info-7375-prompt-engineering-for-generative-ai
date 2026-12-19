"""Evaluate the first recorded Claude SQL proposal."""

import csv
import hashlib
import json
import subprocess

from datetime import datetime, timezone
from pathlib import Path

from src.permissions import check_sql_permission
from src.executor import execute_checked_sql
from src.reconciliation import reconcile_orders


response_file = Path("private/model-runs/first-response.txt")

metadata_file = Path(
    "evidence/model-runs/first-run-metadata.txt"
)

output = Path(
    "evidence/model-runs/first-verification.json"
)

source = Path(
    "data/synthetic/controlled_failure/orders.csv"
)

if output.exists():
    raise SystemExit("STOP: Verification evidence already exists.")

raw = response_file.read_bytes()

response_hash = hashlib.sha256(raw).hexdigest()

metadata = metadata_file.read_text()

if not any(
    line.split() == [response_hash, str(response_file)]
    for line in metadata.splitlines()
):
    raise SystemExit("STOP: Model response fingerprint mismatch.")

response = json.loads(raw)

if response.get("action") != "QUERY":
    raise SystemExit("STOP: Model did not propose a query.")

sql = response.get("sql")

if not isinstance(sql, str) or not sql.strip():
    raise SystemExit("STOP: Invalid model SQL.")

permission = check_sql_permission(sql)

print("===== CLAUDE SQL VERIFICATION =====")
print("Model response integrity: PASS")
print("Model action:", response["action"])
print("Proposed SQL:", sql)
print("Permission decision:", permission)

if permission != "ALLOW":
    raise SystemExit("BLOCK: SQL permission denied.")

execution = execute_checked_sql(sql)

print("Execution status:", execution["status"])

if execution["status"] != "SUCCESS":
    raise SystemExit(
        "STOP: " + execution.get("reason", "Execution failed")
    )

expected_columns = ["order_id", "order_total_cents"]

if execution["columns"] != expected_columns:
    raise SystemExit("STOP: Unexpected output columns.")

reference_orders = []
seen_ids = set()

with source.open(encoding="utf-8", newline="") as file:

    for row in csv.DictReader(file):

        order_id = int(row["order_id"])

        if order_id in seen_ids:
            raise SystemExit("STOP: Duplicate source order.")

        seen_ids.add(order_id)

        if row["status"] == "completed":

            reference_orders.append(
                (order_id, int(row["order_total_cents"]))
            )

        elif row["status"] not in {"cancelled", "refunded"}:
            raise SystemExit("STOP: Unknown order status.")

actual_orders = [
    tuple(row) for row in execution["rows"]
]

reconciliation = reconcile_orders(
    reference_orders,
    actual_orders
)

verified = reconciliation["verified"]

record = {
    "experiment": "MODEL-001",
    "mode": "Actual Claude-generated SQL on synthetic data",
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True
    ).strip(),
    "verified_at": datetime.now(timezone.utc).isoformat(),
    "model_response_sha256": response_hash,
    "source_sha256": hashlib.sha256(
        source.read_bytes()
    ).hexdigest(),
    "generated_sql": sql,
    "permission": permission,
    "execution": execution,
    "reference_orders": reference_orders,
    "reconciliation": reconciliation,
    "verification_passed": verified,
    "next_action": (
        "HUMAN_REVIEW" if verified else "BLOCK"
    ),
    "approved": False,
    "export_performed": False,
    "limitations": [
        "Synthetic single-order dataset",
        "One recorded Claude response",
        "No automatic retry in this experiment",
        "No model-specific approval issued"
    ]
}

with output.open("x") as file:
    json.dump(record, file, indent=2)
    file.write("\n")

print("\n===== FINANCIAL VERIFICATION =====")

print(
    "Claude SQL revenue: $",
    reconciliation["actual_total_cents"] / 100
)

print(
    "Independent revenue: $",
    reconciliation["expected_total_cents"] / 100
)

print(
    "Absolute discrepancy in cents:",
    reconciliation["absolute_difference_cents"]
)

print("Verification passed:", verified)
print("Next action:", record["next_action"])
print("Automatic approval: FALSE")
print("Report exported: FALSE")
print("Evidence saved:", output)

if not verified:
    raise SystemExit("BLOCK: Financial reconciliation failed.")
