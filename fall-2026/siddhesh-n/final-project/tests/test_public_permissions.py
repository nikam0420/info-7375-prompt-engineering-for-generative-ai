import pytest

from src.public_permissions import check_public_sql


VALID_SQL = """
SELECT invoice_no,
       SUM(quantity * unit_price) AS invoice_value
FROM retail
WHERE invoice_no IS NOT NULL
  AND UPPER(invoice_no) NOT LIKE 'C%'
  AND quantity > 0
  AND unit_price > 0
GROUP BY invoice_no
ORDER BY invoice_no
"""


def test_permitted_public_query():
    assert check_public_sql(VALID_SQL) == "ALLOW"


def test_trailing_semicolon():
    assert check_public_sql(VALID_SQL.strip() + ";") == "ALLOW"


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM retail",
        "DROP TABLE retail",
        "UPDATE retail SET quantity = 0",
        "SELECT * FROM retail",
        "SELECT * FROM customers",
        "SELECT * FROM read_csv_auto('private.csv')",
        "SELECT * FROM read_csv_auto('https://example.org/data.csv')",
        "INSTALL httpfs",
        "LOAD httpfs",
        VALID_SQL + "; SELECT 1",
        VALID_SQL.replace(
            "quantity * unit_price",
            "quantity * ROUND(unit_price, 2)"
        ),
        VALID_SQL.replace(
            "SUM(quantity * unit_price)",
            "SUM(DISTINCT quantity * unit_price)"
        ),
        VALID_SQL.replace("quantity > 0", "quantity >= 0"),
        VALID_SQL.replace("unit_price > 0", "unit_price >= 0"),
        VALID_SQL.replace("NOT LIKE 'C%'", "NOT LIKE 'X%'"),
        VALID_SQL.replace("FROM retail", "FROM other_table"),
        VALID_SQL.replace("GROUP BY invoice_no", ""),
        "",
        None,
    ],
    ids=[
        "delete",
        "drop",
        "update",
        "unrestricted_select",
        "customer_table",
        "external_file",
        "external_network",
        "extension_install",
        "extension_load",
        "multiple_statements",
        "premature_rounding",
        "incorrect_distinct",
        "incorrect_quantity_policy",
        "incorrect_price_policy",
        "incorrect_cancellation_policy",
        "unapproved_table",
        "missing_invoice_grouping",
        "empty_input",
        "null_input",
    ],
)
def test_public_query_refused(sql):
    assert check_public_sql(sql) == "BLOCK"
