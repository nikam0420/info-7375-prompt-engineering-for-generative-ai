"""
CheckedSQL independent order-level reconciliation.

Monetary values are represented in integer cents.
"""

from collections import Counter


def reconcile_orders(expected, actual):
    """Compare individual orders and aggregate revenue."""

    expected = list(expected)
    actual = list(actual)

    for order_id, amount in expected + actual:

        if type(order_id) is not int:
            raise TypeError("Order ID must be an integer.")

        if type(amount) is not int:
            raise TypeError("Amount must be integer cents.")

    expected_counts = Counter(
        order_id for order_id, amount in expected
    )

    actual_counts = Counter(
        order_id for order_id, amount in actual
    )

    duplicate_ids = sorted(
        {key for key, count in expected_counts.items()
         if count > 1}
        |
        {key for key, count in actual_counts.items()
         if count > 1}
    )

    expected_map = dict(expected)
    actual_map = dict(actual)

    missing_ids = sorted(
        set(expected_map) - set(actual_map)
    )

    unexpected_ids = sorted(
        set(actual_map) - set(expected_map)
    )

    common_ids = set(expected_map) & set(actual_map)

    mismatched_ids = sorted(
        key for key in common_ids
        if expected_map[key] != actual_map[key]
    )

    expected_total = sum(
        amount for _, amount in expected
    )

    actual_total = sum(
        amount for _, amount in actual
    )

    absolute_difference = None

    if not duplicate_ids:
        all_ids = set(expected_map) | set(actual_map)

        absolute_difference = sum(
            abs(expected_map.get(key, 0)
                - actual_map.get(key, 0))
            for key in all_ids
        )

    verified = (
        len(expected) > 0
        and not duplicate_ids
        and not missing_ids
        and not unexpected_ids
        and not mismatched_ids
        and expected_total == actual_total
    )

    return {
        "verified": verified,
        "expected_total_cents": expected_total,
        "actual_total_cents": actual_total,
        "net_difference_cents": actual_total - expected_total,
        "absolute_difference_cents": absolute_difference,
        "missing_ids": missing_ids,
        "unexpected_ids": unexpected_ids,
        "duplicate_ids": duplicate_ids,
        "mismatched_ids": mismatched_ids,
    }
