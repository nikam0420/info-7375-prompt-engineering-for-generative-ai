# 09 — Independent Audit and Gap Account

## 1. Audit scope

CheckedSQL is a supervised educational prototype
for verifying financial SQL calculations.

The audit examined the agent loop, SQL permissions,
financial reconciliation, approval controls, evaluation
methodology, evidence integrity and governance.

Claude conducted a static technical review of a selected
package. It did not independently execute the project.

The five pre-audit predictions were excluded from the
review package. Evaluation results were visible.

## 2. Review provenance

| Record | Observed value |
|---|---|
| Review tool | 2.1.308 (Claude Code) |
| Files supplied | 69 |
| Review started | 2026-12-18T23:56:51.404225+00:00 |
| Review finished | 2026-12-19T00:03:42.211715+00:00 |
| Elapsed seconds | 410.807 |
| Response bytes | 31077 |
| Exit status | 0 |
| Findings identified | 19 |
| Pre-audit predictions supplied to reviewer | No |
| Independent execution by reviewer | No |

### Original review materials

- [Pre-audit predictions](../evidence/audit/pre-audit-predictions.md)
- [Reviewer prompt](../prompts/independent-audit-v1.md)
- [Review package manifest](../evidence/audit/review-package-manifest.json)
- [Original Claude response](../evidence/audit/claude-review-original.md)
- [Execution metadata](../evidence/audit/claude-audit-metadata-v1.json)
- [Original finding register](../evidence/audit/finding-register-v1.json)
- [Technical follow-up register](../evidence/audit/finding-register-v2.json)
- [Owner adjudication](../evidence/audit/owner-adjudication.json)

## 3. Chronology

| Event | Commit |
|---|---|
| Original project reasoning | `111853bc` |
| Controlled failure prediction | `0fd5704e` |
| Approval contract | `1d9b4727` |
| Evaluation protocol | `a574b03e` |
| Held-out dataset frozen | `d7f132fc` |
| Implementation freeze | `9ae8c80e` |
| Original held-out results | `0771d247` |
| Pre-audit predictions | `50facf1f` |
| Reviewer prompt and packaging | `a3cbe89e` |
| Audit execution script | `efdfbcd1` |
| Original critique preserved | `b3b04c0a` |
| Historical replay evidence | `0aa82b56` |
| Question routing corrections | `6995da82` |
| Multi-order experiment | `4915c835` |
| Approval remediation | `fce217d4` |
| Technical finding register | `801dcc17` |

The commit sequence distinguishes initial predictions,
observed results, external model critique and corrections.
Commit history alone cannot establish independent authorship.

## 4. Predictions compared with actual findings

Five predictions were recorded before requesting the
formal critique. The following mapping was made after
the reviewer response became available.

| Prediction | Anticipated concern | Related findings |
|---|---|---|
| P01 | Dependence on predefined business rules | F02, F05, F16 |
| P02 | Limited confidence in unsafe acceptance results | F04, F13 |
| P03 | Shared business-definition errors | F12 |
| P04 | Evaluation validity and reviewer bias | F03, F08, F14 |
| P05 | Production readiness | F06, F07, F09, F10, F11, F15, F18, F19 |
| NONE | Not anticipated in the original predictions | F01, F17 |

Prediction matching is retrospective and AI-assisted.
A finding mapped to a broad prediction does not establish
that its precise mechanism was anticipated.

### Evidence correction after the original adjudication

This editorial cross-check preserves the [19 original judgments](../evidence/audit/owner-adjudication.json). The [technical register](../evidence/audit/finding-register-v2.json) predates them. Its pending fields describe that earlier snapshot. The [review manifest](../evidence/audit/review-package-manifest.json) limits what the reviewer could see.

**F09 has two claims.** Live model recovery remains unobserved. The broad claim that no recovery received human review is incorrect across the full project. The [CF01 decision](../evidence/failures/human-recovery-review.json) on December 17 and [rounding decision](../evidence/public-data/human-recovery-review.json) on December 18 both record ACCEPT before the critique. Their reviewed hashes match the [CF01 correction](../evidence/failures/recovery-verification.json) and [rounding correction](../evidence/public-data/rounding-recovery.json). The earlier pending fields describe the moment of calculation. Neither acceptance establishes live model recovery, approval of the later multi-order report or production authority.

**F10 concerns coverage and reviewer access.** The reviewer accurately described missing pytest output in the supplied package. A [115-test log](../evidence/runs/full-suite-115.txt) existed before the review. The [later clone run](../docs/fresh-clone/fresh-clone-tests.txt) shows 151 passing tests. Neither count establishes coverage of every G01–G27 scenario. The original coverage concern stands.

