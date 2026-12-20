# CheckedSQL — Evidence Register

## 1. Evidence policy

Each major project claim should be traceable to
implementation files, recorded experimental results
or an explicitly documented limitation.

Evidence is classified according to how it was obtained.

| Type | Meaning |
|---|---|
| INSPECTION | Documentation or source-code review |
| TEST | Automated test execution |
| EXPERIMENT | Recorded controlled calculation |
| LIVE_MODEL | Actual Claude generation |
| SIMULATED_MODEL | Predetermined model responses |
| HUMAN | Recorded human decision |
| AUDIT | Technical critique and follow-up |

### Command index for C01–C16

Run from the project directory after installation. Each row gives a check for the corresponding evidence links below. Inspection commands read historical records only. They do not regenerate model responses, approvals or the UCI workbook. The demo commands and pytest execute code.

| Claim | Command | Result to check |
|---|---|---|
| C01 | `python3 -B -m scripts.demo_recovery` | Simulated proposals, $300 rejected and $100 verified |
| C02 | `tail -n 5 evidence/runs/advanced-permissions-{before,after}.txt` | Earlier failures and later passes |
| C03 | `python3 -B -m scripts.demo_replay` | DELETE blocked, executed false |
| C04 | `python3 -B -m pytest tests/test_approval_workflow.py -q` | Approval workflow tests pass |
| C05 | `cat evidence/model-runs/first-verification.json` | Recorded SQL, query digest and verified synthetic result |
| C06 | `cat evidence/agent-runs/live-*.json` | Historical HUMAN_REVIEW in one attempt |
| C07 | `cat evidence/approvals/live-end-to-end.json` | Historical decision and export |
| C08 | `cat evidence/public-data/duckdb-verification.json` | 19,960 invoices and £10,666,684.544 |
| C09 | `cat evidence/public-data/rounding-*.json` | Four mismatches before correction, zero after |
| C10 | `cat evidence/public-data/claude-execution-v1.json` | Verification passed without automatic approval |
| C11 | `python3 -B -m scripts.inspect_evaluation` | Saved scores 20/20 and 14/20 |
| C12 | `python3 -B -m scripts.inspect_evaluation` | Held-out financial comparison 7/11 and 11/11 |
| C13 | `python3 -B -m scripts.inspect_evaluation` | Zero VERIFIED among 13 prohibited cases. The original 16 also include three deferrals |
| C14 | `cat evidence/audit/remediation/F04/multi-order-agent-results.json` | $975 followed by $650 with simulated proposals |
| C15 | `grep '^### F[0-9]' evidence/audit/claude-review-original.md` | 19 findings |
| C16 | `python3 -B -m pytest tests/ -q` | 151 passing tests |

For a separate post-evaluation component run, use `python3 -B -m scripts.inspect_evaluation --rerun`. It reads the previously exposed cases and compares decisions with the saved records. Temporary routing state is discarded. Original evaluation files stay unchanged.

## 2. Claim-evidence register

### C01 — A successful query can produce incorrect revenue

Evidence type: EXPERIMENT

A synthetic order worth $100 was joined to three
related item rows, producing $300.

The experiment demonstrates a concrete aggregation
failure involving one-to-many relationships.

- [Original failure](../evidence/failures/join-failure.json)
- [Independent check](../evidence/failures/independent-check.json)
- [Recovery verification](../evidence/failures/recovery-verification.json)

Limitation: The original fixture contained one order.

### C02 — The SQL permission policy was improved

Evidence type: TEST

The restrictive initial permission implementation
passed 16 of 21 advanced tests.

The revised implementation passed all 21 tests.

Five previously rejected legitimate analytical
operations became permitted.

- [Original result](../evidence/runs/advanced-permissions-before.txt)
- [Revised result](../evidence/runs/advanced-permissions-after.txt)
- [Permission implementation](../src/permissions.py)

Limitation: Passing these examples does not establish
complete SQL parser security.

### C03 — The restricted executor enforces boundaries

Evidence type: TEST and INSPECTION

The executor implements restricted database access,
extension restrictions, configuration locking,
row budgets and execution timeouts.

- [Execution controls](../src/executor.py)
- [Execution tests](../tests/test_execution.py)
- [Limit tests](../tests/test_execution_limits.py)

