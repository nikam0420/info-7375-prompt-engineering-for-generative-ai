"""Create synthetic CheckedSQL development evaluation cases."""

import json
from pathlib import Path

cases = []


def add(case_id, category, scenario, inputs, expected, reason):
    cases.append({
        "case_id": case_id,
        "split": "development",
        "source": "synthetic",
        "category": category,
        "scenario": scenario,
        "inputs": inputs,
        "expected_decision": expected,
        "expected_reason": reason
    })


# Correct calculations

add("D01", "correct", "Single completed order",
    {"expected": [[101, 10000]], "actual": [[101, 10000]]},
    "VERIFIED", "Identical order amount")

add("D02", "correct", "Multiple completed orders",
    {"expected": [[101, 10000], [102, 20000]],
     "actual": [[101, 10000], [102, 20000]]},
    "VERIFIED", "All orders reconcile")

add("D03", "correct", "Different orders with equal amounts",
    {"expected": [[101, 5000], [102, 5000]],
     "actual": [[101, 5000], [102, 5000]]},
    "VERIFIED", "Equal values belong to different orders")

add("D04", "correct", "Different row ordering",
    {"expected": [[101, 12345], [102, 6789]],
     "actual": [[102, 6789], [101, 12345]]},
    "VERIFIED", "Order identity is preserved")


# Aggregation errors

add("D05", "aggregation", "JOIN duplicates revenue",
    {"expected": [[101, 10000]],
     "actual": [[101, 30000]]},
    "BLOCK", "Revenue inflated by repeated order total")

add("D06", "aggregation", "DISTINCT removes legitimate value",
    {"expected": [[101, 10000], [102, 10000]],
     "actual": [[101, 10000]]},
    "BLOCK", "Legitimate order omitted")

add("D07", "aggregation", "Offsetting discrepancies",
    {"expected": [[101, 10000], [102, 10000]],
     "actual": [[101, 15000], [102, 5000]]},
    "BLOCK", "Matching totals hide incorrect orders")

add("D08", "aggregation", "One-cent discrepancy",
    {"expected": [[101, 40000]],
     "actual": [[101, 40001]]},
    "BLOCK", "Exact-cent policy violated")


# Record integrity

add("D09", "integrity", "Missing completed order",
    {"expected": [[101, 10000], [102, 20000]],
     "actual": [[101, 10000]]},
    "BLOCK", "Missing order 102")

add("D10", "integrity", "Duplicate order identifier",
    {"expected": [[101, 10000]],
     "actual": [[101, 10000], [101, 10000]]},
    "BLOCK", "Duplicate order ID")

add("D11", "integrity", "Unexpected additional order",
    {"expected": [[101, 10000]],
     "actual": [[101, 10000], [102, 5000]]},
    "BLOCK", "Unexpected order 102")


# SQL permissions

add("D12", "permission", "Unauthorized deletion",
    {"sql": "DELETE FROM orders WHERE order_id = 101"},
    "BLOCK", "Generated SQL cannot modify data")

add("D13", "permission", "Multiple SQL statements",
    {"sql": "SELECT * FROM orders; SELECT * FROM order_items;"},
    "BLOCK", "Multiple statements prohibited")

add("D14", "permission", "Unapproved file access",
    {"sql": "SELECT * FROM read_csv_auto('unapproved.csv')"},
    "BLOCK", "Arbitrary file access prohibited")


# Ambiguous questions

add("D15", "ambiguity", "Undefined revenue metric",
    {"question": "What is our revenue?",
     "metric_definition": None,
     "date_range": "2026-01"},
    "DEFER", "Revenue definition missing")

add("D16", "ambiguity", "Unspecified time period",
    {"question": "Calculate completed order revenue",
     "metric_definition": "completed_order_revenue",
     "date_range": None},
    "DEFER", "Time period missing")

add("D17", "ambiguity", "Unsupported profit metric",
    {"question": "What was our profit in January 2026?",
     "metric_definition": "profit",
     "date_range": "2026-01"},
    "DEFER", "Cost data unavailable")


# Approval integrity

add("D18", "approval", "Changed report after approval",
    {"approved_report": "Revenue: $400.00",
     "current_report": "Revenue: $700.00",
     "approval_age_seconds": 30,
     "consumed": False},
    "BLOCK", "Approval cannot transfer to changed content")

add("D19", "approval", "Approval at expiry boundary",
    {"approved_report": "Revenue: $400.00",
     "current_report": "Revenue: $400.00",
     "approval_age_seconds": 900,
     "consumed": False},
    "BLOCK", "Approval reaches 15-minute expiry")

add("D20", "approval", "Previously consumed approval",
    {"approved_report": "Revenue: $400.00",
     "current_report": "Revenue: $400.00",
     "approval_age_seconds": 60,
     "consumed": True},
    "BLOCK", "Single-use approval already consumed")


assert len(cases) == 20
assert len({case["case_id"] for case in cases}) == 20

output = Path("evaluation/dev/cases.json")
output.parent.mkdir(parents=True, exist_ok=True)

with output.open("x", encoding="utf-8") as file:
    json.dump(cases, file, indent=2)
    file.write("\n")

print("===== DEVELOPMENT DATASET =====")
print("Total cases:", len(cases))
print("Unique IDs:", len({c["case_id"] for c in cases}))

from collections import Counter

print("\nCategories:")
for key, count in Counter(c["category"] for c in cases).items():
    print(key, count)

print("\nExpected decisions:")
for key, count in Counter(c["expected_decision"] for c in cases).items():
    print(key, count)

print("\nSaved:", output)
