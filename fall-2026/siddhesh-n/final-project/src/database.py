"""CheckedSQL synthetic database initialization."""

import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]

CONTROLLED_DATA = (
    ROOT / "data" / "synthetic" / "controlled_failure"
)


def read_csv_rows(filename):
    """Read an approved synthetic CSV file."""

    permitted = {
        "orders.csv",
        "order_items.csv",
        "refunds.csv",
    }

    if filename not in permitted:
        raise PermissionError("Unapproved source file")

    path = CONTROLLED_DATA / filename

    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def create_controlled_database(database_path=":memory:"):
    """Build an in-memory database from synthetic records."""

    connection = duckdb.connect(str(database_path))

    connection.execute("""
        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            order_date DATE NOT NULL,
            status VARCHAR NOT NULL,
            order_total_cents BIGINT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE order_items (
            item_id INTEGER PRIMARY KEY,
            order_id INTEGER REFERENCES orders(order_id),
            product VARCHAR NOT NULL,
            quantity INTEGER NOT NULL,
            item_total_cents BIGINT NOT NULL
        )
    """)

    connection.execute("""
        CREATE TABLE refunds (
            refund_id INTEGER PRIMARY KEY,
            order_id INTEGER REFERENCES orders(order_id),
            refund_amount_cents BIGINT NOT NULL
        )
    """)

    for row in read_csv_rows("orders.csv"):
        connection.execute(
            "INSERT INTO orders VALUES (?, ?, ?, ?)",
            [
                int(row["order_id"]),
                row["order_date"],
                row["status"],
                int(row["order_total_cents"]),
            ],
        )

    for row in read_csv_rows("order_items.csv"):
        connection.execute(
            "INSERT INTO order_items VALUES (?, ?, ?, ?, ?)",
            [
                int(row["item_id"]),
                int(row["order_id"]),
                row["product"],
                int(row["quantity"]),
                int(row["item_total_cents"]),
            ],
        )

    for row in read_csv_rows("refunds.csv"):
        connection.execute(
            "INSERT INTO refunds VALUES (?, ?, ?)",
            [
                int(row["refund_id"]),
                int(row["order_id"]),
                int(row["refund_amount_cents"]),
            ],
        )

    return connection
