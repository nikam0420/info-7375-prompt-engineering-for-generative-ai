# CheckedSQL Agent Loop Contract

## Purpose

Convert a supported analytical business question into
a verified SQL result requiring human review.

## Execution budget

- Maximum model attempts: 3
- Maximum SQL executions: 3
- Maximum overall processing time: 60 seconds
- Maximum individual SQL execution time: 10 seconds
- Maximum returned rows: 1000
- Human review occurs outside the processing budget.

## Supported initial scope

Completed-order revenue across all available dates
using the approved synthetic transaction dataset.

Other metrics and date ranges require additional
independent verification support.

## Observe

Read the supported business question, approved schema,
metric definition and previous attempt feedback.

## Decide

Claude may propose a SQL query or request clarification.

The model cannot approve its own output.

## Act

Process generated SQL through the existing permission
engine and restricted DuckDB executor.

## Verify

Recompute completed-order revenue from the original
CSV records using Python.

Reconcile individual order identifiers and amounts.

## Recover

A failed financial reconciliation or incorrect output
shape may trigger a bounded correction attempt.

The next request should include an explanation of
the previous failure without providing the correct
financial answer.

## Mandatory stopping conditions

- Verification successful: HUMAN_REVIEW.
- Ambiguous request: DEFER.
- Unsupported metric: DEFER.
- Prohibited SQL: BLOCK.
- Execution infrastructure failure: STOP.
- Runtime budget exhausted: STOP.
- Attempt budget exhausted: STOP.
- Invalid source data: STOP.
- Invalid model response: STOP.

## Memory

Maintain a structured per-run history containing:

- Run identifier.
- Attempt number.
- Model response fingerprint.
- Proposed SQL.
- Permission decision.
- Execution outcome.
- Verification outcome.
- Recovery feedback.
- Final stopping reason.

Raw model interactions remain private.

## Authority

A successful agent run cannot automatically export
a report.

Human approval must be bound to the specific verified
proposal before export.

## Evaluation boundary

Development testing may use explicitly labeled
synthetic model responses.

Live Claude execution and simulated responses must
be reported separately.

Held-out evaluation cases must remain unused during
implementation tuning.

## Known limitations

A bounded local agent is not a production financial
assurance system.

A verified answer remains dependent on the correctness
of the approved business definition and source data.

## Authorship

ChatGPT assisted with structuring this technical
contract based on previously established project
requirements and owner decisions.
Contract recorded: 2026-12-17 18:43:29 EST