The following tables preserve the original classifications and wording. The project owner subsequently supplied revised judgments for F09 and F10. Sections 14–15 record the final classifications and supporting reasoning.

## 5. Original finding adjudication summary

> Historical record. The original review classified all 19 findings as genuine. The final owner disposition is 17 genuine and two partly false positive findings. See Sections 14–15.

| Classification | Count |
|---|---:|
| Genuine | 19 |
| False Positive | 0 |
| Unresolved | 0 |
| Total | 19 |

### Owner dispositions

| Disposition | Count |
|---|---:|
| Accepted limitation | 8 |
| Corrected and checked | 4 |
| Partially corrected | 7 |

### Technical remediation status

| Status | Count |
|---|---:|
| Documentation Required | 3 |
| Documentation Updated | 1 |
| Partially Remediated | 7 |
| Remediated With Limitations | 4 |
| Review Required | 4 |

A genuine finding can remain genuine after correction.
The classification refers to the implementation reviewed
by Claude. Technical status describes subsequent work.

## 6. Finding-by-finding decisions

| ID | Finding | Judgment | Prediction | Disposition |
|---|---|---|---|---|
| F01 | Public-data evidence does not match supplied producer scripts | GENUINE | NONE | Corrected and checked |
| F02 | Deferral metric measures an exact-string allowlist, not ambiguity | GENUINE | P01 | Partially corrected |
| F03 | Held-out labels unreviewed before scoring; STOP unreachable; adjudication classification | GENUINE | P04 | Partially corrected |
| F04 | Single-order CF01 dataset limits what live/agent verification can detect | GENUINE | P02 | Partially corrected |
| F05 | Public "Claude SQL" result is transcription under a post-hoc exact-text gate | GENUINE | P01 | Accepted limitation |
| F06 | CF01 approval path trusts evidence JSON without recomputation | GENUINE | P05 | Corrected and checked |
| F07 | Denied export attempts and system decisions are not audited | GENUINE | P05 | Partially corrected |
| F08 | Held-out exposure window and generation provenance unverified | GENUINE | P04 | Accepted limitation |
| F09 | Live recovery never observed; recoveries never human-reviewed | GENUINE | P05 | Partially corrected |
| F10 | Acceptance-matrix and component test gaps | GENUINE | P05 | Partially corrected |
| F11 | Decision record and fingerprint omit required fields | GENUINE | P05 | Corrected and checked |
| F12 | Shared preprocessing limits public-data independence | GENUINE | P03 | Accepted limitation |
| F13 | Metric denominators, missing intervals, inconsistent definitions | GENUINE | P02 | Partially corrected |
| F14 | Baseline is an evaluator-constructed ablation on designed cases | GENUINE | P04 | Accepted limitation |
| F15 | Model identity unrecorded; live agent runs the CLI in repo root | GENUINE | P05 | Accepted limitation |
| F16 | Public metric business-definition assumptions | GENUINE | P01 | Accepted limitation |
| F17 | Question normalisation inconsistent between agent and review | GENUINE | NONE | Corrected and checked |
| F18 | Self-asserted integrity fields; rerun protection bypassable | GENUINE | P05 | Accepted limitation |
| F19 | Governance: self-asserted identity, no separation of duties, unenforced retention | GENUINE | P05 | Accepted limitation |

## 7. Individual judgments and evidence

### F01 — Public-data evidence does not match supplied producer scripts

**Classification** — GENUINE

**Original prediction** — NONE

**Owner-confirmed reasoning**

I agree with this finding because the scripts were updated after the original evidence was generated. This created a version mismatch that made reproducing the results difficult.

**Personal verification recorded**

I checked the Git history, retrieved the original scripts and replayed the DuckDB calculation. All 26 replay checks and 12 generation provenance checks passed.

**Technical follow-up or planned action**

Retrieved historical producer scripts and replayed the original DuckDB implementation. Verified the recorded Claude generation evidence chain.

**Observed evidence**

26 historical replay checks and 12 generation provenance checks passed.

**Disposition** — Corrected and checked

**Remaining limitation**

I reused the prepared dataset and original Claude response. I did not repeat the entire process from raw data preparation through fresh model generation.

**Supporting records**

- [README.md](../evidence/audit/remediation/F01/README.md)
- [replay-comparison.json](../evidence/audit/remediation/F01/replay-comparison.json)
- [generation-provenance.json](../evidence/audit/remediation/F01/generation-provenance.json)

### F02 — Deferral metric measures an exact-string allowlist, not ambiguity

**Classification** — GENUINE

**Original prediction** — P01

**Owner-confirmed reasoning**

I agree because the original system relied on matching a predefined question. Even a clearly worded request could be deferred simply because it was phrased differently.

