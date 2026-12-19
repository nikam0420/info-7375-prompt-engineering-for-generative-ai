"""CF01 corrected SQL and independent recovery verification."""

import csv
import json
import hashlib
import subprocess
from pathlib import Path
from datetime import datetime, timezone

from src.database import create_controlled_database, CONTROLLED_DATA
from src.reconciliation import reconcile_orders


failure_file = Path("evidence/failures/join-failure.json")
check_file = Path("evidence/failures/independent-check.json")
output = Path("evidence/failures/recovery-verification.json")

if output.exists():
    raise SystemExit("STOP: Recovery evidence already exists.")

failure = json.loads(failure_file.read_text())
check = json.loads(check_file.read_text())

failure_hash = hashlib.sha256(
    failure_file.read_bytes()
).hexdigest()

if failure_hash != check["failure_record_sha256"]:
    raise SystemExit("STOP: Original failure evidence changed.")

if check["verification_passed"] is not False:
    raise SystemExit("STOP: Expected a failed verification.")

current_hashes = {
    file.name: hashlib.sha256(file.read_bytes()).hexdigest()
    for file in sorted(CONTROLLED_DATA.glob("*.csv"))
}

if current_hashes != failure["source_sha256"]:
    raise SystemExit("STOP: Source data changed.")

corrected_sql = """
SELECT order_id, order_total_cents
FROM orders
WHERE status = 'completed'
ORDER BY order_id
"""

db = create_controlled_database()

actual_orders = db.execute(corrected_sql).fetchall()

db.close()

reference_orders = []
seen = set()

with (CONTROLLED_DATA / "orders.csv").open(
    encoding="utf-8", newline=""
) as file:

    for row in csv.DictReader(file):

        order_id = int(row["order_id"])

        if order_id in seen:
            raise SystemExit("STOP: Duplicate source ID.")

        seen.add(order_id)

        if row["status"] == "completed":
            reference_orders.append(
                (order_id, int(row["order_total_cents"]))
            )

        elif row["status"] not in {"cancelled", "refunded"}:
            raise SystemExit("STOP: Unknown order status.")

result = reconcile_orders(reference_orders, actual_orders)

reference_total = sum(x[1] for x in reference_orders)
corrected_total = sum(x[1] for x in actual_orders)

if reference_total != check["reference_revenue_cents"]:
    raise SystemExit("STOP: Reference calculation changed.")

record = {
    "experiment": "CF01",
    "mode": "Synthetic controlled recovery",
    "recorded_at": datetime.now(timezone.utc).isoformat(),
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True
    ).strip(),
    "original_failure_sha256": failure_hash,
    "independent_check_sha256": hashlib.sha256(
        check_file.read_bytes()
    ).hexdigest(),
    "source_fingerprints_match": True,
    "original_revenue_cents": failure["observed_revenue_cents"],
    "corrected_sql": corrected_sql,
    "corrected_orders": actual_orders,
    "corrected_revenue_cents": corrected_total,
    "reference_revenue_cents": reference_total,
    "reconciliation": result,
    "verification_passed": result["verified"],
    "human_review": "pending",
    "automatic_approval": False,
    "export_performed": False
}

with output.open("x") as file:
    json.dump(record, file, indent=2)
    file.write("\n")

print("===== CONTROLLED RECOVERY CF01 =====")
print("Source integrity: PASS")
print("Original revenue: $", failure["observed_revenue_cents"] / 100)
print("Corrected revenue: $", corrected_total / 100)
print("Independent reference: $", reference_total / 100)
print("Order reconciliation:", result["verified"])
print("Absolute discrepancy:", result["absolute_difference_cents"])
print("Automatic approval: FALSE")
print("Human review: PENDING")
print("Export performed: FALSE")
print("Evidence saved:", output)

if not result["verified"]:
    raise SystemExit("STOP: Recovery verification failed.")
