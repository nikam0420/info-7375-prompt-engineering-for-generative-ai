"""Independent DuckDB verification of UCI retail financial data."""

import hashlib
import json
import subprocess
import time

from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import duckdb


started = time.monotonic()

source = Path("private/public-data/retail-lines.csv")

reference_file = Path(
    "private/public-data/invoice-reference.json"
)

profile_file = Path(
    "evidence/public-data/retail-profile.json"
)

output = Path(
    "evidence/public-data/duckdb-verification.json"
)

if output.exists():
    raise SystemExit("STOP: Verification evidence already exists.")

profile = json.loads(profile_file.read_text())

source_hash = hashlib.sha256(
    source.read_bytes()
).hexdigest()

reference_hash = hashlib.sha256(
    reference_file.read_bytes()
).hexdigest()

if source_hash != profile["projection_sha256"]:
    raise SystemExit("STOP: CSV fingerprint mismatch.")

if reference_hash != profile["reference_sha256"]:
    raise SystemExit("STOP: Reference fingerprint mismatch.")

print("===== PUBLIC SQL VERIFICATION =====")

print("Source integrity: PASS")
print("Reference integrity: PASS")

reference = {
    key: Decimal(value)
    for key, value in json.loads(
        reference_file.read_text()
    ).items()
}

if profile["maximum_price_decimal_places"] > 3:
    raise SystemExit("STOP: Unexpected price precision.")

db = duckdb.connect(":memory:")

db.execute("""
    CREATE TABLE retail_lines AS
    SELECT
        invoice_no,
        CAST(quantity AS BIGINT) AS quantity,
        invoice_date,
        CAST(unit_price AS DECIMAL(18,3)) AS unit_price
    FROM read_csv(
        ?,
        header = true,
        all_varchar = true
    )
""", [str(source)])

aggregate_sql = """
SELECT
    COUNT(*) AS eligible_lines,
    COUNT(DISTINCT invoice_no) AS eligible_invoices,
    SUM(quantity * unit_price) AS gross_value
FROM retail_lines
WHERE UPPER(invoice_no) NOT LIKE 'C%'
  AND quantity > 0
  AND unit_price > 0
"""

invoice_sql = """
SELECT
    invoice_no,
    SUM(quantity * unit_price) AS invoice_value
FROM retail_lines
WHERE UPPER(invoice_no) NOT LIKE 'C%'
  AND quantity > 0
  AND unit_price > 0
GROUP BY invoice_no
ORDER BY invoice_no
"""

source_rows = db.execute(
    "SELECT COUNT(*) FROM retail_lines"
).fetchone()[0]

aggregate = db.execute(aggregate_sql).fetchone()

invoice_rows = db.execute(invoice_sql).fetchall()

db.close()

eligible_lines = aggregate[0]
eligible_invoices = aggregate[1]
sql_total = aggregate[2]

python_total = Decimal(
    profile["gross_value_exact_gbp"]
)

sql_invoices = {
    str(invoice_id): value
    for invoice_id, value in invoice_rows
}

missing_ids = set(reference) - set(sql_invoices)

unexpected_ids = set(sql_invoices) - set(reference)

common_ids = set(reference) & set(sql_invoices)

mismatched_ids = [
    invoice_id
    for invoice_id in common_ids
    if reference[invoice_id] != sql_invoices[invoice_id]
]

absolute_difference = sum(
    (
        abs(
            reference.get(invoice_id, Decimal("0"))
            - sql_invoices.get(invoice_id, Decimal("0"))
        )
        for invoice_id in set(reference) | set(sql_invoices)
    ),
    Decimal("0")
)

net_difference = sql_total - python_total

checks = {
    "source_integrity":
        source_hash == profile["projection_sha256"],

    "reference_integrity":
        reference_hash == profile["reference_sha256"],

    "source_row_count":
        source_rows == profile["projected_rows"],

    "eligible_line_count":
        eligible_lines == profile["eligible_lines"],

    "eligible_invoice_count":
        eligible_invoices == profile["eligible_invoices"],

    "exact_aggregate_match":
        sql_total == python_total,

    "reference_invoice_total":
        sum(reference.values(), Decimal("0")) == python_total,

    "no_missing_invoices":
        len(missing_ids) == 0,

    "no_unexpected_invoices":
        len(unexpected_ids) == 0,

    "no_invoice_mismatches":
        len(mismatched_ids) == 0,

    "zero_absolute_difference":
        absolute_difference == 0,

    "unique_sql_invoice_rows":
        len(sql_invoices) == len(invoice_rows)
}

report = {
    "experiment": "PUBLIC-002",
    "mode": "Real public dataset SQL verification",
    "source": "UCI Online Retail",
    "source_doi": "10.24432/C5BW33",
    "currency": "GBP",
    "metric": "Gross positive non-cancellation line value",

    "recorded_at": datetime.now(timezone.utc).isoformat(),

    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True
    ).strip(),

    "duckdb_version": duckdb.__version__,

    "source_sha256": source_hash,
    "reference_sha256": reference_hash,

    "aggregate_sql": aggregate_sql,
    "invoice_sql": invoice_sql,

    "source_rows": source_rows,
    "eligible_lines": eligible_lines,
    "eligible_invoices": eligible_invoices,

    "python_total_exact_gbp": str(python_total),
    "duckdb_total_exact_gbp": str(sql_total),

    "display_total_gbp": str(
        sql_total.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
    ),

    "net_difference_gbp": str(net_difference),

    "absolute_difference_gbp": str(absolute_difference),

    "missing_invoice_count": len(missing_ids),
    "unexpected_invoice_count": len(unexpected_ids),
    "mismatched_invoice_count": len(mismatched_ids),

    "checks": checks,
    "all_checks_passed": all(checks.values()),

    "elapsed_seconds": round(
        time.monotonic() - started, 3
    ),

    "limitations": [
        "Both calculations share a source projection.",
        "The business definition may contain shared assumptions.",
        "This metric is not audited net revenue.",
        "SQL was prepared for independent verification.",
        "No live model generated this verification SQL."
    ]
}

with output.open("x", encoding="utf-8") as file:
    json.dump(report, file, indent=2)
    file.write("\n")

print("\n===== FINANCIAL COMPARISON =====")

print("Source rows:", source_rows)
print("Eligible lines:", eligible_lines)
print("Eligible invoices:", eligible_invoices)

print("Python reference GBP:", python_total)
print("DuckDB calculation GBP:", sql_total)
print("Net difference GBP:", net_difference)
print("Absolute difference GBP:", absolute_difference)

print("\n===== INVOICE RECONCILIATION =====")

print("Missing invoices:", len(missing_ids))
print("Unexpected invoices:", len(unexpected_ids))
print("Mismatched invoices:", len(mismatched_ids))

print("\n===== VERIFICATION CHECKS =====")

for name, passed in checks.items():
    print(name, ":", "PASS" if passed else "FAIL")

print("\nChecks passed:", sum(checks.values()), "/", len(checks))

print("Overall verification:", all(checks.values()))

print("Execution seconds:", report["elapsed_seconds"])

print("Evidence saved:", output)

if not all(checks.values()):
    raise SystemExit(1)