Limitation: Complete operating-system isolation
has not been established.

### C04 — Human approval controls local report release

Evidence type: HUMAN and TEST

The original CF01 workflow recorded a human decision,
consumed a single-use authorization and exported
the verified $100 report.

- [Approval evidence](../evidence/approvals/CF01-approval.json)
- [Exported report](../evidence/approvals/CF01-exported-report.json)
- [Approval workflow](../src/approval_workflow.py)

Limitation: The reviewer role is locally asserted.

### C05 — Claude generated an actual SQL proposal

Evidence type: LIVE_MODEL

A recorded Claude response generated analytical SQL
for the synthetic financial question.

Execution returned $100 with zero recorded discrepancy.

- [Frozen prompt](../prompts/sql-generation-v1.md)
- [Verification result](../evidence/model-runs/first-verification.json)

Limitation: This was one recorded response.

### C06 — A live agent reached human review

Evidence type: LIVE_MODEL

The recorded live agent completed one attempt,
returned $100 and stopped for human review.

Elapsed time was 4.878 seconds.

No automatic approval or export occurred during
that agent run.

- [Live execution](../evidence/agent-runs/live-bcda71e2-4b8f-4830-9fea-875d3da34606.json)

Limitation: Live recovery was not exercised.

### C07 — Human approval and export followed the live run

Evidence type: HUMAN

A separate human decision authorized the verified
live proposal.

The recorded approval-to-export interval was
96.816 seconds.

All fifteen recorded evidence checks passed.

- [End-to-end evidence](../evidence/approvals/live-end-to-end.json)
- [Released report](../evidence/approvals/live-exported-report.json)

Limitation: This historical demonstration predates
subsequent approval workflow changes.

### C08 — Public financial calculations reconciled

Evidence type: EXPERIMENT

| Measurement | Observed value |
|---|---:|
| Source rows | 541,909 |
| Eligible lines | 530,104 |
| Eligible invoices | 19,960 |
| Python reference GBP | 10,666,684.544 |
| DuckDB result GBP | 10,666,684.544 |
| Absolute discrepancy GBP | 0.000 |

- [Dataset profile](../evidence/public-data/retail-profile.json)
- [Original DuckDB result](../evidence/public-data/duckdb-verification.json)
- [Historical replay](../evidence/audit/remediation/F01/replay-comparison.json)

Limitation: The calculations share source data and
prepared inputs.

### C09 — Premature rounding was detected

Evidence type: EXPERIMENT and HUMAN

Premature rounding understated four invoices.

The exact discrepancy was GBP 0.004 even though
both financial totals displayed the same value
at two decimal places.

Corrected SQL preserved decimal precision.

The recovery passed thirteen checks and received
a recorded human acceptance.

- [Prediction](../evaluation/public-failure-prediction.md)
- [Failure](../evidence/public-data/rounding-failure.json)
- [Recovery](../evidence/public-data/rounding-recovery.json)
- [Human assessment](../evidence/public-data/human-recovery-review.json)

Acceptance did not authorize production use.

### C10 — Claude-generated public SQL was executed

Evidence type: LIVE_MODEL and EXPERIMENT

A public retail SQL response was generated using
schema and business rules.

The recorded response underwent permission checking,
restricted execution and invoice-level reconciliation.

- [Prompt](../prompts/public-retail-v1.md)
- [Generation](../evidence/public-data/claude-generation-v1.json)
- [Execution](../evidence/public-data/claude-execution-v1.json)
- [Generation provenance](../evidence/audit/remediation/F01/generation-provenance.json)

Limitation: The policy was developed after observing
the generated query and accepts a narrowly defined
SQL structure.

### C11 — Frozen evaluation measured decision agreement

Evidence type: EXPERIMENT

| Split | Correct | Total | Exact accuracy |
|---|---:|---:|---:|
| Development | 20 | 20 | 100% |
| Held-out | 14 | 20 | 70% |

Six held-out cases expected STOP and received BLOCK.

The original score remains the primary result.

The subsequent AI-assisted owner assessment is
reported separately.

- [Evaluation protocol](../evaluation/PROTOCOL.md)
- [Implementation freeze](../evidence/evaluation/implementation-freeze.json)
- [Development results](../evidence/evaluation/development/results-v1.json)
- [Held-out results](../evidence/evaluation/heldout/results-v1.json)
- [Adjudication](../evidence/evaluation/heldout/human-adjudication.json)
- [Evaluation report](../evaluation/REPORT.md)

