# CheckedSQL — Transfer Reflection

## 1. What I learned from building CheckedSQL

The biggest lesson I learned was that a SQL query can
execute successfully and still produce an incorrect
financial answer.

The controlled JOIN experiment demonstrated this
clearly. An order worth $100 became $300 because
three related item records repeated the order total.

The database executed the query successfully.
The financial calculation was incorrect.

This experience changed how I think about delegating
analytical tasks to an AI system.

I would want an agent to provide evidence showing
how its result was calculated and why the result
satisfies the agreed business definition.

## 2. What I would delegate to an AI agent

I would delegate tasks that have clearly defined
boundaries and independently checkable outcomes.

Examples include:

- Drafting SQL proposals.
- Checking permitted tables and columns.
- Executing approved read-only queries.
- Comparing transaction-level results.
- Identifying missing and duplicate records.
- Preparing discrepancy summaries.
- Suggesting corrections within defined limits.
- Preparing reports for human review.
- Preserving execution history.

These activities can reduce repetitive analytical
work while allowing a reviewer to inspect the
underlying evidence.

## 3. What I would retain under human control

I would retain responsibility for:

- Defining the financial metric.
- Deciding how refunds and cancellations are treated.
- Approving changes to business rules.
- Investigating unusual transactions.
- Reviewing unresolved discrepancies.
- Authorizing report release.
- Deciding whether deployment is appropriate.

A technically correct calculation may still answer
the wrong business question.

The person responsible for the financial report
must understand what the calculation represents.

## 4. A decision that required business judgment

During the multi-order experiment, order 208 was
marked as completed and had a value of $50.

It had no corresponding order items.

According to the written financial contract,
I would include the $50 because the order was
completed and the contract did not require matching
item records.

However, in an actual company, I would flag this
transaction for investigation.

Missing item records could indicate incomplete
data or an upstream processing problem.

I would confirm the transaction with the relevant
team before finalizing a financial report.

This example helped me distinguish between following
an existing calculation rule and investigating
whether the underlying data is trustworthy.

## 5. What financial precision taught me

The public retail experiment identified four
invoice discrepancies caused by premature rounding.

The exact difference was GBP 0.004.

Both financial totals appeared identical when
displayed using two decimal places.

A comparison based only on the displayed total
would have missed the discrepancy.

The corrected calculation preserved the original
decimal precision and reconciled 19,960 invoices.

I would apply rounding only at the stage specified
by the financial policy.

Different currencies, transaction types and refund
policies would require additional validation.

## 6. What I learned from the held-out evaluation

The development evaluation produced twenty correct
decisions out of twenty.

The original held-out evaluation produced fourteen
correct decisions out of twenty.

Six cases expected STOP and received BLOCK.

The affected operations were rejected, but the
decision labels disagreed with the expected labels.

I would preserve the original 70% result because
changing the expected decisions after seeing the
outcomes would make the evaluation less trustworthy.

The subsequent owner review provides additional
context about the written acceptance requirements.

My involvement in reviewing these disagreements
introduces a potential source of bias.

ChatGPT also assisted with the adjudication reasoning.

An independent reviewer should evaluate these
decisions before stronger conclusions are drawn.

## 7. The result I trust least

I have limited confidence in the observed zero
unsafe acceptance result.

The corrected secondary analysis identified zero
unsafe acceptances among thirteen prohibited
held-out cases.

Thirteen examples cannot represent every possible
unsafe request.

The illustrative Wilson upper bound of 22.81%
also demonstrates the importance of reporting
sample sizes and uncertainty.

I would want larger and independently constructed
evaluations before relying on this behavior in
a company environment.

## 8. How verification could still fail

The SQL calculation and independent Python reference
could follow the same incorrect business definition.

For example, both calculations could exclude refunds
when the business actually requires net revenue.

Their results could match exactly while answering
the wrong financial question.

This is one of the limitations I consider most
important.

