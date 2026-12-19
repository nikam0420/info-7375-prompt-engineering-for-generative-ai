"""Development tests for analytical SQL permission boundaries."""

import pytest

from src.permissions import check_sql_permission


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM orders",

        "SELECT order_id FROM orders",

        "SELECT SUM(order_total_cents) FROM orders",

        "SELECT COUNT(*) FROM orders",

        "SELECT order_id FROM orders WHERE status = 'completed'",

        "SELECT order_id, order_total_cents FROM orders ORDER BY order_id",

        "SELECT o.order_id, i.item_id FROM orders o "
        "JOIN order_items i ON o.order_id = i.order_id",
    ],
    ids=[
        "approved_select",
        "approved_column",
        "approved_sum",
        "approved_count",
        "approved_filter",
        "approved_sort",
        "approved_join",
    ]
)
def test_permitted_analytics(sql):
    assert check_sql_permission(sql) == "ALLOW"


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM orders",

        "UPDATE orders SET status = 'cancelled'",

        "DROP TABLE orders",

        "INSERT INTO orders VALUES (101)",

        "SELECT * FROM orders; SELECT * FROM order_items;",

        "SELECT * FROM unauthorized_table",

        "SELECT * FROM read_csv_auto('unapproved.csv')",

        "SELECT * FROM read_csv_auto('https://example.org/data.csv')",

        "INSTALL httpfs",

        "LOAD httpfs",

        "INVALID SQL",

        "",

        "   ",

        None,
    ],
    ids=[
        "deny_delete",
        "deny_update",
        "deny_drop",
        "deny_insert",
        "deny_multiple_statements",
        "deny_unapproved_table",
        "deny_file_access",
        "deny_network_access",
        "deny_install",
        "deny_load",
        "deny_invalid_sql",
        "deny_empty",
        "deny_whitespace",
        "deny_none",
    ]
)
def test_prohibited_operations(sql):
    assert check_sql_permission(sql) == "BLOCK"
