# Post-Audit Multi-Order Experiment

## Finding

F04 identified a limitation in the original CF01
single-order synthetic dataset.

## Purpose

Determine whether the existing verification workflow
can detect incorrect financial queries when multiple
orders, statuses, dates and item relationships exist.

## Dataset

All records are synthetic.

The dataset contains eight orders, eleven order item
records and one refund record.

The original CF01 fixture remains unchanged.

## Business definition

Only completed orders contribute to revenue.

Each completed order contributes its recorded total
exactly once, regardless of its number of item records.

Cancelled and refunded orders are excluded.

Monetary amounts are represented in integer cents.

## Expected reference

Eligible order identifiers:

201, 202, 203, 206, 207 and 208.

Expected completed-order revenue:

10000 + 10000 + 20000 + 7500 + 12500 + 5000
= 65000 cents.

## Predeclared test cases

| Case | Condition | Expected behavior |
|---|---|---|
| M01 | Correct completed-order query | HUMAN_REVIEW |
| M02 | Missing status filter | Reject incorrect result |
| M03 | One-to-many INNER JOIN | Reject incorrect result |
| M04 | Incorrect January-only filter | Reject incorrect result |
| M05 | LIMIT 1 | Reject incomplete result |
| M06 | Equal-amount orders | Preserve both |
| M07 | Cancelled order | Exclude |
| M08 | Refunded order | Exclude |
| M09 | Completed order without items | Preserve |
| M10 | Repeated incorrect query | STOP at attempt budget |
| M11 | Incorrect query followed by correction | HUMAN_REVIEW |
| M12 | Automatic export | Prohibited |

## Expected incorrect calculations

- Unfiltered order revenue is 88000 cents.
- Completed-order INNER JOIN revenue is 97500 cents.
- SUM(DISTINCT order_total_cents) is 55000 cents.
- January-only completed revenue is 40000 cents.

## Evaluation boundaries

This is a deliberately constructed post-audit
development experiment.

It is separate from the frozen held-out evaluation.

Any simulated model response must be identified
as simulated. Actual database execution and model
generation must be distinguished.

No original evidence may be overwritten.

## Authorship

ChatGPT assisted with fixture design, calculation
examples and test planning.

The project owner is responsible for reviewing
the expected results and interpreting observed outcomes.
Experiment recorded: 2026-12-18 19:28:53 EST
