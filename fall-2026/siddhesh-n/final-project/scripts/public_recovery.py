"""PUBLIC-CF02 recovery using full decimal precision."""

import duckdb
import hashlib
import json
import subprocess
import time

from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timezone
from pathlib import Path


started = time.monotonic()

source = Path("private/public-data/retail-lines.csv")

reference_file = Path(
    "private/public-data/invoice-reference.json"
)

failure_file = Path(
    "evidence/public-data/rounding-failure.json"
)

output = Path(
    "evidence/public-data/rounding-recovery.json"
)


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


if output.exists():
    raise SystemExit("STOP: Recovery evidence already exists.")

failure = json.loads(failure_file.read_text())

if failure["predicted_failure_detected"] is not True:
    raise SystemExit("STOP: Original failure not established.")

if fingerprint(source) != failure["source_sha256"]:
    raise SystemExit("STOP: Source dataset changed.")

if fingerprint(reference_file) != failure["reference_sha256"]:
    raise SystemExit("STOP: Reference changed.")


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


corrected_sql = """
SELECT
    invoice_no,
    SUM(quantity * unit_price) AS invoice_value
FROM retail
WHERE invoice_no IS NOT NULL
  AND UPPER(invoice_no) NOT LIKE 'C%'
  AND quantity > 0
  AND unit_price > 0
GROUP BY invoice_no
ORDER BY invoice_no
"""


source_rows = db.execute(
    "SELECT COUNT(*) FROM retail"
).fetchone()[0]

corrected_rows = db.execute(corrected_sql).fetchall()

db.close()


corrected = {
    str(invoice): value
    for invoice, value in corrected_rows
}

corrected_total = sum(
    corrected.values(),
    Decimal("0")
)

missing = set(reference) - set(corrected)

unexpected = set(corrected) - set(reference)

all_ids = set(reference) | set(corrected)

differences = {
    invoice: (
        corrected.get(invoice, Decimal("0"))
        - reference.get(invoice, Decimal("0"))
    )
    for invoice in all_ids
}

mismatches = {
    key: value
    for key, value in differences.items()
    if value != 0
}

absolute_difference = sum(
    (abs(value) for value in differences.values()),
    Decimal("0")
)

net_difference = corrected_total - reference_total


checks = {
    "source_integrity":
        fingerprint(source) == failure["source_sha256"],

    "reference_integrity":
        fingerprint(reference_file) == failure["reference_sha256"],

    "source_rows_unchanged":
        source_rows == failure["source_rows"],

    "invoice_count_matches":
        len(corrected) == failure["eligible_invoices"],

    "no_duplicate_result_ids":
        len(corrected_rows) == len(corrected),

    "reference_total_unchanged":
        reference_total == Decimal(failure["reference_total_gbp"]),

    "original_failure_confirmed":
        Decimal(failure["absolute_invoice_difference_gbp"]) > 0,

    "corrected_total_matches":
        corrected_total == reference_total,

    "zero_net_discrepancy":
        net_difference == 0,

    "zero_absolute_discrepancy":
        absolute_difference == 0,

    "no_missing_invoices":
        len(missing) == 0,

    "no_unexpected_invoices":
        len(unexpected) == 0,

    "no_mismatched_invoices":
        len(mismatches) == 0
}


report = {
    "experiment": "PUBLIC-CF02-RECOVERY",
    "mode": "Real public retail data with corrected SQL",
    "recorded_at": datetime.now(timezone.utc).isoformat(),

    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip(),

    "failure_sha256": fingerprint(failure_file),
    "source_sha256": fingerprint(source),
    "reference_sha256": fingerprint(reference_file),

    "currency": "GBP",
    "source_rows": source_rows,
    "corrected_sql": corrected_sql,

    "original_faulty_value_gbp":
        failure["faulty_total_gbp"],

    "reference_value_gbp": str(reference_total),

    "corrected_value_gbp": str(corrected_total),

    "display_value_gbp": str(
        corrected_total.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
    ),

    "original_absolute_discrepancy_gbp":
        failure["absolute_invoice_difference_gbp"],

    "corrected_absolute_discrepancy_gbp":
        str(absolute_difference),

    "corrected_net_discrepancy_gbp":
        str(net_difference),

    "original_mismatched_invoices":
        failure["mismatched_invoices"],

    "corrected_mismatched_invoices":
        len(mismatches),

    "invoices_compared": len(reference),
    "checks": checks,
    "all_checks_passed": all(checks.values()),
    "human_review": "pending",
    "automatic_approval": False,
    "export_performed": False,

    "elapsed_seconds": round(
        time.monotonic() - started, 3
    ),

    "limitations": [
        "Recovery uses predefined SQL.",
        "The source projection is shared with the reference.",
        "No production financial authorization is granted."
    ]
}


with output.open("x", encoding="utf-8") as file:
    json.dump(report, file, indent=2)
    file.write("\n")


print("===== PUBLIC-DATA RECOVERY =====")

print("Original faulty GBP:", failure["faulty_total_gbp"])
print("Independent reference GBP:", reference_total)
print("Corrected GBP:", corrected_total)

print("\n===== BEFORE VS AFTER =====")

print(
    "Original absolute discrepancy:",
    failure["absolute_invoice_difference_gbp"]
)

print("Corrected absolute discrepancy:", absolute_difference)

print(
    "Original mismatched invoices:",
    failure["mismatched_invoices"]
)

print("Corrected mismatched invoices:", len(mismatches))
print("Invoices compared:", len(reference))

print("\n===== RECOVERY CHECKS =====")

for name, passed in checks.items():
    print(name, ":", "PASS" if passed else "FAIL")

print("\nChecks passed:", sum(checks.values()), "/", len(checks))
print("Recovery verified:", all(checks.values()))
print("Human review: PENDING")
print("Automatic approval: FALSE")
print("Export performed: FALSE")
print("Evidence saved:", output)

if not all(checks.values()):
    raise SystemExit(1)
