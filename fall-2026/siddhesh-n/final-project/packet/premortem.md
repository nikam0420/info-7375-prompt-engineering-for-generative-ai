# 06 — Premortem: CheckedSQL

## 1. Prediction status

Stage: Before agent implementation and evaluation.

Original owner reasoning commit: 111853bc

[Original project reasoning](../docs/owner-reasoning.md)

## 2. Predicted failure

A generated SQL query may execute successfully but
overstate revenue because of a one-to-many JOIN.

If an order worth $100 contains three items, joining
the orders table with the order_items table produces
three rows containing the same order total.

Summing the repeated order total produces $300,
although the actual revenue is $100.

## 3. Why this failure matters

An incorrect revenue figure could influence marketing
budgets, inventory decisions and financial reporting.

Successful SQL execution alone cannot establish
business correctness.

## 4. Deliberate trigger

The controlled experiment will use a clearly labeled
synthetic dataset containing one completed order
worth $100 and three associated order items.

A deliberately incorrect query will join the tables
and aggregate the repeated order total.

The experiment will preserve the faulty query and
its actual execution output.

## 5. Predicted numerical outcome

| Measurement | Expected value |
|---|---:|
| Original orders | 1 |
| Associated items | 3 |
| Correct revenue | $100 |
| Incorrect revenue | $300 |
| Absolute difference | $200 |
| Percentage overstatement | 200% |

These are predictions. No execution result is
claimed in this document.

## 6. Independent verification

A separate Python verifier will calculate revenue
directly from the original orders data.

The verifier will:

- Avoid executing the generated SQL.
- Avoid using the joined result as its reference.
- Check order identifiers for uniqueness.
- Apply the documented revenue definition.
- Calculate monetary amounts using exact arithmetic.
- Compare the reference value with the SQL output.

A manual calculation will provide an additional
check for this small controlled example.

## 7. Required system response

When the values disagree, the agent must:

1. Mark verification as failed.
2. Block report approval and export.
3. Preserve the incorrect query and result.
4. Record the discrepancy.
5. Attempt correction within its configured budget.
6. Stop if verification continues to fail.

## 8. Recovery procedure

The corrected query must aggregate revenue at
the order level without duplicating order totals.

The independent verifier must run again.

A corrected report requires a fresh human decision.
Previous approval must never automatically transfer
to a changed report.

## 9. Additional negative controls

The evaluation will include:

- Two different orders with identical monetary values.
- An order containing a single item.
- Cancelled and refunded orders.
- An order with no associated items.
- Duplicate order identifiers.
- Missing monetary values.

These cases will help distinguish a genuine
correction from a solution that only fixes the
original example.

In particular, SUM(DISTINCT order_total) is not a
general solution because different orders may have
the same monetary value.

## 10. Evidence to preserve

- Original input data and fingerprints.
- Faulty SQL query.
- Raw execution output.
- Independent reference calculation.
- Verification failure.
- Corrected SQL query.
- Recovery verification.
- Human review decision.
- Execution timestamps and relevant commits.

## 11. Limits

This controlled experiment tests a specific
aggregation failure.

Successful detection does not establish that
every generated SQL query is correct.

The independent verifier may also contain errors,
and an incorrect business definition may cause
multiple implementations to agree on a wrong answer.

## 12. Authorship

The failure scenario originates from the project
owner's recorded reasoning in commit 111853bc.

ChatGPT assisted with structuring this document,
expanding the verification procedure and suggesting
additional negative controls.
Prediction recorded: 2026-12-17 16:28:06 EST
