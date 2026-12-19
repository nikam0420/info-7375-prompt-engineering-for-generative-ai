"""Prepare UCI retail data and independent reference results."""

import csv
import hashlib
import json
import subprocess
import time

from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

import openpyxl


started = time.monotonic()

source = Path("private/public-data/Online Retail.xlsx")

projection = Path("private/public-data/retail-lines.csv")

reference_file = Path(
    "private/public-data/invoice-reference.json"
)

evidence = Path("evidence/public-data/retail-profile.json")

expected_hash = (
    "43465a06f2ccf7c8b5bd2892bc7defb52"
    "f97487934fe93b16ae4c3936424676d"
)

if not source.exists():
    raise SystemExit("STOP: Original workbook missing.")

if evidence.exists():
    raise SystemExit("STOP: Original evidence already exists.")

actual_hash = hashlib.sha256(source.read_bytes()).hexdigest()

if actual_hash != expected_hash:
    raise SystemExit("STOP: Workbook fingerprint mismatch.")

print("===== CHECKEDSQL PUBLIC DATA PIPELINE =====")
print("Workbook integrity: PASS")
print("Loading UCI Online Retail workbook...", flush=True)

book = openpyxl.load_workbook(
    source,
    read_only=True,
    data_only=True
)

sheet = book["Online Retail"]

rows = sheet.iter_rows(values_only=True)

headers = list(next(rows))

required = [
    "InvoiceNo",
    "Quantity",
    "InvoiceDate",
    "UnitPrice"
]

if not set(required).issubset(headers):
    raise SystemExit("STOP: Required source columns missing.")

indexes = {name: headers.index(name) for name in required}

counts = Counter()
exclusions = Counter()

all_invoices = set()
eligible_invoices = {}

gross_value = Decimal("0")

earliest = None
latest = None

maximum_price_decimals = 0

projection.parent.mkdir(parents=True, exist_ok=True)

temporary = projection.with_suffix(".tmp")

with temporary.open(
    "w",
    newline="",
    encoding="utf-8"
) as output:

    writer = csv.writer(output)

    writer.writerow([
        "invoice_no",
        "quantity",
        "invoice_date",
        "unit_price"
    ])

    for row in rows:

        counts["source_rows"] += 1

        if counts["source_rows"] % 100000 == 0:
            print(
                "Processed:",
                counts["source_rows"],
                flush=True
            )

        invoice_raw = row[indexes["InvoiceNo"]]
        quantity_raw = row[indexes["Quantity"]]
        date_raw = row[indexes["InvoiceDate"]]
        price_raw = row[indexes["UnitPrice"]]

        if invoice_raw is None or not str(invoice_raw).strip():
            exclusions["missing_invoice"] += 1
            continue

        invoice = str(invoice_raw).strip().upper()

        all_invoices.add(invoice)

        try:
            quantity = Decimal(str(quantity_raw))
            price = Decimal(str(price_raw))

            if not quantity.is_finite() or not price.is_finite():
                raise ValueError("Non-finite number")

            if quantity != quantity.to_integral_value():
                raise ValueError("Non-integer quantity")

        except (InvalidOperation, ValueError):
            exclusions["invalid_numeric_value"] += 1
            continue

        if isinstance(date_raw, datetime):

            date_value = date_raw.isoformat()

            if earliest is None or date_raw < earliest:
                earliest = date_raw

            if latest is None or date_raw > latest:
                latest = date_raw

        else:
            counts["invalid_date"] += 1
            date_value = ""

        maximum_price_decimals = max(
            maximum_price_decimals,
            max(0, -price.as_tuple().exponent)
        )

        writer.writerow([
            invoice,
            int(quantity),
            date_value,
            format(price, "f")
        ])

        counts["projected_rows"] += 1

        if invoice.startswith("C"):
            counts["cancellation_lines"] += 1

        if quantity < 0:
            counts["negative_quantity_lines"] += 1

        if quantity == 0:
            counts["zero_quantity_lines"] += 1

        if price < 0:
            counts["negative_price_lines"] += 1

        if price == 0:
            counts["zero_price_lines"] += 1

        if invoice.startswith("C"):
            exclusions["cancelled_invoice"] += 1
            continue

        if quantity <= 0:
            exclusions["nonpositive_quantity"] += 1
            continue

        if price <= 0:
            exclusions["nonpositive_price"] += 1
            continue

        line_value = quantity * price

        gross_value += line_value

        eligible_invoices[invoice] = (
            eligible_invoices.get(invoice, Decimal("0"))
            + line_value
        )

        counts["eligible_lines"] += 1

