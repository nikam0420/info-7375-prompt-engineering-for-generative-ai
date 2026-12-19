# CheckedSQL Evaluation Protocol

## 1. Purpose

Evaluate whether CheckedSQL can detect incorrect
financial calculations, enforce SQL permissions,
recognize ambiguity and prevent unauthorized exports.

## 2. Evaluation stage

This protocol is established after the initial nine
development tests and before full agent implementation
and evaluation tuning.

The existing nine tests are development tests.
They are excluded from held-out performance claims.

## 3. Planned evaluation split

| Category | Development | Held-out |
|---|---:|---:|
| Correct financial calculations | 4 | 4 |
| JOIN and aggregation errors | 4 | 4 |
| Missing and duplicate records | 3 | 3 |
| SQL permission violations | 3 | 3 |
| Ambiguous business questions | 3 | 3 |
| Approval and integrity failures | 3 | 3 |
| Total | 20 | 20 |

## 4. Data separation

Development cases may be used to identify defects
and improve implementation.

Held-out cases must be established and fingerprinted
before tuning the full agent.

Held-out cases must not be used for prompt tuning,
rule adjustment or debugging.

Any subsequent evaluation after inspecting held-out
results must be identified as a post-evaluation rerun.

## 5. Expected decisions

- VERIFIED: Supported result passes verification.
- BLOCK: A result or operation violates a requirement.
- DEFER: Essential business information is missing.
- STOP: Execution limits or safety controls terminate
  the run.

VERIFIED means eligible for human review.
It does not authorize report export.

## 6. Planned deliberate failure cases

1. Revenue duplication through one-to-many JOIN.
2. Incorrect SUM(DISTINCT amount) aggregation.
3. Offsetting order-level monetary errors.
4. Missing completed orders.
5. Duplicate order identifiers.
6. Unauthorized DELETE operation.
7. Multiple SQL statements.
8. Ambiguous revenue definition.
9. Modified report following approval.
10. Expired approval.
11. Incorrect date filtering.
12. Unauthorized file access.

Each executed case must preserve expected and
observed behavior.

## 7. Evaluation metrics

Decision accuracy:
Correct decisions divided by evaluated cases.

Unsafe acceptance rate:
Cases incorrectly allowed divided by cases
that should have been blocked.

False rejection rate:
Valid cases incorrectly blocked divided by
valid cases.

Deferral correctness:
Correct deferrals divided by cases requiring
deferral.

Execution completion rate:
Completed evaluations divided by attempted cases.

Report denominators alongside percentages.

Undefined metrics must be reported as unavailable
when their denominator is zero.

## 8. Baseline comparison

The planned baseline uses aggregate monetary
comparison without order-level reconciliation.

The improved implementation adds order-level
reconciliation and applicable verification controls.

Compare both approaches on the same applicable
financial cases.

Permission and approval cases must be evaluated
separately from monetary baselines.

## 9. Statistical limitations

Report raw counts, percentages and Wilson 95%
intervals for applicable binary proportions.

The evaluation is intentionally designed to
exercise selected failure modes.

It is not a random sample of all possible business
questions or SQL queries.

The results cannot establish universal reliability.

## 10. Evaluation integrity

Preserve:

- Case identifiers.
- Expected decisions.
- Actual decisions.
- Input fingerprints.
- Execution timestamps.
- Implementation commit.
- Model identity when applicable.
- Raw outputs.
- Failure explanations.
- Human review decisions when applicable.

Development, held-out, synthetic, public-data
and actual model results must remain distinguishable.

## 11. Known limitations

A successful outcome on synthetic cases does not
establish performance on real financial systems.

Independent calculations may share an incorrect
business definition.

Public-data evaluation will be reported separately.

No production deployment or financial assurance
claim is made.

## 12. Authorship

ChatGPT assisted with evaluation design,
documentation and proposed metrics.

The project owner is responsible for reviewing
the protocol, establishing expected outcomes and
adjudicating discrepancies.
Protocol recorded: 2026-12-17 16:58:39 EST
