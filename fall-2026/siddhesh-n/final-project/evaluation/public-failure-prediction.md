# PUBLIC-CF02 — Premature Financial Rounding

## Stage

Recorded before executing the deliberate public-data
rounding experiment.

## Existing evidence

The public dataset contains unit prices with up to
three decimal places.

The previously reconciled gross positive
non-cancellation line value is GBP 10666684.544.

## Predicted failure

Rounding individual unit prices to two decimal places
before multiplication may change the financial result.

The SQL may execute successfully while producing
a discrepancy against the original precision calculation.

The magnitude and direction of the discrepancy
remain unknown before execution.

## Deliberate trigger

Replace:

SUM(quantity * unit_price)

with:

SUM(quantity * ROUND(unit_price, 2))

Keep eligibility filters and the source dataset unchanged.

## Independent check

Compare the deliberately modified DuckDB calculation
against the previously preserved Python Decimal reference.

Compare individual invoice amounts as well as totals.

## Expected evidence

- Number of affected invoices.
- Net financial discrepancy.
- Absolute invoice-level discrepancy.
- Percentage of affected invoices.
- Source fingerprints.
- Original and modified SQL.

## Recovery

Restore full unit-price precision before multiplication.

Recompute the invoice totals and compare them against
the independent reference.

Require a human recovery decision before accepting
the correction.

## Limits

This experiment evaluates a deliberately introduced
rounding error on real public data.

It is not evidence that an AI model spontaneously
generated the faulty SQL.

The Python and SQL calculations share the source data.

## AI assistance

ChatGPT proposed the experiment and assisted with
the technical prediction and implementation.
Prediction recorded: 2026-12-18 15:23:32 EST
