# 04 — Execution Plan

## Continuity across assignments

| Assignment | Contribution |
|---|---|
| JS1 | Public board collection and source boundaries |
| JS2 | Collection loops and change detection |
| JS3 | Relevance scoring and evaluation |
| JS4 | Evidence checks and controlled replay |
| JS5 | Approval governance and supervised recovery |

These describe the design lineage. The JS4 scoring
implementation was selected for direct reuse.
Other components were adapted for the JS5 workflow.

## Execution sequence

1. Define the approval policy and failure prediction.
2. Collect public posting metadata.
3. Preserve collection timestamps and fingerprints.
4. Evaluate postings using the existing scorer.
5. Defer missing or changed postings.
6. Select a reproducible sample for independent review.
7. Compare completed human judgments with agent decisions.
8. Construct an evidence-backed proposal.
9. Require explicit human approval.
10. Deliberately modify a synthetic posting.
11. Perform an independent field comparison.
12. Verify rejection of the previous approval.
13. Obtain and record a human recovery decision.
14. Review evidence and determine permitted future use.

## Why this sequence matters

Recording the policy before testing establishes the
intended behavior before the result is known.

Separating scoring from approval prevents a relevance
score from becoming automatic permission.

The independent checker compares source fields directly,
reducing reliance on the fingerprint implementation.

## Stopping conditions

- An incomplete board collection stops baseline evaluation.
- A snapshot fingerprint mismatch stops processing.
- Missing review judgments prevent agreement calculation.
- A changed proposal prevents approval reuse.
- Unsupported claims remain outside supported conclusions.

## Implementation boundary

The workflow consists of separate scripts. Public-board
scoring and the synthetic approval experiment must be
reported separately unless an integrated real-posting
approval run is performed and recorded.

## Supporting documents

- [Approval policy](../APPROVAL.md)
- [Failure prediction](premortem.md)
- [Evaluation implementation](../evaluate.py)
- [Independent checker](../independent_check.py)
- [Evidence graph](evidence.md)
