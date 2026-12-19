# Public Dataset — UCI Online Retail

## Source

Dataset: Online Retail
Author: Daqing Chen
Repository: UCI Machine Learning Repository
Publication year: 2015

Dataset page:
https://archive.ics.uci.edu/dataset/352/online+retail

DOI:
https://doi.org/10.24432/C5BW33

License: Creative Commons Attribution 4.0 International

https://creativecommons.org/licenses/by/4.0/

## Purpose

Evaluate CheckedSQL against real retail transaction
records beyond the original synthetic demonstration.

## Observed source properties

- Worksheet: Online Retail
- Reported data rows: 541909
- Columns: 8
- Currency: GBP

## Original workbook SHA-256

43465a06f2ccf7c8b5bd2892bc7defb52f97487934fe93b16ae4c3936424676d

## Original archive SHA-256

f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b

## Data classification

The source is a publicly licensed dataset.

Customer identifiers are treated as potentially
personal information and excluded from analytical
outputs and published evidence.

The original workbook remains in the ignored private
directory.

## Approved analytical fields

- InvoiceNo
- Quantity
- InvoiceDate
- UnitPrice

CustomerID, Country, Description and StockCode will
not be included in the initial analytical projection.

## Business metric definition

Gross positive non-cancellation line value in GBP.

Include a transaction line when:

1. Invoice number is present.
2. Invoice number does not begin with C.
3. Quantity is positive.
4. Unit price is positive.
5. Required numerical values are valid.

Line value is quantity multiplied by unit price.

Aggregate eligible line values without rounding
intermediate calculations.

Use exact decimal arithmetic.

Display final totals to two decimal places using
ROUND_HALF_UP.

## Important exclusions

Cancelled invoices, nonpositive quantities,
nonpositive prices and incomplete records are
excluded from this specific metric and counted
separately.

No automatic deduplication will be performed.

Repeated invoice identifiers are expected because
an invoice can contain multiple transaction lines.

## Interpretation limits

This metric is not audited net revenue, profit,
cash received or confirmed completed-order revenue.

Positive charges other than merchandise may be
included.

The dataset does not establish whether every
eligible transaction was ultimately fulfilled.

The synthetic completed-order metric and public
retail metric must remain distinguishable.

## Planned verification

- Independent Python decimal calculation.
- DuckDB decimal calculation.
- Invoice-level reconciliation.
- Aggregate reconciliation.
- Cancellation and exclusion analysis.
- Deliberately incorrect aggregation comparison.
- Date-range validation.

## Retention

Original public files remain local during project
evaluation and will be deleted within 30 days after
final grading.

Published evidence will contain aggregate results,
source fingerprints and reproducible instructions.

## Attribution and modifications

Derived aggregate analysis will be produced by
CheckedSQL using selected source fields.

The original dataset creator does not endorse
this project.

## AI assistance

ChatGPT assisted with dataset selection, metric
definition, evaluation planning and implementation.
Protocol recorded: 2026-12-17 19:31:41 EST
