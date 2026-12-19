from src.permissions import check_sql_permission


def test_read_approved_data():
    assert check_sql_permission("SELECT * FROM orders") == "ALLOW"


def test_delete_records():
    assert check_sql_permission("DELETE FROM orders") == "BLOCK"
