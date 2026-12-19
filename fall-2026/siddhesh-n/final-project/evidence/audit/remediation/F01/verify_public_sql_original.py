"""Independent DuckDB verification of UCI retail financial results."""

import duckdb
import hashlib
import json
import subprocess
import time

from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


started = time.monotonic()

folder = Path("private/public-data")

projection = folder / "retail-lines.csv"

reference_file = folder / "invoice-reference.json"

profile_file = Path("evidence/public-data/retail-profile.json")

output = Path("evidence/public-data/duckdb-verification.json")

if output.exists():
    raise SystemExit("STOP: Verification evidence already exists.")


def fingerprint(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


profile = json.loads(profile_file.read_text())

print("===== SOURCE INTEGRITY =====")

if fingerprint(projection) != profile["projection_sha256"]:
    raise SystemExit("STOP: Transaction CSV changed.")

if fingerprint(reference_file) != profile["reference_sha256"]:
    raise SystemExit("STOP: Python reference changed.")

if profile["maximum_price_decimal_places"] > 3:
    raise SystemExit("STOP: SQL decimal scale insufficient.")

print("Transaction fingerprint: PASS")
print("Reference fingerprint: PASS")

db = duckdb.connect(":memory:")

db.execute("""
    CREATE TABLE retail AS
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
""", [str(projection)])

db.execute("SET enable_external_access = false")

print("\n===== DATABASE INITIALIZATION =====")

source_count = db.execute("""
    SELECT COUNT(*) FROM retail
""").fetchone()[0]

print("Loaded transaction lines:", source_count)

if source_count != profile["projected_rows"]:
    raise SystemExit("STOP: Source row count mismatch.")


aggregate_sql = """
SELECT
    COUNT(*) AS eligible_lines,
    COUNT(DISTINCT invoice_no) AS eligible_invoices,
    SUM(quantity * unit_price) AS gross_value
FROM retail
WHERE invoice_no IS NOT NULL
  AND UPPER(invoice_no) NOT LIKE 'C%'
  AND quantity > 0
  AND unit_price > 0
"""


invoice_sql = """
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


sql_started = time.monotonic()

aggregate = db.execute(aggregate_sql).fetchone()

invoice_rows = db.execute(invoice_sql).fetchall()

sql_seconds = round(
    time.monotonic() - sql_started, 4
)

sql_lines = aggregate[0]
sql_invoices = aggregate[1]
sql_total = aggregate[2]

if not isinstance(sql_total, Decimal):
    raise SystemExit("STOP: Expected exact decimal SQL result.")

python_total = Decimal(
    profile["gross_value_exact_gbp"]
)

python_invoices = {
    key: Decimal(value)
    for key, value in json.loads(
        reference_file.read_text()
    ).items()
}

sql_invoice_map = {
    str(invoice): amount
    for invoice, amount in invoice_rows
}

missing = set(python_invoices) - set(sql_invoice_map)

unexpected = set(sql_invoice_map) - set(python_invoices)

common = set(python_invoices) & set(sql_invoice_map)

mismatched = [
    key for key in common
    if python_invoices[key] != sql_invoice_map[key]
]

all_ids = set(python_invoices) | set(sql_invoice_map)

absolute_difference = sum(
    (
        abs(
            python_invoices.get(key, Decimal("0"))
            - sql_invoice_map.get(key, Decimal("0"))
        )
        for key in all_ids
    ),
    Decimal("0")
)

net_difference = sql_total - python_total

sql_invoice_total = sum(
    sql_invoice_map.values(),
    Decimal("0")
)

checks = {
    "source_row_count":
        source_count == profile["projected_rows"],

    "eligible_line_count":
        sql_lines == profile["eligible_lines"],

    "eligible_invoice_count":
        sql_invoices == profile["eligible_invoices"],

    "aggregate_revenue_match":
        sql_total == python_total,

    "invoice_sum_match":
        sql_invoice_total == sql_total,

    "reference_invoice_count":
        len(python_invoices) == sql_invoices,

    "no_missing_invoices":
        len(missing) == 0,

    "no_unexpected_invoices":
        len(unexpected) == 0,

    "no_mismatched_invoices":
        len(mismatched) == 0,

    "zero_absolute_discrepancy":
        absolute_difference == Decimal("0"),

    "zero_net_discrepancy":
        net_difference == Decimal("0")
}

db.close()

record = {
    "experiment": "PUBLIC-002",
    "mode": "Real public-data DuckDB verification",
    "source": "UCI Online Retail",
    "recorded_at": datetime.now(timezone.utc).isoformat(),
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip(),
    "duckdb_version": duckdb.__version__,
    "projection_sha256": fingerprint(projection),
    "reference_sha256": fingerprint(reference_file),
    "currency": "GBP",
    "metric": profile["metric"],
    "aggregate_sql": aggregate_sql,
    "invoice_sql": invoice_sql,
    "source_rows": source_count,
    "eligible_lines": sql_lines,
    "eligible_invoices": sql_invoices,
    "python_reference_gbp": str(python_total),
    "duckdb_result_gbp": str(sql_total),
    "display_result_gbp": str(
        sql_total.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
    ),
    "net_discrepancy_gbp": str(net_difference),
    "absolute_discrepancy_gbp": str(absolute_difference),
    "missing_invoice_count": len(missing),
    "unexpected_invoice_count": len(unexpected),
    "mismatched_invoice_count": len(mismatched),
    "invoice_records_compared": len(common),
    "checks": checks,
    "all_checks_passed": all(checks.values()),
    "sql_execution_seconds": sql_seconds,
    "total_execution_seconds": round(
        time.monotonic() - started, 4
    ),
    "limitations": [
        "Both calculations share the original workbook.",
        "SQL uses a Python-prepared source projection.",
        "Agreement does not establish business-definition correctness.",
        "This metric is not audited net revenue.",
        "SQL queries in this experiment are predefined."
    ]
}

with output.open("x", encoding="utf-8") as file:
    json.dump(record, file, indent=2)
    file.write("\n")

print("\n===== FINANCIAL COMPARISON =====")

print("Python reference GBP:", python_total)
print("DuckDB result GBP:", sql_total)
print("Net discrepancy GBP:", net_difference)
print("Absolute discrepancy GBP:", absolute_difference)

print("\n===== INVOICE RECONCILIATION =====")

print("Eligible transaction lines:", sql_lines)
print("Eligible invoices:", sql_invoices)
print("Invoices compared:", len(common))
print("Missing invoices:", len(missing))
print("Unexpected invoices:", len(unexpected))
print("Mismatched invoices:", len(mismatched))

print("\n===== VERIFICATION CHECKS =====")

for name, passed in checks.items():
    print(name, ":", "PASS" if passed else "FAIL")

print("\nChecks passed:", sum(checks.values()), "/", len(checks))

print("SQL execution seconds:", sql_seconds)

print("All checks passed:", all(checks.values()))

print("Evidence saved:", output)

if not all(checks.values()):
    raise SystemExit("STOP: Reconciliation failed.")
