# F01 — Public Evidence Provenance Investigation

## 1. Original finding

The Claude technical review identified discrepancies
between two public-data evidence records and the
implementation versions supplied for review.

## 2. Classification

Genuine evidence provenance and reproducibility defect.

The supplied implementation versions differed from
the historical versions that generated the records.

## 3. Root cause

The original DuckDB verification implementation was
committed at 36896a33.

Verification evidence was subsequently generated.

The implementation was revised at eb38427c after
the original evidence had been recorded.

Similarly, the original public Claude generation
implementation was committed at 220feddb and later
revised at 527eccb3.

The recorded evidence retained references to the
original execution commits.

## 4. DuckDB historical replay

The original implementation was retrieved from Git
and executed in an isolated historical checkout.

The replay reused the fingerprint-verified local
CSV projection and independent reference calculation.

| Measurement | Original | Replay |
|---|---:|---:|
| Financial value GBP | 10666684.544 | 10666684.544 |
| Eligible invoices | 19960 | 19960 |
| Verification successful | Yes | Yes |

All 26 comparison checks passed.

Execution timestamps and durations were excluded
from equality requirements.

## 5. Claude generation provenance

The historical generation implementation was
retrieved from Git history.

The original prompt, stored response, generated SQL
and subsequent execution evidence were compared.

All 12 evidence consistency checks passed.

No additional model generation was performed.

## 6. Corrective actions

- Preserved both historical producer scripts.
- Preserved the original evidence without overwriting it.
- Performed an isolated historical DuckDB replay.
- Verified the original Claude response fingerprint.
- Verified generated and executed SQL consistency.
- Documented remaining reproducibility limitations.

## 7. Remaining limitations

The replay reused existing prepared data and the
current local Python environment.

The original Excel workbook was not reprocessed
during this historical replay.

The revised DuckDB verification script has not been
validated by this particular replay.

The original Claude response was verified locally.
Identical regeneration of model output is not guaranteed.

The original generation script recorded zero
transaction rows as a fixed metadata value.
That field alone cannot prove prompt contents.

Historical scripts are preserved for inspection.
They are not the current operational entry points.

## 8. Supporting evidence

- [Original DuckDB implementation](verify_public_sql_original.py)
- [Historical replay comparison](replay-comparison.json)
- [Replayed verification](replayed-verification.json)
- [Original Claude generation implementation](generate_public_sql_original.py)
- [Generation provenance](generation-provenance.json)
- [Original DuckDB evidence](../../../public-data/duckdb-verification.json)
- [Original generation evidence](../../../public-data/claude-generation-v1.json)
- [Original model execution](../../../public-data/claude-execution-v1.json)
- [Replay implementation](../../../../scripts/replay_f01.py)
- [Original reviewer findings](../../claude-review-original.md)

## 9. Technical disposition

The historical discrepancies have been explained
and the original DuckDB financial results reproduced.

The original finding remains part of the audit history.

Future evidence producers should capture their
implementation fingerprints alongside execution
commits and environment metadata.

## 10. AI assistance

ChatGPT assisted with investigation planning,
verification scripts and documentation.

The project owner executed the commands and
inspected the observed results.