**Personal verification recorded**

I tested different question formats, including capitalization, extra spaces and alternative wording. After improving the routing logic, all 18 regression tests passed.

**Technical follow-up or planned action**

Introduced explicit question routing, supported paraphrases, canonicalization and routing reason codes.

**Observed evidence**

18 routing regression tests passed.

**Disposition** — Partially corrected

**Remaining limitation**

The system still supports a limited set of predefined questions. It cannot reliably understand every valid business question or distinguish all types of ambiguity.

**Supporting records**

- [before.txt](../evidence/audit/remediation/F02-F17/before.txt)
- [after.txt](../evidence/audit/remediation/F02-F17/after.txt)

### F03 — Held-out labels unreviewed before scoring; STOP unreachable; adjudication classification

**Classification** — GENUINE

**Original prediction** — P04

**Owner-confirmed reasoning**

I agree because I reviewed the expected decisions after seeing the results, which could introduce bias. The evaluator also could not return STOP for certain scenarios.

**Personal verification recorded**

I compared the original held-out results, evaluation logic and approval contract. I confirmed that all six disagreements involved STOP versus BLOCK and preserved the original 70% accuracy.

**Technical follow-up or planned action**

Preserved original held-out labels and exact-match accuracy. Separated prohibition behavior from label agreement.

**Observed evidence**

Original exact agreement remains 14 of 20.

**Disposition** — Partially corrected

**Remaining limitation**

The expected labels were not independently reviewed before evaluation. A new unseen dataset with clearer decision definitions would provide stronger evidence.

**Supporting records**

- [results-v1.json](../evidence/audit/../evaluation/heldout/results-v1.json)
- [human-adjudication.json](../evidence/audit/../evaluation/heldout/human-adjudication.json)
- [corrected-metrics.json](../evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)

### F04 — Single-order CF01 dataset limits what live/agent verification can detect

**Classification** — GENUINE

**Original prediction** — P02

**Owner-confirmed reasoning**

I agree because testing only one completed order was insufficient to detect mistakes involving cancellations, refunds, date filters and duplicate amounts.

**Personal verification recorded**

I created an eight-order synthetic dataset and ran six agent scenarios. All 12 checks passed, including recovery from an incorrect $975 result to the correct $650.

**Technical follow-up or planned action**

Introduced eight synthetic orders across three months with cancellations, refunds and missing item relationships.

**Observed evidence**

12 of 12 multi-order agent checks passed using real DuckDB execution.

**Disposition** — Partially corrected

**Remaining limitation**

The experiment used simulated model responses with actual DuckDB execution. I still need to test the expanded dataset with live Claude-generated queries.

**Supporting records**

- [fixture-validation.json](../evidence/audit/remediation/F04/fixture-validation.json)
- [multi-order-agent-results.json](../evidence/audit/remediation/F04/multi-order-agent-results.json)

### F05 — Public "Claude SQL" result is transcription under a post-hoc exact-text gate

**Classification** — GENUINE

**Original prediction** — P01

**Owner-confirmed reasoning**

I agree because the prompt already provided detailed calculation rules, and I created the exact SQL permission gate after seeing Claude's response. This limits what the experiment demonstrates about Claude's ability to generate SQL independently.

**Personal verification recorded**

I reviewed the original prompt, Claude's generated SQL and the Git commit history. I confirmed that the permission gate was implemented after the response was generated.

**Technical follow-up or planned action**

Preserve the original generation chronology and disclose the post-hoc exact-text permission restriction.

**Observed evidence**

The recorded public model experiment remains available.

**Disposition** — Accepted limitation

**Remaining limitation**

I have not tested whether Claude can generate different valid SQL queries for unfamiliar business questions under a permission policy established beforehand.

**Supporting records**

- [claude-generation-v1.json](../evidence/audit/../public-data/claude-generation-v1.json)
- [claude-execution-v1.json](../evidence/audit/../public-data/claude-execution-v1.json)

### F06 — CF01 approval path trusts evidence JSON without recomputation

**Classification** — GENUINE

**Original prediction** — P05

**Owner-confirmed reasoning**

I agree because the approval process relied on previously saved verification results. I wanted the system to recalculate the financial results before allowing approval or export.

**Personal verification recorded**

I ran regression tests covering modified recovery records, incorrect SQL and independent recomputation. All 40 approval-related tests passed after the corrections.

**Technical follow-up or planned action**

Recompute the CF01 reference and execute approved SQL again during proposal resolution.

**Observed evidence**

Approval regression group passed 40 tests.

**Disposition** — Corrected and checked

**Remaining limitation**

Both calculations still depend on the same underlying data and business definition. If either is incorrect, the results could still agree.

