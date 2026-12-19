"""Deliberate premature rounding experiment on UCI retail data."""

import duckdb
import hashlib
import json
import subprocess
import time

from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path


started = time.monotonic()

source = Path("private/public-data/retail-lines.csv")

reference_file = Path(
    "private/public-data/invoice-reference.json"
)

profile_file = Path(
    "evidence/public-data/retail-profile.json"
)

output = Path(
    "evidence/public-data/rounding-failure.json"
)

prediction = Path(
    "evaluation/public-failure-prediction.md"
)

if output.exists():
    raise SystemExit("STOP: Experiment already recorded.")

if not prediction.exists():
    raise SystemExit("STOP: Prediction missing.")

profile = json.loads(profile_file.read_text())


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


if fingerprint(source) != profile["projection_sha256"]:
    raise SystemExit("STOP: Public dataset changed.")

if fingerprint(reference_file) != profile["reference_sha256"]:
    raise SystemExit("STOP: Independent reference changed.")


reference = {
    key: Decimal(value)
    for key, value in json.loads(
        reference_file.read_text()
    ).items()
}

reference_total = sum(
    reference.values(),
    Decimal("0")
)

if reference_total != Decimal(profile["gross_value_exact_gbp"]):
    raise SystemExit("STOP: Reference total inconsistent.")


db = duckdb.connect(":memory:")

db.execute("""
    CREATE TABLE retail AS
    SELECT
        invoice_no,
        CAST(quantity AS BIGINT) AS quantity,
        CAST(unit_price AS DECIMAL(18,3)) AS unit_price
    FROM read_csv(
        ?,
        header = true,
        all_varchar = true
    )
""", [str(source)])


faulty_sql = """
SELECT
    invoice_no,
    SUM(
        quantity * ROUND(unit_price, 2)
    ) AS invoice_value
FROM retail
WHERE invoice_no IS NOT NULL
  AND UPPER(invoice_no) NOT LIKE 'C%'
  AND quantity > 0
  AND unit_price > 0
GROUP BY invoice_no
ORDER BY invoice_no
"""


affected_line_sql = """
SELECT COUNT(*)
FROM retail
WHERE invoice_no IS NOT NULL
  AND UPPER(invoice_no) NOT LIKE 'C%'
  AND quantity > 0
  AND unit_price > 0
  AND unit_price <> ROUND(unit_price, 2)
"""


source_rows = db.execute(
    "SELECT COUNT(*) FROM retail"
).fetchone()[0]

if source_rows != profile["projected_rows"]:
    raise SystemExit("STOP: Source row count changed.")


affected_lines = db.execute(
    affected_line_sql
).fetchone()[0]


faulty_rows = db.execute(faulty_sql).fetchall()

db.close()


faulty = {
    str(invoice): amount
    for invoice, amount in faulty_rows
}

faulty_total = sum(
    faulty.values(),
    Decimal("0")
)

missing = set(reference) - set(faulty)

unexpected = set(faulty) - set(reference)

all_ids = set(reference) | set(faulty)

differences = {
    invoice: (
        faulty.get(invoice, Decimal("0"))
        - reference.get(invoice, Decimal("0"))
    )
    for invoice in all_ids
}

mismatches = {
    key: value
    for key, value in differences.items()
    if value != 0
}

net_difference = faulty_total - reference_total

absolute_difference = sum(
    (abs(value) for value in differences.values()),
    Decimal("0")
)

overstated = sum(
    value > 0 for value in differences.values()
)

understated = sum(
    value < 0 for value in differences.values()
)

affected_percent = (
    Decimal(len(mismatches))
    / Decimal(len(reference))
    * Decimal("100")
)

largest_difference = max(
    (abs(value) for value in differences.values()),
    default=Decimal("0")
)

verification_passed = (
    not missing
    and not unexpected
    and not mismatches
    and net_difference == 0
    and absolute_difference == 0
)

report = {
    "experiment": "PUBLIC-CF02",
    "mode": "Deliberately faulty SQL on real public data",
    "failure_type": "Premature unit-price rounding",
    "recorded_at": datetime.now(timezone.utc).isoformat(),
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip(),
    "prediction_sha256": fingerprint(prediction),
    "source_sha256": fingerprint(source),
    "reference_sha256": fingerprint(reference_file),
    "duckdb_version": duckdb.__version__,
    "currency": "GBP",
    "source_rows": source_rows,
    "faulty_sql": faulty_sql,
    "affected_line_sql": affected_line_sql,
    "reference_total_gbp": str(reference_total),
    "faulty_total_gbp": str(faulty_total),
    "net_difference_gbp": str(net_difference),
    "absolute_invoice_difference_gbp": str(absolute_difference),
    "largest_invoice_difference_gbp": str(largest_difference),
    "eligible_invoices": len(reference),
    "affected_price_lines": affected_lines,
    "mismatched_invoices": len(mismatches),
    "overstated_invoices": overstated,
    "understated_invoices": understated,
    "missing_invoices": len(missing),
    "unexpected_invoices": len(unexpected),
    "affected_invoice_percent": str(
        affected_percent.quantize(Decimal("0.0001"))
    ),
    "sql_execution_successful": True,
    "verification_passed": verification_passed,
    "predicted_failure_detected": not verification_passed,
    "recommended_decision": (
        "VERIFIED" if verification_passed else "BLOCK"
    ),
    "human_review": "pending",
    "recovery": "pending",
    "export_performed": False,
    "elapsed_seconds": round(
        time.monotonic() - started, 3
    ),
    "limitations": [
        "The faulty SQL was deliberately introduced.",
        "The experiment uses real public transaction data.",
        "The reference and SQL share the original workbook.",
        "No production financial action was performed."
    ]
}

with output.open("x", encoding="utf-8") as file:
    json.dump(report, file, indent=2)
    file.write("\n")

print("===== PUBLIC-DATA CONTROLLED FAILURE =====")

print("Experiment: PUBLIC-CF02")
print("SQL execution: SUCCESS")
print("Source rows:", source_rows)
print("Eligible invoices:", len(reference))

print("\n===== FINANCIAL RESULTS =====")

print("Correct reference GBP:", reference_total)
print("Premature rounding GBP:", faulty_total)
print("Net discrepancy GBP:", net_difference)
print("Absolute invoice discrepancy GBP:", absolute_difference)
print("Largest invoice discrepancy GBP:", largest_difference)

print("\n===== INVOICE-LEVEL ANALYSIS =====")

print("Affected price lines:", affected_lines)
print("Mismatched invoices:", len(mismatches))
print("Overstated invoices:", overstated)
print("Understated invoices:", understated)
print("Missing invoices:", len(missing))
print("Unexpected invoices:", len(unexpected))
print("Affected invoice percentage:", round(affected_percent, 4))

print("\n===== CONTROL DECISION =====")

print("Verification passed:", verification_passed)
print("Predicted failure detected:", not verification_passed)
print("Recommended decision:", report["recommended_decision"])
print("Human review: PENDING")
print("Recovery: PENDING")
print("Export performed: FALSE")

print("\nEvidence saved:", output)
