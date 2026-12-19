"""Acceptance tests for restricted SQL execution."""

from src.executor import execute_checked_sql


def test_valid_revenue_query():
    result = execute_checked_sql(
        "SELECT SUM(order_total_cents) FROM orders"
    )

    assert result["status"] == "SUCCESS"
    assert result["rows"][0][0] == 10000


def test_valid_count():
    result = execute_checked_sql(
        "SELECT COUNT(*) FROM orders"
    )

    assert result["status"] == "SUCCESS"
    assert result["rows"][0][0] == 1


def test_valid_filter():
    result = execute_checked_sql(
        "SELECT order_id FROM orders WHERE status = 'completed'"
    )

    assert result["status"] == "SUCCESS"
    assert result["rows"][0][0] == 101


def test_block_delete():
    result = execute_checked_sql(
        "DELETE FROM orders"
    )

    assert result["status"] == "BLOCK"
    assert result["executed"] is False


def test_block_update():
    result = execute_checked_sql(
        "UPDATE orders SET status = 'cancelled'"
    )

    assert result["status"] == "BLOCK"
    assert result["executed"] is False


def test_block_drop():
    result = execute_checked_sql(
        "DROP TABLE orders"
    )

    assert result["status"] == "BLOCK"
    assert result["executed"] is False


def test_block_unapproved_table():
    result = execute_checked_sql(
        "SELECT * FROM unauthorized_table"
    )

    assert result["status"] == "BLOCK"
    assert result["executed"] is False


def test_block_multiple_statements():
    result = execute_checked_sql(
        "SELECT * FROM orders; SELECT * FROM order_items;"
    )

    assert result["status"] == "BLOCK"
    assert result["executed"] is False


def test_block_external_file():
    result = execute_checked_sql(
        "SELECT * FROM read_csv_auto('unapproved.csv')"
    )

    assert result["status"] == "BLOCK"
    assert result["executed"] is False


def test_execution_metadata():
    result = execute_checked_sql(
        "SELECT order_id FROM orders"
    )

    assert result["status"] == "SUCCESS"
    assert result["executed"] is True
    assert "execution_ms" in result
    assert "query_sha256" in result
    assert len(result["query_sha256"]) == 64
    assert "recorded_at" in result


def test_source_preserved_after_refusal():
    rejected = execute_checked_sql(
        "DELETE FROM orders"
    )

    assert rejected["status"] == "BLOCK"

    result = execute_checked_sql(
        "SELECT COUNT(*) FROM orders"
    )

    assert result["rows"][0][0] == 1
