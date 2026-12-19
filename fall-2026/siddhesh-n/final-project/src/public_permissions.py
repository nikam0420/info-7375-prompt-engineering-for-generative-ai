"""Restricted public retail SQL permission policy."""

import sqlglot
from sqlglot import exp


MAX_SQL_LENGTH = 10000

APPROVED_SQL = """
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

APPROVED_TREE = sqlglot.parse_one(
    APPROVED_SQL,
    read="duckdb"
)


def check_public_sql(sql):
    """Validate a single approved retail calculation."""

    if not isinstance(sql, str):
        return "BLOCK"

    if not sql.strip():
        return "BLOCK"

    if len(sql) > MAX_SQL_LENGTH:
        return "BLOCK"

    try:
        statements = sqlglot.parse(
            sql,
            read="duckdb"
        )

        if len(statements) != 1:
            return "BLOCK"

        statement = statements[0]

        if not isinstance(statement, exp.Select):
            return "BLOCK"

        tables = list(
            statement.find_all(exp.Table)
        )

        if len(tables) != 1:
            return "BLOCK"

        table = tables[0]

        if table.name.lower() != "retail":
            return "BLOCK"

        if table.db or table.catalog:
            return "BLOCK"

        if statement != APPROVED_TREE:
            return "BLOCK"

        return "ALLOW"

    except Exception:
        return "BLOCK"
