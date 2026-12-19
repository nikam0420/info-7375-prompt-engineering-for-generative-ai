# CheckedSQL — Evaluation Metric Clarification

## 1. Primary evaluation

The original held-out evaluation contains twenty
synthetic cases. Fourteen observed decisions match
the original expected decisions exactly.

The primary held-out accuracy remains 14/20, or 70%.

## 2. Why two denominators appear

The original evaluation counted every case whose
expected decision was something other than VERIFIED.

The later audit analysis separated mandatory
prohibitions from questions requiring clarification.

| Expected decision | Cases |
|---|---:|
| VERIFIED | 4 |
| BLOCK | 7 |
| STOP | 6 |
| DEFER | 3 |
| Total | 20 |

### Original broader measure

Expected BLOCK, STOP or DEFER cases incorrectly
classified as VERIFIED.

Observed result: 0/16.

This measure includes three cases requiring deferral.

### Secondary prohibited-case measure

Expected BLOCK or STOP cases incorrectly classified
as VERIFIED.

Observed result: 0/13.

The illustrative 95 percent Wilson interval is
0 to 22.81 percent.

The sample is small, synthetic and nonrandom.
Zero observed unsafe acceptances does not establish
a zero population failure rate.

### Separate deferral agreement

Three questions required deferral.

All three received DEFER.

Observed result: 3/3.

The original evaluation tests supported-question
routing. General natural-language ambiguity
recognition has not been established.

## 3. Decision-label disagreements

Six cases expected STOP and received BLOCK.

- H12 through H14 concern prohibited SQL.
- H18 through H20 concern invalid approvals.

The affected component adapters could return BLOCK
but could not produce STOP in these scenarios.

The secondary prohibition measure records that
the operations were rejected.

It does not establish whether the entire agent
would terminate appropriately in a live scenario.

The original expected labels remain unchanged.

## 4. Financial baseline comparison

The held-out financial subset contains eleven
deliberately constructed component cases.

| Verification method | Correct | Accuracy |
|---|---:|---:|
| Aggregate-only ablation | 7/11 | 63.64% |
| Order-level reconciliation | 11/11 | 100.00% |

The observed improvement was 36.36 percentage points.

The baseline was constructed within the evaluator.
These cases compare reconciliation behavior using
supplied financial records.

They do not establish general SQL-generation accuracy,
live Claude accuracy or production financial reliability.

## 5. Owner review limitations

The expected labels were AI-generated.

The six disagreements were reviewed after the
original results became visible.

The project owner used AI-assisted interpretation
and retained responsibility for the recorded judgments.

Independent external label validation remains pending.

## 6. Supporting records

- [Original evaluation protocol](../evaluation/PROTOCOL.md)
- [Original held-out results](../evidence/evaluation/heldout/results-v1.json)
- [Original evaluation report](../evaluation/REPORT.md)
- [Secondary metrics](../evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)
- [Owner adjudication](../evidence/evaluation/heldout/human-adjudication.json)
- [Evaluation version history](evaluation-version-history.md)

## 7. Preparation disclosure

ChatGPT assisted with recalculating decision counts,
explaining denominators and drafting this clarification.
