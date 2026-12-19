"""Deliberately trigger the predicted SQL JOIN failure."""

import json
import hashlib
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from src.database import create_controlled_database, CONTROLLED_DATA


output = Path("evidence/failures/join-failure.json")

output.parent.mkdir(parents=True, exist_ok=True)

if output.exists():
    raise SystemExit("STOP: Original failure evidence already exists.")

db = create_controlled_database()

faulty_sql = """
SELECT
    SUM(o.order_total_cents) AS revenue_cents
FROM orders AS o
JOIN order_items AS i
    ON o.order_id = i.order_id
WHERE o.status = 'completed'
"""

inspection_sql = """
SELECT
    o.order_id,
    i.item_id,
    o.order_total_cents
FROM orders AS o
JOIN order_items AS i
    ON o.order_id = i.order_id
WHERE o.status = 'completed'
ORDER BY i.item_id
"""

joined_rows = db.execute(inspection_sql).fetchall()

faulty_result = db.execute(faulty_sql).fetchone()[0]

source_hashes = {
    file.name: hashlib.sha256(file.read_bytes()).hexdigest()
    for file in sorted(CONTROLLED_DATA.glob("*.csv"))
}

record = {
    "experiment": "CF01",
    "mode": "Deliberately triggered synthetic SQL failure",
    "prediction_commit": "0fd5704e",
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True
    ).strip(),
    "recorded_at": datetime.now(timezone.utc).isoformat(),
    "source_sha256": source_hashes,
    "faulty_sql": faulty_sql,
    "inspection_sql": inspection_sql,
    "joined_rows": joined_rows,
    "joined_row_count": len(joined_rows),
    "observed_revenue_cents": faulty_result,
    "sql_execution_successful": True,
    "independent_verification": "pending",
    "human_review": "pending",
    "export_performed": False
}

with output.open("x") as file:
    json.dump(record, file, indent=2)
    file.write("\n")

print("===== CONTROLLED FAILURE CF01 =====")
print("Mode: Synthetic controlled experiment")
print("SQL execution: SUCCESS")
print("Joined rows:", len(joined_rows))

for row in joined_rows:
    print(
        "Order:", row[0],
        "| Item:", row[1],
        "| Repeated amount: $", row[2] / 100
    )

print("\nObserved SQL revenue: $", faulty_result / 100)
print("Independent verification: PENDING")
print("Human review: PENDING")
print("Evidence saved:", output)

db.close()