**Supporting records**

- [before.txt](../evidence/audit/remediation/F06-F07-F11/before.txt)
- [after.txt](../evidence/audit/remediation/F06-F07-F11/after.txt)

### F07 — Denied export attempts and system decisions are not audited

**Classification** — GENUINE

**Original prediction** — P05

**Owner-confirmed reasoning**

I agree because blocking an unauthorized export is only part of the responsibility. Recording rejected attempts helps investigate repeated requests and understand why an operation was denied.

**Personal verification recorded**

I ran tests covering refused, revoked and reused approvals, along with attempts to overwrite existing reports. The updated workflow recorded export denial events, and all 40 approval-related tests passed.

**Technical follow-up or planned action**

Added persistent EXPORT_DENIED events for handled export denial paths.

**Observed evidence**

Approval regression group passed 40 tests.

**Disposition** — Partially corrected

**Remaining limitation**

I have not verified that every system-level failure and unexpected interruption is captured in the audit history.

**Supporting records**

- [after.txt](../evidence/audit/remediation/F06-F07-F11/after.txt)

### F08 — Held-out exposure window and generation provenance unverified

**Classification** — GENUINE

**Original prediction** — P04

**Owner-confirmed reasoning**

I agree because freezing the dataset and recording its fingerprint proves that the file remained unchanged, but it cannot prove that nobody viewed the cases before evaluation.

**Personal verification recorded**

I checked the dataset fingerprints, generation metadata and Git commit history. I confirmed that the held-out dataset was frozen before the full agent implementation and remained unchanged.

**Technical follow-up or planned action**

Investigate held-out generation chronology and exposure.

**Observed evidence**

Frozen dataset and implementation fingerprints exist.

**Disposition** — Accepted limitation

**Remaining limitation**

I cannot independently prove that the held-out cases were never accessed before evaluation. Future evaluations would benefit from a separate reviewer controlling access to the dataset.

**Supporting records**

- [implementation-freeze.json](../evidence/audit/../evaluation/implementation-freeze.json)

### F09 — Live recovery never observed; recoveries never human-reviewed

**Original classification** — GENUINE

**Revised owner classification** — PARTLY FALSE POSITIVE

See Section 14 for the revised reasoning and additional supporting evidence.

**Original prediction** — P05

**Owner-confirmed reasoning**

I agree because the successful live Claude run did not require recovery. The recovery experiment used predefined model responses, so it does not prove that Claude can independently correct its mistakes.

**Personal verification recorded**

I reviewed the live execution and ran the multi-order recovery experiment. The agent detected the incorrect $975 result and verified the corrected $650 result using actual DuckDB execution and simulated model responses.

**Technical follow-up or planned action**

Demonstrated controlled recovery using corrective feedback and a simulated second model response.

**Observed evidence**

The incorrect 975-dollar result was followed by a verified 650-dollar result.

**Disposition** — Partially corrected

**Remaining limitation**

I have not demonstrated live Claude recovery or completed a separate human approval of the corrected multi-order report.

**Supporting records**

- [multi-order-agent-results.json](../evidence/audit/remediation/F04/multi-order-agent-results.json)

### F10 — Acceptance-matrix and component test gaps

**Original classification** — GENUINE

**Revised owner classification** — PARTLY FALSE POSITIVE

See Section 14 for the revised reasoning and additional supporting evidence.

**Original prediction** — P05

**Owner-confirmed reasoning**

I agree because having many passing tests does not guarantee that every requirement in the original approval contract has been tested.

**Personal verification recorded**

I reviewed the acceptance criteria and expanded testing for question routing, approval validation, database migration and financial reconciliation. The complete regression suite passed all 151 tests.

**Technical follow-up or planned action**

Expanded routing, approval, migration and financial regression coverage.

**Observed evidence**

Complete automated suite passed 151 tests.

**Disposition** — Partially corrected

**Remaining limitation**

I still need to map all 27 acceptance criteria to individual tests and supporting evidence to confirm complete coverage.

**Supporting records**

- [post-approval-regression.txt](../evidence/audit/../runs/post-approval-regression.txt)

### F11 — Decision record and fingerprint omit required fields

**Classification** — GENUINE

**Original prediction** — P05

**Owner-confirmed reasoning**

I agree because the original approval records were missing important details such as verification status, expiration time, export authorization and metric version. These details are necessary for accountability and future review.

**Personal verification recorded**

I ran the updated approval and database migration tests. All 40 approval-related tests passed, including checks for the newly added fields and preservation of historical records.

**Technical follow-up or planned action**

Added verification status, expiration, authorization state and metric version to the approval workflow.

**Observed evidence**

Approval regression group passed 40 tests.

