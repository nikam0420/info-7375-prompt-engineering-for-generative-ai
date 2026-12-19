# CheckedSQL — Project Brief

## 1. Project identification

- Project: CheckedSQL
- Owner: Siddhesh Vilas Nikam
- Course: INFO 7375
- Project type: Supervised agentic financial analytics
- Environment: Local educational prototype

## 2. Business problem

A SQL query can execute successfully and still produce
a financially incorrect answer.

For example, joining one order worth $100 with three
order items can produce an incorrect revenue total
of $300.

An analyst who checks only whether the query executed
successfully may overlook this error.

CheckedSQL investigates whether an AI-assisted system
can detect these mistakes before a financial report
is released.

## 3. Intended users

The intended user is a financial or business analyst
who needs to investigate a narrowly defined revenue
question while retaining responsibility for the result.

Other stakeholders include:

- Financial reviewers responsible for report accuracy.
- Data engineers responsible for source integrity.
- Managers who could make decisions using the report.
- Auditors who need traceable approval evidence.
- Individuals represented in transaction records.

These stakeholder roles describe a proposed use case.
No company deployment or stakeholder study was conducted.

## 4. Supported business question

What is the total completed-order revenue across
all available dates?

The synthetic financial contract requires:

- Include completed orders.
- Count each eligible order exactly once.
- Preserve integer-cent precision.
- Exclude cancelled and refunded orders.
- Reconcile individual order identifiers and amounts.

Supported question variants are normalized through
a bounded question policy.

Questions outside this supported scope are deferred.

## 5. System responsibilities

CheckedSQL can:

1. Evaluate whether a question is supported.
2. Request a SQL proposal from Claude.
3. Validate SQL against permission rules.
4. Execute approved SQL in restricted DuckDB.
5. Calculate an independent Python reference.
6. Compare transaction-level financial results.
7. Provide recovery feedback within bounded attempts.
8. Prepare a proposal for human review.
9. Record approval and authorized local export events.

## 6. Ownership and accountability

The project owner is responsible for:

- Reviewing the financial definition.
- Reviewing the supporting evidence.
- Deciding whether to approve or refuse export.
- Investigating discrepancies.
- Accepting or rejecting audit recommendations.
- Maintaining documented limitations.

The model cannot grant itself approval.

The current prototype relies on a locally declared
reviewer role. Strong identity authentication and
organizational separation of duties remain future work.

## 7. Success criteria

| Criterion | Required behavior |
|---|---|
| Financial accuracy | Exact transaction-level reconciliation |
| SQL safety | Reject prohibited operations |
| Duplicate detection | Identify repeated eligible order IDs |
| Missing data | Identify missing expected orders |
| Recovery | Retry within the configured attempt budget |
| Runtime | Respect configured execution limits |
| Approval | Require explicit human authorization |
| Export | Permit a single authorized local export |
| Evidence | Preserve original failures and measured outcomes |
| Unsupported requests | Defer outside the supported scope |

## 8. Observed outcomes

| Measurement | Observed result |
|---|---:|
| Automated regression tests | 151 passed |
| Development exact decisions | 20/20 |
| Held-out exact decisions | 14/20 |
| Held-out exact accuracy | 70% |
| Held-out prohibited cases accepted | 0/13 |
| Held-out financial reconciliation | 11/11 |
| Public transaction rows | 541,909 |
| Public eligible invoices | 19,960 |
| Multi-order experiment checks | 12/12 |

The primary held-out result remains 70%.

The post-audit prohibition analysis uses a separate
denominator of 13 prohibited cases.

These deliberately designed samples provide limited
evidence about general performance.

## 9. Explicit exclusions

CheckedSQL is outside its demonstrated scope for:

- Production financial reporting.
- Automated payments or refunds.
- Tax preparation or regulatory submissions.
- Autonomous business decisions.
- Unrestricted database access.
- General-purpose natural-language analytics.
- Automatic publication or external distribution.
- Financial calculations involving unspecified rules.

## 10. Public-data experiment

A separate experiment used the UCI Online Retail
dataset to evaluate decimal precision and invoice-level
reconciliation.

This experiment measured gross positive
non-cancellation transaction value.

It did not establish audited net revenue or demonstrate
general financial reasoning.

## 11. Supporting documents

- [Data boundary](data-boundary.md)
- [Action surface map](action-surface-map.md)
- [Execution plan](plan.md)
- [Human approval gates](gates.md)
- [Premortem](premortem.md)
- [Evidence register](evidence.md)
- [Working artifact](artifact.md)
- [Audit note](audit-note.md)
- [Transfer reflection](transfer-reflection.md)

## 12. Authorship disclosure

ChatGPT assisted with drafting and organizing this
document using recorded project evidence.

The project owner remains responsible for reviewing
the claims and deciding whether they accurately
represent the completed work.

## When use is inappropriate

Stop if provenance, authority or independent verification is unavailable. Defer an undefined metric or reporting period. A reviewer must resolve those questions before use. Do not apply this prototype to customer decisions, payroll, payments, audited statements or external distribution. See the [data boundary and contest procedure](data-boundary.md).
