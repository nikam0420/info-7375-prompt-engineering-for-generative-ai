"""
Pre-implementation reconciliation tests.

Synthetic development examples.
Test structure assisted by ChatGPT.
"""

from src.reconciliation import reconcile_orders


def test_matching_orders():
    expected = [(101, 10000), (102, 10000), (103, 20000)]
    actual = [(101, 10000), (102, 10000), (103, 20000)]

    result = reconcile_orders(expected, actual)

    assert result["verified"] is True
    assert result["absolute_difference_cents"] == 0


def test_offsetting_errors():
    expected = [(101, 10000), (102, 10000), (103, 20000)]
    actual = [(101, 15000), (102, 5000), (103, 20000)]

    result = reconcile_orders(expected, actual)

    assert result["verified"] is False
    assert result["absolute_difference_cents"] == 10000
    assert set(result["mismatched_ids"]) == {101, 102}


def test_missing_order():
    expected = [(101, 10000), (102, 10000)]
    actual = [(101, 10000)]

    result = reconcile_orders(expected, actual)

    assert result["verified"] is False
    assert result["missing_ids"] == [102]


def test_unexpected_order():
    expected = [(101, 10000)]
    actual = [(101, 10000), (102, 10000)]

    result = reconcile_orders(expected, actual)

    assert result["verified"] is False
    assert result["unexpected_ids"] == [102]


def test_duplicate_order():
    expected = [(101, 10000), (102, 10000)]
    actual = [(101, 10000), (101, 10000), (102, 10000)]

    result = reconcile_orders(expected, actual)

    assert result["verified"] is False
    assert result["duplicate_ids"] == [101]