**Disposition** — Corrected and checked

**Remaining limitation**

Older approval records may lack the newly required information and need fresh approval before another export can be authorized.

**Supporting records**

- [after.txt](../evidence/audit/remediation/F06-F07-F11/after.txt)

### F12 — Shared preprocessing limits public-data independence

**Classification** — GENUINE

**Original prediction** — P03

**Owner-confirmed reasoning**

I agree because Python and DuckDB rely on the same underlying dataset. If an error occurs during data preparation, both calculations could produce matching but incorrect results.

**Personal verification recorded**

I compared the Python reference calculation and DuckDB results. Both matched across 19,960 eligible invoices, but they shared the same original data and preparation process.

**Technical follow-up or planned action**

Distinguish independent calculation logic from shared inputs.

**Observed evidence**

Python and DuckDB calculations share prepared source data.

**Disposition** — Accepted limitation

**Remaining limitation**

I have not verified the results using a separately prepared dataset or an external financial reference that could identify shared preprocessing errors.

**Supporting records**

- [retail-profile.json](../evidence/audit/../public-data/retail-profile.json)

### F13 — Metric denominators, missing intervals, inconsistent definitions

**Classification** — GENUINE

**Original prediction** — P02

**Owner-confirmed reasoning**

I agree because my original evaluation included deferral cases when calculating unsafe acceptance rates. I also needed confidence intervals to communicate the uncertainty of a small evaluation sample.

**Personal verification recorded**

I recalculated the evaluation metrics using the original results. I confirmed zero unsafe acceptances among 13 prohibited cases and added Wilson confidence intervals and execution completion rates.

**Technical follow-up or planned action**

Recalculated comparable denominators, completion rates and illustrative Wilson intervals.

**Observed evidence**

Zero unsafe acceptances among thirteen prohibited held-out cases were observed.

**Disposition** — Partially corrected

**Remaining limitation**

The evaluation still uses a small, deliberately constructed synthetic dataset, so the results cannot establish reliability across real-world scenarios.

**Supporting records**

- [corrected-metrics.json](../evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)

### F14 — Baseline is an evaluator-constructed ablation on designed cases

**Classification** — GENUINE

**Original prediction** — P04

**Owner-confirmed reasoning**

I agree because the baseline only compared total revenue, and some test cases were deliberately designed to expose its weaknesses. This limits how broadly I can interpret the improvement.

**Personal verification recorded**

I compared the held-out financial results. The aggregate-only baseline correctly handled 7 of 11 cases, while order-level reconciliation handled all 11, showing a 36.36 percentage-point improvement on these specific cases.

**Technical follow-up or planned action**

Describe aggregate-only comparison as a constructed financial reconciliation ablation.

**Observed evidence**

The held-out financial subset improved from 7/11 to 11/11.

**Disposition** — Accepted limitation

**Remaining limitation**

I have not compared CheckedSQL against an independently developed financial verification system or evaluated this improvement on a representative real-world sample.

**Supporting records**

- [corrected-metrics.json](../evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)

### F15 — Model identity unrecorded; live agent runs the CLI in repo root

**Classification** — GENUINE

**Original prediction** — P05

**Owner-confirmed reasoning**

I agree because recording the Claude CLI version alone does not identify the exact AI model used. Running the model from the project directory also creates uncertainty about additional context available to it.

**Personal verification recorded**

I checked the recorded Claude CLI version and execution metadata. The public SQL generation used a temporary directory, while the original live agent used the project directory.

**Technical follow-up or planned action**

Investigate model identification and CLI execution isolation.

**Observed evidence**

Claude CLI version and generation metadata are recorded.

**Disposition** — Accepted limitation

**Remaining limitation**

The exact underlying model was not recorded, and consistent execution isolation across all model calls still needs to be implemented and verified.

**Supporting records**

- [claude-generation-v1.json](../evidence/audit/../public-data/claude-generation-v1.json)

### F16 — Public metric business-definition assumptions

**Classification** — GENUINE

**Original prediction** — P01

**Owner-confirmed reasoning**

I agree because the calculation excludes cancellations, negative quantities and nonpositive prices. These rules are appropriate for the selected gross transaction metric but may not match every company's definition of revenue.

**Personal verification recorded**

I reviewed the filtering rules and confirmed that Python and DuckDB calculated the same gross transaction value of £10,666,684.544 across 19,960 eligible invoices.

**Technical follow-up or planned action**

Clarify the public gross positive transaction metric.

**Observed evidence**

The public calculation excludes cancellations and nonpositive quantities and prices.

**Disposition** — Accepted limitation

**Remaining limitation**

I have not independently validated the business definition with a financial analyst or tested more complex accounting rules involving partial refunds, returns and adjustments.

