"""Synthetic development demonstration."""

import json
from datetime import datetime, timezone
from src.reconciliation import reconcile_orders


expected = [(101, 10000), (102, 10000), (103, 20000)]

actual = [(101, 15000), (102, 5000), (103, 20000)]

result = reconcile_orders(expected, actual)

record = {
    "experiment": "Offsetting financial errors",
    "mode": "Synthetic development demonstration",
    "recorded_at": datetime.now(timezone.utc).isoformat(),
    "expected_orders": expected,
    "reported_orders": actual,
    "aggregate_only_would_accept": (
        result["expected_total_cents"]
        == result["actual_total_cents"]
    ),
    "reconciliation": result
}

assert result["verified"] is False
assert result["absolute_difference_cents"] == 10000
assert result["mismatched_ids"] == [101, 102]

print(json.dumps(record, indent=2))
