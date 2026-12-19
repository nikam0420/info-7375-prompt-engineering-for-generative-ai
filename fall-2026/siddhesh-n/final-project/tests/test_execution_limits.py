"""Independent checks of execution restrictions."""

import duckdb
import pytest

from src import executor
from src.database import create_controlled_database


@pytest.fixture
def restricted_db(tmp_path):

    path = tmp_path / "restricted.duckdb"

    initializer = create_controlled_database(path)
    initializer.close()

    connection = executor.open_restricted_database(path)

    try:
        yield connection
    finally:
        connection.close()


def test_database_read_only(restricted_db):

    before = restricted_db.execute(
        "SELECT COUNT(*) FROM orders"
    ).fetchone()[0]

    with pytest.raises(duckdb.Error):
        restricted_db.execute("DELETE FROM orders")

    after = restricted_db.execute(
        "SELECT COUNT(*) FROM orders"
    ).fetchone()[0]

    assert before == after == 1


def test_external_access_disabled(restricted_db):

    value = restricted_db.execute(
        "SELECT current_setting('enable_external_access')"
    ).fetchone()[0]

    assert value is False


def test_extension_autoload_disabled(restricted_db):

    value = restricted_db.execute(
        "SELECT current_setting('autoload_known_extensions')"
    ).fetchone()[0]

    assert value is False


def test_extension_install_disabled(restricted_db):

    value = restricted_db.execute(
        "SELECT current_setting('autoinstall_known_extensions')"
    ).fetchone()[0]

    assert value is False


def test_configuration_locked(restricted_db):

    value = restricted_db.execute(
        "SELECT current_setting('lock_configuration')"
    ).fetchone()[0]

    assert value is True


def test_row_limit_enforced(monkeypatch):

    monkeypatch.setattr(executor, "MAX_ROWS", 2)

    result = executor.run_worker(
        "SELECT item_id FROM order_items"
    )

    assert result["status"] == "STOP"
    assert result["rows"] == []
    assert result["reason"] == "Result row budget exceeded"


def test_timeout_enforced(monkeypatch):

    monkeypatch.setattr(executor, "MAX_SECONDS", 0.001)

    result = executor.execute_checked_sql(
        "SELECT order_id FROM orders"
    )

    assert result["status"] == "STOP"
    assert result["reason"] == "Execution timeout exceeded"
    assert result["rows"] == []