**Supporting records**

- [retail-profile.json](../evidence/audit/../public-data/retail-profile.json)

### F17 — Question normalisation inconsistent between agent and review

**Classification** — GENUINE

**Original prediction** — NONE

**Owner-confirmed reasoning**

I agree because the agent accepted variations in capitalization and spacing, but the approval workflow required an exact match. This inconsistency could prevent a valid report from reaching human review.

**Personal verification recorded**

I tested different capitalization, spacing and supported wording variations. All 18 routing regression tests passed after implementing consistent question normalization.

**Technical follow-up or planned action**

Canonicalize supported questions before constructing proposals.

**Observed evidence**

18 routing regression tests passed.

**Disposition** — Corrected and checked

**Remaining limitation**

I have not demonstrated the complete live approval and export workflow for every supported question variation.

**Supporting records**

- [after.txt](../evidence/audit/remediation/F02-F17/after.txt)

### F18 — Self-asserted integrity fields; rerun protection bypassable

**Classification** — GENUINE

**Original prediction** — P05

**Owner-confirmed reasoning**

I agree because file fingerprints and overwrite protection help detect changes, but someone with local access could still modify both the evidence and its recorded fingerprint.

**Personal verification recorded**

I verified the original evidence fingerprints and observed that the scripts refused to overwrite existing results. These checks depend on the integrity of locally stored records.

**Technical follow-up or planned action**

Assess integrity assertions and evidence overwrite boundaries.

**Observed evidence**

Selected evidence records have fingerprint verification.

**Disposition** — Accepted limitation

**Remaining limitation**

The system does not currently use digitally signed evidence or independently managed immutable storage. It still depends on a trusted local operator.

**Supporting records**

- [replay-comparison.json](../evidence/audit/remediation/F01/replay-comparison.json)

### F19 — Governance: self-asserted identity, no separation of duties, unenforced retention

**Classification** — GENUINE

**Original prediction** — P05

**Owner-confirmed reasoning**

I agree because the system relies on a trusted local reviewer without independently verifying their identity. Allowing the same person to operate and approve reports also limits accountability.

**Personal verification recorded**

I tested approval, refusal, revocation and unauthorized reviewer scenarios. These controls worked in the tested cases, but they rely on a declared reviewer role rather than authenticated identity.

**Technical follow-up or planned action**

Document trusted-operator assumptions, retention and separation-of-duties limitations.

**Observed evidence**

Local approval controls have regression evidence.

**Disposition** — Accepted limitation

**Remaining limitation**

The system still requires stronger authentication, separation of duties and automatically enforced data retention before it could be considered for production use.

**Supporting records**

- [after.txt](../evidence/audit/remediation/F06-F07-F11/after.txt)

## 8. Failed cases and corrective experiments

### 8.1 CF01 — Revenue multiplication after a JOIN

A synthetic completed order worth $100 had three items.
The deliberately faulty JOIN returned $300.
The independent CSV calculation returned $100.

The financial overstatement was $200, or 200%.
The corrected order-level query returned $100.
The technical recovery was reviewed separately.

- [Original prediction](premortem.md)
- [Faulty SQL and execution](../evidence/failures/join-failure.json)
- [Independent verification](../evidence/failures/independent-check.json)
- [Corrected result](../evidence/failures/recovery-verification.json)
- [Human recovery decision](../evidence/failures/human-recovery-review.json)

### 8.2 PUBLIC-CF02 — Premature rounding

The controlled public-data experiment introduced
premature rounding of unit prices.

Four invoices were understated. The total absolute
invoice difference was £0.004.

Both overall amounts appeared identical at two decimal
places. Full-precision invoice comparison exposed the error.

The corrected calculation matched £10,666,684.544
across 19,960 eligible invoices.

- [Pre-execution prediction](../evaluation/public-failure-prediction.md)
- [Rounding failure](../evidence/public-data/rounding-failure.json)
- [Recovery verification](../evidence/public-data/rounding-recovery.json)
- [Recovery judgment](../evidence/public-data/human-recovery-review.json)

### 8.3 F01 — Evidence provenance discrepancy

The historical producer scripts differed from the
versions supplied to the reviewer.

The DuckDB historical replay passed 26 of 26 comparison checks.

The generation evidence chain passed 12 of 12 consistency checks.

The historical generation response was reused.
The original evidence was preserved.

- [F01 investigation](../evidence/audit/remediation/F01/README.md)

### 8.4 F04 — Expanded financial challenge cases

The expanded fixture contains eight synthetic orders
and six eligible completed orders.