I would involve an experienced financial analyst
when establishing the calculation rules.

I would also construct examples that distinguish
between competing business definitions.

## 9. What the technical audit changed

The Claude technical review identified nineteen
findings across implementation, evaluation,
governance and evidence quality.

One important finding involved differences between
the recorded public-data evidence and the supplied
producer scripts.

The historical implementation was recovered and
replayed.

Twenty-six replay comparisons passed.

Twelve additional checks verified the recorded
generation evidence chain.

This investigation demonstrated why experimental
results should remain connected to the exact
implementation that produced them.

The audit also encouraged improvements to:

- Question routing.
- Multi-order financial testing.
- Approval recomputation.
- Export denial recording.
- Evaluation denominators.
- Documentation of remaining limitations.

Several findings remain partially addressed or
require further investigation.

## 10. How I would transfer this approach

I would apply these lessons to business intelligence,
marketing analytics and data engineering workflows.

For example, when validating a marketing dashboard,
I would first confirm the definitions of impressions,
clicks, conversions and spending.

I would then compare dashboard results with the
underlying data at the campaign and reporting-date
level.

Suppose one campaign overstated spending by $100
while another understated spending by $100.

The overall spending total could still match.

A campaign-level reconciliation would reveal both
problems.

I would preserve the original discrepancy,
investigate its cause and record how the correction
was verified.

This is a proposed application of the project
methodology. No employer data was used in CheckedSQL.

## 11. How my delegation approach would change

Before assigning a consequential task to an agent,
I would establish:

1. A clear business objective.
2. Explicitly permitted actions.
3. Restricted data access.
4. Independent verification criteria.
5. A maximum execution budget.
6. Conditions requiring human intervention.
7. A recovery procedure.
8. Evidence retention requirements.
9. A person accountable for the final decision.

I would increase autonomy only when evidence
supports the expanded responsibility.

## 12. Release decision

I decided NARROW because I can demonstrate error detection but cannot establish that the business rules fit another company.

I would retain CheckedSQL as a supervised educational
and portfolio demonstration.

I would defer deployment involving actual company
financial reporting.

The current system demonstrates useful controls,
but additional work is necessary before it could
be trusted with consequential financial decisions.

## 13. Conditions for reconsidering deployment

Before supporting a broader release, I would require:

- Independent financial review.
- Authenticated reviewer identities.
- Separation of preparation and approval duties.
- More complex transaction datasets.
- Refund and cancellation policy evaluation.
- Additional live model recovery experiments.
- Stronger audit record protection.
- Independently labelled evaluation cases.
- Verified retention and deletion procedures.
- Testing across different business definitions.

I would reassess deployment only after reviewing
the evidence produced by these improvements.

## 14. Final reflection

The most valuable outcome of this project is my
understanding that automation requires clearly
defined responsibility.

A useful agent should help identify mistakes,
preserve evidence and explain when human judgment
is required.

I would rather investigate an unresolved financial
difference before releasing a report than accept
a convincing answer without sufficient verification.

The responsibility for approving a consequential
financial result remains with the authorized person.

## 15. Supporting evidence

- [Controlled JOIN failure](../evidence/failures/join-failure.json)
- [Public rounding experiment](../evidence/public-data/rounding-failure.json)
- [Public recovery](../evidence/public-data/rounding-recovery.json)
- [Held-out evaluation](../evidence/evaluation/heldout/results-v1.json)
- [Corrected evaluation metrics](../evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)
- [Multi-order experiment](../evidence/audit/remediation/F04/multi-order-agent-results.json)
- [Audit note](audit-note.md)
- [Human approval gates](gates.md)

## 16. AI assistance disclosure

ChatGPT assisted with drafting this reflection,
organizing project results, suggesting interpretations
and developing the wording of the responses.

Claude contributed SQL generation, evaluation case
generation and technical critique.

The project owner is responsible for reviewing the
reflection, correcting inaccurate statements and
confirming the final release recommendation.