book.close()

temporary.replace(projection)

excluded_total = sum(exclusions.values())

if (
    counts["eligible_lines"] + excluded_total
    != counts["source_rows"]
):
    raise SystemExit("STOP: Row accounting mismatch.")

invoice_total = sum(
    eligible_invoices.values(),
    Decimal("0")
)

if invoice_total != gross_value:
    raise SystemExit("STOP: Invoice aggregation mismatch.")

reference = {
    invoice: format(amount, "f")
    for invoice, amount in sorted(eligible_invoices.items())
}

reference_file.write_text(
    json.dumps(reference, indent=2),
    encoding="utf-8"
)

report = {
    "experiment": "PUBLIC-001",
    "mode": "Real public retail transaction data",
    "source": "UCI Online Retail",
    "source_doi": "10.24432/C5BW33",
    "currency": "GBP",
    "metric": "Gross positive non-cancellation line value",
    "calculation": "Independent Python Decimal",
    "recorded_at": datetime.now(timezone.utc).isoformat(),
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip(),
    "source_sha256": actual_hash,
    "projection_sha256": hashlib.sha256(
        projection.read_bytes()
    ).hexdigest(),
    "reference_sha256": hashlib.sha256(
        reference_file.read_bytes()
    ).hexdigest(),
    "source_rows": counts["source_rows"],
    "projected_rows": counts["projected_rows"],
    "unique_invoices": len(all_invoices),
    "eligible_invoices": len(eligible_invoices),
    "eligible_lines": counts["eligible_lines"],
    "excluded_lines": excluded_total,
    "exclusive_exclusion_counts": dict(exclusions),
    "overlapping_quality_indicators": dict(counts),
    "earliest_transaction": (
        earliest.isoformat() if earliest else None
    ),
    "latest_transaction": (
        latest.isoformat() if latest else None
    ),
    "maximum_price_decimal_places": maximum_price_decimals,
    "gross_value_exact_gbp": format(gross_value, "f"),
    "gross_value_display_gbp": str(
        gross_value.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
    ),
    "row_accounting_passed": True,
    "invoice_aggregation_passed": True,
    "customer_identifiers_exported": False,
    "sql_verification": "pending",
    "elapsed_seconds": round(
        time.monotonic() - started, 3
    )
}

with evidence.open("x", encoding="utf-8") as file:
    json.dump(report, file, indent=2)
    file.write("\n")

print("\n===== PUBLIC DATA RESULTS =====")
print("Source rows:", counts["source_rows"])
print("Unique invoices:", len(all_invoices))
print("Eligible invoices:", len(eligible_invoices))
print("Eligible transaction lines:", counts["eligible_lines"])
print("Excluded transaction lines:", excluded_total)

print("\n===== DATA QUALITY =====")

for key in [
    "cancellation_lines",
    "negative_quantity_lines",
    "zero_quantity_lines",
    "negative_price_lines",
    "zero_price_lines",
    "invalid_date"
]:
    print(key, ":", counts[key])

print("\n===== EXCLUSION BREAKDOWN =====")

for key, value in exclusions.items():
    print(key, ":", value)

print("\n===== FINANCIAL REFERENCE =====")
print("Gross value GBP:", report["gross_value_display_gbp"])
print("Exact decimal value:", report["gross_value_exact_gbp"])
print("Maximum price decimals:", maximum_price_decimals)
print("Earliest transaction:", report["earliest_transaction"])
print("Latest transaction:", report["latest_transaction"])

print("\nRow accounting: PASS")
print("Invoice aggregation: PASS")
print("Customer identifiers exported: NO")
print("SQL verification: PENDING")

print("Execution seconds:", report["elapsed_seconds"])
print("Evidence saved:", evidence)