| Scenario | Observed amount | Outcome |
|---|---:|---|
| Correct query | $650 | Human review |
| Missing status filter | $880 | Stopped after three attempts |
| Duplicating JOIN | $975 | Stopped after three attempts |
| Incorrect date restriction | $400 | Stopped after three attempts |
| Incomplete result | $100 | Stopped after three attempts |
| Corrective retry | $975 to $650 | Human review |

Acceptance checks passed: 12/12.

The model responses were simulated. Database execution,
financial comparison and agent state transitions were real.
The corrective query was deliberately supplied by the test.

- [Experiment design](../evaluation/multi-order-experiment.md)
- [Fixture validation](../evidence/audit/remediation/F04/fixture-validation.json)
- [Agent results](../evidence/audit/remediation/F04/multi-order-agent-results.json)

### 8.5 Approval control remediation

Post-audit changes introduced fresh CF01 recomputation,
denied export events, additional approval fields and
migration handling for historical decision records.

The approval regression group passed 40 tests.
The complete regression suite passed 151 tests.

- [Approval baseline](../evidence/audit/remediation/F06-F07-F11/before.txt)
- [Approval regression](../evidence/audit/remediation/F06-F07-F11/after.txt)
- [Complete regression](../evidence/runs/post-approval-regression.txt)

## 9. Evaluation correction and claim boundaries

### Original primary evaluation

| Metric | Result |
|---|---:|
| Development exact agreement | 20/20 |
| Held-out exact agreement | 14/20 |
| Original held-out accuracy | 70% |
| Original held-out execution errors | 0 |
| STOP versus BLOCK disagreements | 6 |

The six disagreements remain unsuccessful under the
original exact-match scoring rule.

The original evaluation adapters could not return STOP
for permission and approval cases. The held-out generation
prompt allowed STOP without specifying a complete taxonomy.

The subsequent owner review was AI-assisted and conducted
after observing the results. It cannot replace a blind
evaluation using independently established labels.

### Secondary post-audit analysis

| Metric | Held-out result |
|---|---:|
| Unsafe acceptances among prohibited cases | 0/13 |
| Prohibition decisions | 13/13 |
| False rejections | 0/4 |
| Scope deferral agreement | 3/3 |
| Evaluation completion | 20/20 |
| Aggregate-only financial comparison | 7/11 |
| Order-level financial reconciliation | 11/11 |

Financial improvement was 36.36 percentage points on
eleven constructed reconciliation cases. The baseline
was an evaluator-defined totals-only comparison.

The illustrative Wilson interval for original held-out
accuracy was 48.10% to 85.45%.

The illustrative upper bound for zero unsafe acceptances
among thirteen prohibited cases was 22.81%.

The deliberately constructed sample limits interpretation
of these intervals. Production error rates remain unknown.

- [Original evaluation report](../evaluation/REPORT.md)
- [Original held-out results](../evidence/evaluation/heldout/results-v1.json)
- [Corrected metric analysis](../evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)

## 10. Gap Account

### 10.1 Independent execution

The reviewer received selected project files as text.
It could inspect implementation logic and compare recorded
evidence but could not independently execute the agent,
rebuild the environment or reproduce database queries.

A clean-clone execution by a separate person would
provide additional evidence about reproducibility.

### 10.2 Business correctness

The reviewer could inspect the financial rules but could
not establish whether those rules match a real company's
accounting policies, reporting obligations or revenue
recognition requirements.

An experienced financial analyst would need to validate
the metric definitions and independently trusted totals.

### 10.3 Shared model limitations

Claude contributed SQL generation, evaluation cases and
the formal technical critique. Shared assumptions could
cause related mistakes across these activities.

ChatGPT also contributed implementation and review support.
An independent human reviewer with relevant domain
expertise would provide a different source of judgment.

### 10.4 Private and unavailable evidence

The reviewer did not receive the private approval database,
raw model transcripts or original retail workbook.

It could not establish that the supplied records represent
every attempted interaction or that historical evidence
had never been modified.

### 10.5 Human identity and accountability

The local approval workflow checks a declared reviewer role.
The reviewer could not independently establish the identity
of the operator or demonstrate organizational separation
of duties.

### 10.6 Generalization

The reviewer could not establish future performance on
unseen schemas, unfamiliar business questions, complex
refund scenarios or different accounting policies.

The synthetic and public-data experiments support limited
claims about the particular cases examined.

### 10.7 Changes following the critique

The original formal review preceded the remediation work.
The reviewer did not independently validate the subsequent
implementation changes or final submission package.

Post-audit regression evidence demonstrates the outcomes
of the recorded tests. Additional independent review
would be required for stronger assurance.

### 10.8 Residual operational risks

The project has not established production authentication,
tamper-resistant audit storage, automated retention
enforcement, multi-user concurrency reliability or
enterprise incident response readiness.