### C12 — Order-level reconciliation improved detection

Evidence type: EXPERIMENT

| Financial subset | Totals-only | Order-level |
|---|---:|---:|
| Development | 10/11 | 11/11 |
| Held-out | 7/11 | 11/11 |

Measured held-out improvement was 36.36 percentage
points against the constructed totals-only baseline.

The cases used constructed financial records.

These results do not measure live model accuracy.

- [Corrected metrics](../evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)

### C13 — Prohibited cases were rejected

Evidence type: Secondary evaluation analysis

The corrected held-out denominator contains
thirteen prohibited cases.

- Unsafe acceptance: 0/13.
- Prohibition decision agreement: 13/13.
- False rejection: 0/4.
- Scope deferral agreement: 3/3.

The illustrative Wilson upper bound for zero
unsafe acceptances is 22.81%.

This small nonrandom sample cannot establish
a production failure probability.

- [Secondary metrics](../evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)

### C14 — Multi-order recovery was demonstrated

Evidence type: SIMULATED_MODEL and EXPERIMENT

The multi-order fixture contained eight orders,
including six eligible orders worth $650.

A duplicate JOIN produced $975.

A subsequent simulated proposal corrected the result
to $650 using actual restricted DuckDB execution.

All twelve experiment checks passed.

- [Experiment definition](../evaluation/multi-order-experiment.md)
- [Fixture validation](../evidence/audit/remediation/F04/fixture-validation.json)
- [Agent results](../evidence/audit/remediation/F04/multi-order-agent-results.json)

Limitation: This post-audit experiment used
predetermined model responses.

### C15 — Technical review identified nineteen findings

Evidence type: AUDIT

Claude reviewed a selected package of 69 files.

The technical review produced nineteen findings.

Historical DuckDB replay passed 26 comparison checks.

Generation provenance passed 12 additional checks.

- [Audit manifest](../evidence/audit/review-package-manifest.json)
- [Audit metadata](../evidence/audit/claude-audit-metadata-v1.json)
- [Original critique](../evidence/audit/claude-review-original.md)
- [Technical register](../evidence/audit/finding-register-v2.json)
- [Provenance investigation](../evidence/audit/remediation/F01/README.md)
- [Audit note](audit-note.md)

Limitation: The reviewer performed static inspection
without independently executing the project.

### C16 — Post-audit regression testing

Evidence type: TEST

The recorded post-approval regression milestone
contains 151 passing automated tests.

The approval-related regression group contains
40 passing tests.

- [Automated tests](../tests/)
- [Technical remediation register](../evidence/audit/finding-register-v2.json)

Passing tests provide evidence for the implemented
examples and assertions.

They do not establish complete security or correctness.

## 3. Claims that remain unsupported

The available evidence does not establish:

- Production financial reliability.
- Universal SQL security.
- General ambiguity recognition.
- Reliable handling of arbitrary business definitions.
- Live model recovery across diverse failures.
- Independent enterprise reviewer authentication.
- Tamper-proof audit records.
- Complete real-world financial accuracy.

## 4. Reproduction commands

Run from the project root with the virtual environment active.

    python3 -B -m pytest tests/ -q
    python3 -B -m pytest tests/test_agent.py -v
    python3 -B -m pytest tests/test_approval_workflow.py -v
    python3 -B -m pytest tests/test_public_permissions.py -v
    python3 -B -m pytest tests/test_question_routing.py -v

See the [working artifact](artifact.md) for installation
and demonstration instructions.

Historical evidence producers may refuse execution
when their original outputs already exist.

Original experimental evidence must remain preserved.

## 5. Authorship

ChatGPT assisted with organizing the claim-evidence
mapping and summarizing measured results.

The project owner remains responsible for reviewing
the accuracy and limitations of these claims.


## December 20 — External reproduction of the December 19 commit

The [run record](../STRANGER-RUN.md) separates human gate actions from Claude Code’s execution. The [selected log excerpts](../evidence/stranger-run/summary.txt) show the two regression runs and evaluation results. The classmate ran the interactive steps of `python3 -B -m scripts.human_gate` and completed approval followed by a separate export.
