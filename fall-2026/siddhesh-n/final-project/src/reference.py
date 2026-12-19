"""Independent financial reference calculation from approved CSV."""

import csv
import hashlib
import io

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

SOURCE = (
    ROOT
    / "data"
    / "synthetic"
    / "controlled_failure"
    / "orders.csv"
)


def calculate_reference():
    """Calculate completed-order revenue without SQL."""

    raw = SOURCE.read_bytes()

    source_hash = hashlib.sha256(raw).hexdigest()

    reader = csv.DictReader(
        io.StringIO(raw.decode("utf-8"))
    )

    required = {
        "order_id",
        "order_date",
        "status",
        "order_total_cents",
    }

    if set(reader.fieldnames or []) != required:
        raise ValueError("Unexpected source schema.")

    seen = set()
    eligible = []
    excluded = []

    for row in reader:

        order_id = int(row["order_id"])

        if order_id in seen:
            raise ValueError("Duplicate source order.")

        seen.add(order_id)

        amount = int(row["order_total_cents"])

        if amount < 0:
            raise ValueError("Negative order amount.")

        status = row["status"]

        if status == "completed":
            eligible.append((order_id, amount))

        elif status in {"cancelled", "refunded"}:
            excluded.append(order_id)

        else:
            raise ValueError("Unknown order status.")

    if not eligible:
        raise ValueError("No eligible orders available.")

    return {
        "method": "Independent Python CSV calculation",
        "source_sha256": source_hash,
        "source_order_count": len(seen),
        "eligible_order_count": len(eligible),
        "excluded_order_ids": excluded,
        "orders": eligible,
        "revenue_cents": sum(
            amount for _, amount in eligible
        ),
    }