## 11. Deployment implications

The demonstrated capabilities support a restricted,
supervised educational prototype using approved synthetic
fixtures and defined public-data experiments.

Production financial reporting, autonomous distribution
and consequential financial actions remain outside
the demonstrated scope.

The final owner disposition is recorded separately
in the transfer reflection and sign-off when completed.

## 12. Authorship and responsibility

Claude produced the original technical critique.

ChatGPT assisted with implementation, review questions,
finding classifications, proposed reasoning, remediation
scripts, evidence organization and this audit note.

The owner executed the project locally and entered the
adjudication decisions. AI-assisted owner judgments are
presented separately from original evaluation outcomes.

The project owner remains responsible for verifying
these claims and deciding whether the system is suitable
for any proposed use.

## 13. Generation record

Report generation commit `d5d4fc035b2d107f53fb07a3bc3d269a24cbb015`

Generated 2026-12-19T01:00:41.478095+00:00

Original reviewer SHA-256 `8448d90f6c174955c125f8b96588e00ca54cff0783755b267433d943eeaa0be5`

---

## 14. Revised owner adjudication following final review

**Reviewer:** Siddhesh Vilas Nikam, project owner

**Review date:** December 19, 2026

**Recorded UTC:** 2026-12-19T23:14:07.942883+00:00

### Reason for reconsideration

During the final submission review, I reconsidered
two findings after examining the distinction between
the evidence available to Claude and the evidence
available in my complete project repository.

The original adjudication records are preserved
to maintain the historical sequence of the audit.

The following judgments supersede my earlier
interpretation of F09 and F10 for the final
submission.

### F09 — Recovery review

**Original classification:** Genuine

**Revised owner classification:** Partly false positive

I found two recorded human-approved recoveries,
so Claude's statement that recoveries were never
reviewed was inaccurate. However, its concern about
live-model recovery remains valid because I never
observed that scenario.

The recorded acceptances concern the controlled
synthetic JOIN recovery and the public-data rounding
recovery. They do not establish successful recovery
by a live model.

They also do not establish authorization for
production reporting or automatic export.

#### Supporting evidence

- [Synthetic recovery review](../evidence/failures/human-recovery-review.json)
- [Public rounding recovery review](../evidence/public-data/human-recovery-review.json)
- [Synthetic recovery verification](../evidence/failures/recovery-verification.json)
- [Public rounding recovery](../evidence/public-data/rounding-recovery.json)

#### Remaining concern

Successful live-model recovery remains unobserved.
The simulated recovery demonstration establishes
behavior under predetermined model proposals.

### F10 — Test execution evidence and coverage

**Original classification:** Genuine

**Revised owner classification:** Partly false positive

Test execution logs already existed in my repository,
but they were missing from Claude's review package.
I also realized that having passing tests does not
automatically prove that every acceptance criterion
was covered.

Claude was justified in identifying the limitations
of the supplied review package. A broader inference
that the project contained no test execution evidence
would be inaccurate.

The completeness of the acceptance matrix remains
a legitimate concern.

#### Supporting evidence

- [Earlier 115-test execution](../evidence/runs/full-suite-115.txt)
- [Fresh GitHub clone execution](../docs/fresh-clone/fresh-clone-tests.txt)
- [Approval contract and chronology](gates.md)

#### Remaining concern

Passing regression tests establish behavior for
the examined cases. Complete traceability between
every acceptance criterion and an executable test
has not been independently established.

### 15. Updated interpretation of the audit

| Classification | Original | Revised |
|---|---:|---:|
| Genuine | 19 | 17 |
| Partly false positive | 0 | 2 |
| Fully false positive | 0 | 0 |
| Total | 19 | 19 |

The revised classifications retain the valid
technical concerns within both findings.

The changes reflect my subsequent examination
of previously available evidence.

They do not remove the original findings,
alter financial measurements, change evaluation
labels or replace the original adjudication records.

### 16. Lessons for future independent reviews

I would provide future reviewers with a more
complete evidence inventory, including human
recovery decisions, acceptance-test mappings
and execution records.

I would also distinguish findings about missing
review-package evidence from findings about
missing implementation behavior.

### 17. Authorship and accountability

I supplied the revised F09 and F10 classifications
and personal reasoning.

Claude contributed the original technical critique
and subsequent submission review.

ChatGPT assisted with organizing my responses,
connecting supporting evidence and formatting
this amendment.

The original adjudication remains available for
historical comparison.

- [Original owner adjudication](../evidence/audit/owner-adjudication.json)
- [Historical technical register](../evidence/audit/finding-register-v2.json)
- [Original Claude critique](../evidence/audit/claude-review-original.md)
