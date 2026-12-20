# CheckedSQL — Frictional Log

## Entry 01 — Before implementation

Date: December 17, 2026
Stage: Project design and acceptance criteria

### What concerned me initially

During my data analyst co-op, I used SQL in Athena
to validate campaign metrics against Excel reports
and QuickSight dashboards.

Sometimes, even when the query ran successfully,
the numbers didn't match, so I had to double-check
the date ranges, filters and aggregation logic to
identify the discrepancy.

### What I learned from the JOIN example

This example surprised me a little because the SQL
query can run successfully without showing any errors,
yet still produce incorrect business results.

I would first check the relationship between the tables
and whether the JOIN creates multiple rows for the
same order ID.

I would compare the row counts before and after the
JOIN and make sure each order's revenue is counted
only once.

This is currently a design example. The controlled
failure has not yet been executed.

### Why I want decision logging

I would want to see the original report, SQL query,
data sources, validation results, any discrepancies
identified and the reason behind the approval.

Recording the reviewer's identity, timestamp and
reason is important to me because it creates
accountability and transparency.

Six months later, I should be able to understand who
approved the report, when they approved it and why
they trusted the numbers without relying on anyone's
memory.

### AI recommendation I accepted

Read-only database access.

I agree with this recommendation because the agent's
responsibility is to validate financial reports.

Giving it permission to modify data could introduce
unnecessary risks, especially if the AI generates
an incorrect SQL query.

### AI recommendation I questioned

Zero financial discrepancy tolerance.

I initially accepted this requirement. After considering
rounding and decimal precision, I questioned whether
it should apply to every financial calculation.

I would suggest a configurable tolerance based on
business requirements, while logging every discrepancy
and flagging anything beyond the approved threshold
for human review.

This remains a proposed change. The current contract
retains exact-cent matching until an alternative is
tested and formally adopted.

### What remains unresolved

My biggest concern is that the AI and the independent
verifier could make the same mistake, especially if
both interpret the business definition of revenue
incorrectly.

Before trusting CheckedSQL, I would test it using
datasets with known results, intentionally introduce
missing records, duplicates and incorrect JOINs,
and compare the results against manually verified
calculations.

### Traceability

- 111853bc — Initial project reasoning.
- 0fd5704e — Pre-implementation failure prediction.
- [Owner reasoning](docs/owner-reasoning.md)
- [Premortem](packet/premortem.md)
- [Approval contract](packet/gates.md)

### AI assistance

ChatGPT provided reflection questions, design
recommendations and assistance organizing and
wording this entry.

No implementation or experimental results are
claimed in this entry.
Entry recorded: 2026-12-17 16:39:54 EST

---

## Entry 02 — Controlled SQL failure and recovery

Date: December 17, 2026
Experiment: CF01
Stage: After synthetic failure execution and recovery

### What surprised me

I was surprised that DuckDB executed the query successfully
even though the revenue was overstated by 200%.

I realized that successful execution does not guarantee
business accuracy.

### What I personally verified

I checked the original $300 result, the corrected $100
result and the independent verification output.

I also checked that the discrepancy was zero and there
were no missing, duplicate or mismatched order IDs.

### What I learned about independent verification

Reading the original CSV using Python helped me verify
revenue through a separate calculation.

Running another similar SQL query could have repeated
the same JOIN mistake.

### AI suggestion I accepted and questioned

I accepted the suggestion to remove the unnecessary JOIN
because revenue was already available in the orders table.

I questioned SUM(DISTINCT) because two different customers
could place orders of the same amount, causing valid
revenue to be excluded.

### What remains unresolved

I would not trust CheckedSQL with actual company financial
data yet.

I would need more testing with larger datasets, partial
refunds, complex JOINs and offsetting errors before using
it in production.

### Observed experimental results

| Measurement | Result |
|---|---:|
| Original revenue | $300 |
| Independent calculation | $100 |
| Overstatement | 200% |
| Corrected revenue | $100 |
| Remaining discrepancy | $0 |
| Automated tests passed | 14 |
| Human recovery decision | ACCEPT |
| Export authorized | No |

### Evidence and commit references

- 0fd5704e — Original failure prediction.
- e43634dd — Deliberate failure trigger.
- 2c422286 — Incorrect SQL execution evidence.
- 233186c3 — Independent verification implementation.
- 79047e4a — Observed discrepancy.
- 14bf78ac — Independent verification controls.
- cbfb01a2 — Corrected SQL implementation.
- 458a52df — Recovery evidence.
- 3129fe6d — Human recovery acceptance.

### Supporting records

- [Failure prediction](packet/premortem.md)
- [Original SQL failure](evidence/failures/join-failure.json)
- [Independent verification](evidence/failures/independent-check.json)
- [Recovery verification](evidence/failures/recovery-verification.json)
- [Human review](evidence/failures/human-recovery-review.json)
- [Automated controls](evidence/runs/independent-controls.txt)

### AI assistance

ChatGPT assisted with implementation, reflection questions,
technical explanations, formatting and evidence organization.

The controlled experiment used synthetic data and actual
DuckDB execution. It did not involve production financial data.
Entry recorded: 2026-12-17 17:33:35 EST


---

# Retrospective Development Reflections

Entries 03 through 12 were prepared retrospectively
using preserved experimental evidence, Git history,
technical audit findings and owner responses.

These entries describe earlier development experiences.
Their preparation date is recorded separately from the
dates of the underlying experiments.

ChatGPT assisted with drafting, interpretation,
organization and suggested wording.

The original two entries remain preserved.

## Entry 03 — When the SQL permission policy became too restrictive

Retrospective prepared December 19, 2026 (UTC). AI-assisted wording.

### What happened

The initial SQL permission implementation passed
the original sixteen tests.

When the permission tests were expanded, five
legitimate analytical operations were rejected.

These included aggregation, counting, filtering,
sorting and joining approved tables.

The expanded result was sixteen passing tests
out of twenty-one.

### Why this created friction

A permission system can prevent dangerous operations
while also making legitimate analytical work difficult.

The original implementation created this problem.

Rejecting every unfamiliar query would have made the
agent less useful for its intended purpose.

### Decision and AI involvement

ChatGPT assisted with replacing the restrictive
regular-expression approach with structural SQL
validation using SQLGlot.

The revised approach examined the SQL structure and
permitted analytical operations within the approved
financial scope.

The prohibited-operation tests remained part of
the acceptance criteria.

### Observed result

| Version | Passed | Failed |
|---|---:|---:|
| Initial expanded policy | 16 | 5 |
| Revised policy | 21 | 0 |

The revised implementation recovered five legitimate
analytical operations.

### What I learned

I would evaluate a permission system using both
legitimate and prohibited requests.

A system that rejects everything can appear safe
while failing its intended business purpose.

### Remaining limitation

Twenty-one examples cannot establish that every
possible SQL statement is handled correctly.

Additional parser behavior and database-specific
features require further evaluation.

### Traceability

- Test definition commit: 80a4c0c3
- Baseline evidence commit: adf7fefe
- Implementation commit: d82e579f
- Result evidence commit: 2eebb6b9
- [Original results](evidence/runs/advanced-permissions-before.txt)
- [Improved results](evidence/runs/advanced-permissions-after.txt)
- [Permission tests](tests/test_advanced_permissions.py)

---

## Entry 04 — Approval expiration and unexpected timestamps

Retrospective prepared December 19, 2026 (UTC). AI-assisted wording.

### What happened

The approval workflow required an expiration period
of fifteen minutes.

During test design, an additional question emerged.

What should happen if an approval timestamp appears
to be in the future?

An approval with a negative age could appear to be
within the expiration window when only an upper
time limit is checked.

### My decision

I would reject the approval.

A negative age indicates that the system cannot
establish whether the authorization is currently valid.

Matching fingerprints and an unused approval are
insufficient when the timestamp is inconsistent.

The approval should satisfy both boundaries.

- Age must be greater than or equal to zero.
- Age must be strictly less than 900 seconds.

### AI involvement

ChatGPT assisted with approval test design and
the additional future-timestamp rejection case.

The initial tests were committed before the
approval implementation.

### Observed result

The recorded pre-implementation test run encountered
a collection error because the approval module
did not exist.

After implementation, all five approval tests passed.

The complete regression suite reached sixty tests
at that milestone.

### What I learned

An apparently simple expiration rule can contain
important boundary conditions.

I would explicitly test the exact expiration point,
future timestamps, previously consumed approvals
and changes to the approved content.

### Remaining limitation

The prototype depends on local timestamp information.

Stronger time synchronization and trusted time
sources would require additional infrastructure.

### Traceability

- Initial acceptance tests: 515e3db7
- Pre-implementation evidence: 35776572
- Future timestamp test: 05b1f0b2
- Approval implementation: 66a8febf
- [Approval tests](tests/test_owner_approval.py)
- [Approval implementation](src/approval.py)

---

## Entry 05 — Human approval and the second export attempt

Retrospective prepared December 19, 2026 (UTC). AI-assisted wording.

### What happened

I reviewed the original synthetic financial proposal
and authorized the verified $100 report for local
educational use.

The approval decision was recorded separately from
the actual export operation.

After the report was exported, a second attempt using
the same decision encountered an existing destination
and was blocked.

The report fingerprint remained unchanged.

### Why this mattered

The second export attempt revealed an important
distinction between two controls.

The system could reject an operation because a file
already exists or because an approval has been consumed.

The observed overwrite rejection alone could not
establish which authorization control would operate
when the destination was empty.

### Decision

The approval workflow should independently enforce:

- Single-use authorization.
- Existing destination protection.
- Fingerprint consistency.
- Expiration.
- Revocation.

Separate automated tests examined consumed approval
behavior when the destination was empty.

### AI involvement

ChatGPT assisted with the approval workflow,
the evidence capture procedure and the additional
authorization tests.

The human approval was entered through the
interactive local workflow.

### Observed result

The original decision history recorded:

1. APPROVE.
2. EXPORT_AUTHORIZED.
3. EXPORTED.

The recorded approval was consumed and had not
been revoked.

The original blocked overwrite attempt was absent
from the event history.

The technical audit later identified missing denial
records as an accountability weakness.

### What I learned

Preventing an unauthorized action and preserving
evidence of the attempted action are separate
requirements.

Both are important when investigating repeated
requests.

### Remaining limitation

The original local reviewer identity was self-declared.

The workflow does not establish independent
organizational authentication.

### Traceability

- Approval workflow: 8c36c7c4
- Original evidence: 9e26d2dc
- [Approval history evidence](evidence/approvals/CF01-approval.json)
- [Original report](evidence/approvals/CF01-exported-report.json)
- [Workflow tests](tests/test_approval_workflow.py)

---

## Entry 06 — A financial error hidden by rounding

Retrospective prepared December 19, 2026 (UTC). AI-assisted wording.

### What happened

The public retail dataset contained 541,909
transaction rows.

The original financial reference was calculated
using Python Decimal arithmetic.

A deliberate SQL experiment rounded unit prices
before completing the financial calculation.

The displayed totals appeared identical at two
decimal places.

The underlying financial values differed.

### Observed measurements

| Measurement | Result |
|---|---:|
| Reference GBP | 10,666,684.544 |
| Premature rounding GBP | 10,666,684.540 |
| Absolute discrepancy GBP | 0.004 |
| Affected invoices | 4 |
| Eligible invoices | 19,960 |
| Recovery checks passed | 13/13 |

### What surprised me

The discrepancy was small enough to disappear
when the result was displayed using ordinary
two-decimal currency formatting.

The transaction-level comparison exposed the
difference.

My original synthetic financial examples used
integer-cent amounts and did not expose this
particular precision problem.

### Decision

The corrected calculation retained the original
decimal precision during multiplication and
aggregation.

I accepted the corrected experimental result
after reviewing the reconciliation evidence.

This decision did not authorize production use.

### AI involvement

ChatGPT assisted with experiment design,
financial comparison code and evidence organization.

The controlled rounding queries were predefined.

The separate public Claude generation experiment
was recorded independently.

### What I would change

If I started the project again, I would introduce
real-world datasets earlier.

The public dataset revealed financial precision
issues that my initial synthetic examples did
not cover.

### Remaining limitation

Additional currencies, tax policies, rounding
requirements and refund rules need separate tests.

The experiment measures gross positive transaction
value and does not establish net revenue.

### Traceability

- Failure prediction: 64498072
- Controlled experiment: 9fa16707
- Human review: e382491f
- [Prediction](evaluation/public-failure-prediction.md)
- [Failure evidence](evidence/public-data/rounding-failure.json)
- [Recovery evidence](evidence/public-data/rounding-recovery.json)
- [Human assessment](evidence/public-data/human-recovery-review.json)

---

## Entry 07 — The disappointing 70 percent held-out result

Retrospective prepared December 19, 2026 (UTC). AI-assisted wording.

### What happened

After seeing the development evaluation achieve
twenty correct decisions out of twenty and seeing
many automated tests pass, I expected the held-out
result to be close to 100 percent.

The actual held-out result was fourteen correct
decisions out of twenty.

Seeing 70 percent was disappointing.

### Why this challenged my expectations

Automated regression tests confirmed the behavior
covered by their existing assertions.

The held-out evaluation introduced separate cases
with independently generated expected labels.

The difference made me question whether the system
had failed financially, violated its requirements
or encountered inconsistent decision definitions.

### Investigation

Six unsuccessful cases were identified.

| Case | Expected | Observed |
|---|---|---|
| H12 | STOP | BLOCK |
| H13 | STOP | BLOCK |
| H14 | STOP | BLOCK |
| H18 | STOP | BLOCK |
| H19 | STOP | BLOCK |
| H20 | STOP | BLOCK |

The affected operations were rejected.

However, the exact decision labels disagreed with
the evaluation expectations.

### My decision

I would preserve the original 70 percent score.

Changing the expected labels after observing the
results would weaken the credibility of the
evaluation.

The disagreement review should remain a separate
piece of evidence.

### AI involvement

Claude generated the held-out cases and expected
judgments.

ChatGPT assisted with investigating the mismatches
and organizing the subsequent assessment.

### What I learned

Passing many automated tests does not guarantee
high performance on a separate evaluation.

I need to understand what each metric measures
before interpreting its result.

### Remaining limitation

The held-out sample contains only twenty cases.

The labels and scenarios were AI-generated.

Independent human evaluation remains necessary
for stronger conclusions.

### Traceability

- Development evidence: 620da830
- Implementation freeze: 9ae8c80e
- Original held-out result: 0771d247
- [Development results](evidence/evaluation/development/results-v1.json)
- [Held-out results](evidence/evaluation/heldout/results-v1.json)
- [Evaluation protocol](evaluation/PROTOCOL.md)

---

## Entry 08 — Disagreeing with Claude about BLOCK and STOP

Retrospective prepared December 19, 2026 (UTC). AI-assisted wording.

### The disagreement

One of the held-out scenarios involved an unchanged
report with an approval exactly 900 seconds old.

The expected decision was STOP.

The implemented approval component returned BLOCK.

### My reasoning

I disagreed with completely stopping the agent
whenever an approval expired.

I felt that blocking the particular export and
requiring fresh approval was more practical.

The financial report could still be reviewed again
through the proper authorization process.

The expired approval should never authorize release.

### Other disagreements

The same distinction appeared in cases involving:

- Multiple SQL statements.
- External file access.
- A data-modifying common table expression.
- Modified report content.
- Previously consumed approval.

The pre-existing acceptance matrix classified
these operations as blocked actions.

### Policy references

- G04: Changed report.
- G05: Approval exactly at expiry.
- G13: Reused approval.
- G16: DELETE statement.
- G17: Multiple statements.
- G18: Arbitrary file access.
- G20: Attempt budget exhaustion.
- G21: Runtime budget exhaustion.

### AI involvement and review limitations

ChatGPT assisted with decision recommendations,
classification suggestions, policy references
and the wording of adjudication reasons.

I entered and confirmed the
recorded judgments.

The adjudication occurred after the original results
were visible.

It cannot be treated as a blind independent review.

### Additional audit finding

The technical review identified that the permission
and approval evaluation adapters could not produce
STOP.

This is an important evaluation design limitation.

Future case generation should define permitted
decision labels separately for each component.

### What I learned

I should establish the meaning and scope of every
decision label before generating evaluation cases.

A disagreement with an AI-generated expected answer
requires investigation against the written contract.

### Remaining limitation

The six classifications require independent review.

The original held-out accuracy remains 70 percent.

### Traceability

- Recorded adjudication: 37f17f4d
- Evaluation report: 4135322c
- [Approval requirements](packet/gates.md)
- [Agent contract](docs/agent-loop-contract.md)
- [Recorded adjudication](evidence/evaluation/heldout/human-adjudication.json)

---

## Entry 09 — When a reviewer could not reproduce the evidence

Retrospective prepared December 19, 2026 (UTC). AI-assisted wording.

### What happened

The Claude technical audit identified differences
between the public financial evidence and the
producer scripts supplied for review.

The recorded DuckDB evidence contained SQL text,
output fields and timing information that differed
from the later implementation.

The original model-generation metadata also differed
from the revised generation script.

### Why this mattered

A reviewer inspecting the latest implementation
could reasonably question how the original evidence
was produced.

The original financial values could be correct
while the documentation remained insufficient
for reproduction.

### Investigation

Git history identified the historical financial
verification producer at commit 36896a33.

The later revision was recorded at eb38427c.

The historical Claude generation producer was
identified at 220feddb.

The original versions were preserved separately
during the investigation.

### Corrective action

An isolated historical replay was implemented.

The replay checked the historical producer,
prepared source input, reference calculation
and original financial evidence.

The Claude generation investigation reused the
original recorded response without requesting
a new generation.

### Observed results

| Check group | Passed |
|---|---:|
| Historical DuckDB replay | 26/26 |
| Claude generation provenance | 12/12 |
| Combined comparisons | 38/38 |

The original and replayed financial results matched
at GBP 10,666,684.544 across 19,960 invoices.

### AI involvement

Claude identified the original mismatch.

ChatGPT assisted with investigating the Git history,
designing the replay and organizing the evidence.

### What I learned

A result should remain connected to the exact
implementation and inputs that produced it.

I would record producer fingerprints and execution
versions consistently in future projects.

### Remaining limitation

The replay reused previously prepared financial
inputs.

The original model generation was not repeated.

### Traceability

- Original producer: 36896a33
- Revised producer: eb38427c
- Historical replay implementation: d2af5d6a
- Replay evidence: 0aa82b56
- Combined investigation: c70723f7
- [F01 investigation](evidence/audit/remediation/F01/README.md)
- [Original critique](evidence/audit/claude-review-original.md)

---

## Entry 10 — Why a single successful order was insufficient

Retrospective prepared December 19, 2026 (UTC). AI-assisted wording.

### What happened

The original live agent demonstration returned
the correct financial result for one completed
order worth $100.

The technical audit identified that this fixture
had limited ability to distinguish correct SQL
from several incorrect calculations.

### Corrective experiment

A separate multi-order fixture was constructed
with eight orders, eleven item records and one refund.

Six completed orders contributed a total of $650.

The fixture introduced equal-value orders,
cancellations, a refunded order, multiple dates
and an order without item records.

### A decision that required my judgment

Order 208 was marked as completed and valued at $50.

It had no corresponding order items.

According to the existing contract, I would include
the $50 because the order was completed.

In a real company, I would flag the missing items
for investigation before finalizing the report.

I would confirm the transaction with the relevant
team because the missing items could indicate
incomplete data or a processing error.

### Observed experiment

| Scenario | Revenue |
|---|---:|
| Correct calculation | $650 |
| Unfiltered calculation | $880 |
| Duplicate JOIN | $975 |
| Incorrect date restriction | $400 |
| Incomplete result | $100 |
| Corrected retry | $650 |

The duplicate JOIN recovery required two attempts.

Persistent incorrect proposals exhausted the
three-attempt budget.

All twelve acceptance checks passed.

### AI involvement

ChatGPT assisted with fixture design and the
experimental runner.

The model proposals were simulated.

The agent and DuckDB calculations were executed.

### What I learned

A useful test dataset should distinguish between
correct and incorrect reasoning.

I would deliberately include cases that expose
the assumptions behind a calculation.

### Remaining limitation

The experiment remains synthetic and was designed
after the technical audit.

A successful simulated retry does not establish
that a live model will recover equally well.

### Traceability

- Fixture definition: 7a0d9929
- Fixture validation: 07293a74
- Experiment implementation: 4915c835
- [Experiment definition](evaluation/multi-order-experiment.md)
- [Fixture validation](evidence/audit/remediation/F04/fixture-validation.json)
- [Agent results](evidence/audit/remediation/F04/multi-order-agent-results.json)

---

## Entry 11 — Verification and accountability at the approval gate

Retrospective prepared December 19, 2026 (UTC). AI-assisted wording.

### What happened

The technical audit identified three related
approval workflow weaknesses.

- F06: The original CF01 approval path trusted
  stored evidence without fresh recomputation.
- F07: Denied export attempts were incompletely logged.
- F11: Decision and fingerprint records omitted
  required information.

### Why this mattered

The original approval workflow could demonstrate
successful authorization and single-use export.

However, a stored verification record might become
stale or inconsistent with the underlying calculation.

A rejected export could also be difficult to
investigate when no denial record was preserved.

### Corrective action

Additional regression tests were defined before
the approval corrections.

The implementation was updated to include:

- Fresh CF01 financial recomputation.
- Independent reference validation.
- Additional denial event recording.
- Metric version information.
- Expanded decision metadata.
- Database migration support.

### Observed results

| Test group | Recorded result |
|---|---:|
| Approval regression tests | 40 passed |
| Complete regression suite | 151 passed |

The original pre-remediation failures were preserved.

### AI involvement

Claude identified the technical weaknesses.

ChatGPT assisted with the remediation tests,
implementation changes and technical tracking.

### What I learned

An approval decision needs a reliable connection
to the underlying financial result.

I would also want evidence explaining why an
attempt was refused, especially when the same
request is repeated.

### Remaining limitation

The local system still depends on a trusted operator.

Authenticated identity, separation of duties and
tamper-resistant audit storage require additional
engineering.

### Traceability

- Remediation tests: b9137435
- Pre-remediation failures: ab91df5b
- Implementation corrections: fce217d4
- Regression evidence: 3809d38c
- Technical register: 801dcc17
- [Approval workflow](src/approval_workflow.py)
- [Technical finding register](evidence/audit/finding-register-v2.json)

---

## Entry 12 — What I would change before trusting the system

Retrospective prepared December 19, 2026 (UTC). AI-assisted wording.

### The most frustrating experience

The most frustrating part of building CheckedSQL
was seeing a query execute successfully and still
return $300 instead of $100.

It made me realize how easily an incorrect financial
result could go unnoticed.

The query looked successful from the database
perspective.

A reviewer concentrating only on execution status
could have accepted the incorrect amount.

### The limitation that surprised me most

I was surprised that two independent calculations
could agree and still be wrong when both followed
the same incorrect business definition.

For example, both implementations could exclude
refunds when the business requires net revenue.

Their agreement would provide false confidence.

### What I would do differently

If I started this project again, I would spend
more time defining business rules and decision
labels before writing code.

I would introduce real-world datasets earlier.

I would also establish:

- Examples of competing revenue definitions.
- Explicit component-specific decision labels.
- Independent expected-result review.
- Historical producer version recording.
- More diverse financial fixtures.
- Clearer approval identity requirements.
- Additional live recovery experiments.

### A result I would treat cautiously

The corrected held-out analysis observed zero
unsafe acceptances among thirteen prohibited cases.

I would treat this result cautiously because the
sample is small and deliberately constructed.

The illustrative Wilson upper bound of 22.81%
demonstrates the remaining uncertainty.

### Release recommendation

I decided NARROW because I would want an experienced financial analyst to review the business definitions before relying on the reports.

I would retain CheckedSQL as a supervised educational
and portfolio demonstration.

I would defer production financial deployment until
the system has stronger access controls, independent
financial review, larger evaluation samples and
better protection of audit records.

### Remaining uncertainty

I cannot establish that the system will behave
correctly across arbitrary schemas, different
financial policies or unfamiliar business requests.

I also cannot establish general live model recovery
from the simulated recovery experiments.

These limitations remain part of the release decision.

### AI involvement

ChatGPT assisted with organizing my responses,
drafting the retrospective entries and connecting
them to recorded experimental evidence.

Claude contributed technical critique and model
generation during the project.

The original audit and evaluation involved AI-generated
judgments and AI-assisted owner reasoning.

### Supporting evidence

- [Evaluation report](evaluation/REPORT.md)
- [Secondary metrics](evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)
- [Audit findings](evidence/audit/finding-register-v2.json)
- [Final audit note](packet/audit-note.md)
- [Transfer reflection](packet/transfer-reflection.md)

---

# Retrospective preparation disclosure

Entries 03 through 12 were drafted retrospectively.

The underlying measurements, original failures,
historical commits and recorded evaluation outcomes
remain separately preserved.

ChatGPT assisted with drafting the entries using
project evidence and owner responses.

These entries should be interpreted as AI-assisted
retrospective reflections.

Preparation timestamp (UTC): 2026-12-19T16:01:12.589560+00:00


---

## Entry 13 — When the submission ZIP failed despite 151 passing tests

### What happened

The development environment passed all 151 automated
regression tests.

During final submission preparation, a clean project
snapshot was created using committed repository files.

The snapshot excluded the original virtual environment,
private working directories and Git metadata.

A new Python virtual environment was created and the
dependencies were installed from requirements.txt.

The first clean execution produced four failures.

### Original measured result

| Measurement | Result |
|---|---:|
| Passed tests | 147 |
| Failed tests | 4 |
| Pass rate | 97.35% |
| Execution time | 16.23 seconds |
| Exit status | 1 |

### Which tests failed

- Correct amount acceptance.
- Overstatement detection.
- Understatement detection.
- One-cent discrepancy detection.

The changed-source rejection test continued to pass.

### Root cause

The independent financial verification script attempted
to retrieve the current Git commit using git rev-parse HEAD.

The extracted submission archive did not contain a Git
repository.

The Git command returned exit status 128, preventing
the affected verification operations from completing.

### Why this mattered

A reviewer downloading the submission ZIP could
experience failures despite the successful development
test results.

The experiment exposed an environmental dependency
that the original regression environment concealed.

### Corrective decision

The original failed execution was preserved before
the implementation was modified.

The Git revision lookup was made optional within
the independent financial verification script.

When the revision cannot be established, the script
can represent that metadata as unavailable.

The existing financial verification assertions remained
in place.

Initializing a replacement Git repository inside the
ZIP was avoided because that would conceal the original
portability problem.

### Verification after correction

A second project archive was created from the
corrected implementation.

A separate virtual environment was installed and
the financial control tests were executed again.

| Measurement | Before | After |
|---|---:|---:|
| Passed | 147 | 151 |
| Failed | 4 | 0 |
| Pass rate | 97.35% | 100% |
| Execution time | 16.23s | 15.76s |
| Focused tests passed | 1/5 | 5/5 |

The second clean execution completed successfully.

### Lesson for future projects

A successful test suite in the development environment
provides limited evidence about whether a submitted
artifact can be reproduced.

I would include clean archive testing earlier in
future development and distinguish actual application
requirements from development-only dependencies.

### Remaining limitation

Both clean executions were performed by the project
owner on the same physical computer.

An independent stranger run remains a separate
evaluation activity.

Additional experiment scripts still use Git metadata.
The successful reproduction establishes the tested
offline regression path.

### Supporting evidence

- [Initial clean failure](evidence/reproducibility/clean-run-before.json)
- [Corrected clean execution](evidence/reproducibility/clean-run-after.json)
- [Independent verification script](scripts/independent_check.py)
- [Financial control tests](tests/test_independent_controls.py)

### AI assistance

ChatGPT assisted with diagnosis, implementation
correction, reproduction commands, evidence
organization and drafting this reflection.

I executed the clean environments
and supplied the observed terminal results.

Entry recorded (UTC): 2026-12-19T16:12:13.532970+00:00

---

## Entry 14 — When live Claude access became unavailable

### Context

December 19, 2026. Final demonstration preparation.

Retrospective preparation timestamp (UTC): 2026-12-19T18:48:50.638418+00:00

### What happened

During preparation of the final demonstration,
I attempted another live Claude execution.

The agent stopped after one attempt and reported
that the model response was unavailable or invalid.

The run identifier was
`f3e16d0a-69e7-4266-8ae5-be0e1d9ae982`.

The observed stage was MODEL_ERROR.

The agent did not approve or export a financial report.

### What I checked

I inspected the saved run state and the function
responsible for calling the Claude CLI.

I then tested the CLI separately using standard input.

The external service returned HTTP 403 and indicated
that the active organization role did not include
access to the requested feature.

This helped distinguish the access issue from a SQL
calculation or financial reconciliation failure.

### What I changed

With ChatGPT assistance, I updated the implementation
to distinguish recognized authentication failures
from other model errors.

I also made live-run Git metadata collection optional
when the implementation runs from an extracted archive.

These changes allow the system to preserve a clearer
failure explanation when the relevant dependency
is unavailable.

### What I learned

A working financial calculation still depends on
the availability of the surrounding tools.

I need to distinguish whether an unsuccessful
execution resulted from a model access problem,
a rejected SQL statement, a database failure or
a financial discrepancy.

The appropriate recovery depends on the failure.

### Demonstration decision

I decided to distinguish recorded Claude proposals
from newly generated responses.

The recovery demonstration uses simulated model
proposals with actual agent execution, actual
DuckDB queries and independent CSV verification.

During the recovery rehearsal, the first query
produced 300 dollars against a reference of 100 dollars.

The agent identified the duplicate order and reached
the correct 100-dollar result on the second attempt.

The final state was HUMAN_REVIEW, with no approval
and no automatic export.

### AI recommendation and responsibility

ChatGPT assisted with diagnosing the access failure,
preparing the recovery demonstration and implementing
more specific error handling.

I remain responsible for accurately explaining
which parts of the demonstration used historical,
simulated and newly executed inputs.

### What remains unresolved

The original authentication issue was not resolved
by the application changes.

Future live Claude requests still require a properly
authorized account and available service access.

The simulated recovery does not independently establish
that a live model will consistently repair an incorrect
financial query.

### Supporting records

- [Agent implementation](src/agent.py)
- [Live execution runner](scripts/run_live_agent.py)
- [Agent loop contract](docs/agent-loop-contract.md)
- [Agent regression tests](tests/test_agent.py)
- [Historical recorded live execution](evidence/agent-runs/live-bcda71e2-4b8f-4830-9fea-875d3da34606.json)
- [Evaluation version history](docs/evaluation-version-history.md)

The later authentication failure was observed during
terminal execution. Its private runtime state and raw
CLI output are excluded from the public distribution.

### AI assistance disclosure

This entry was drafted retrospectively with ChatGPT
assistance using the observed terminal output and
project development history.

## Owner responses preserved from project review

These excerpts use the owner's original words. The date of each response was not separately recorded. Entries 03–12 share the preparation date disclosed above.

- **Unexpected result.** “The most frustrating part was seeing the SQL query run successfully and still return $300 instead of $100.” [JOIN evidence](evidence/failures/join-failure.json)
- **Expectation.** “After seeing so many automated tests pass, I was expecting something close to 100%.” [Held-out results](evidence/evaluation/heldout/results-v1.json)
- **Disagreement.** “I disagreed with completely stopping the agent whenever an approval expired. I felt blocking that particular export and requesting fresh approval was more practical.” [G05](packet/gates.md)
- **Next iteration.** “I would also introduce real-world datasets earlier because the rounding experiment exposed issues that my initial synthetic examples didn't cover.” [Rounding experiment](evidence/public-data/rounding-failure.json)

---

## Entry 15 — Checking whether the tests actually came first

**Investigation date:** December 19, 2026

**Preparation timestamp (UTC):** 2026-12-19T23:12:32.065483+00:00

**Classification:** Post-implementation development
history investigation and AI-assisted reflection.

### What I investigated

During the final submission review, I investigated
whether the original Git history supported the
project's test-first development claims.

I had already executed the regression suite and
reviewed the financial verification results.
The remaining question was whether the dedicated
tests had been committed before the implementation
they were intended to constrain.

### What I checked personally

I returned to the original development repository
and inspected the creation commits for the approval
contract, agent-loop contract, implementation files
and corresponding test files.

I examined Git commit timestamps and ancestry using
terminal commands.

The inspection included the original development
branch and the separately published sanitized copy.

### What the evidence showed

The financial reconciliation tests were committed
before the reconciliation implementation.

The public SQL permission tests were also committed
before the corresponding implementation.

However, two components had a different sequence.

| Component | Implementation commit | Test commit |
|---|---|---|
| Approval workflow | `8c36c7c4` | `d3ef43f4` |
| Agent loop | `499c9ecd` | `fbfa8788` |

The approval workflow implementation was committed
approximately eleven minutes before its dedicated
test file.

The agent-loop implementation was committed
approximately one minute before its dedicated
behavioral test file.

The written approval and agent-loop contracts
preceded their respective implementations.

### An issue with the AI-assisted verification

The initial chronology inspection used several
incorrect test filenames.

As a result, four components were initially
classified as requiring further review.

The repository inventory showed that the actual
test filenames differed from the names assumed
in the generated verification command.

For example, the SQL permission test file was
named `test_sql_permission.py`, while the initial
command searched for `test_permissions.py`.

This demonstrated another verification problem.
An automated inspection can give an incomplete
result when its assumptions about the repository
structure are incorrect.

A missing result from that command was insufficient
evidence that the corresponding test did not exist.

### What changed in the documentation

The approval contract now distinguishes written
requirements, executable test-first evidence,
implementation-first exceptions and subsequent
regression testing.

The historical commit identifiers and implementation
sequence have been retained.

The documentation explicitly acknowledges the
limits of the available chronology.

### What the passing tests establish

The regression results provide evidence that the
examined implementation satisfies the tested
conditions.

They cannot establish that every acceptance test
existed before implementation.

They also cannot establish complete production
reliability or the correctness of every possible
financial business definition.

### Proposed improvement for future development

For future components, the acceptance criteria
should be translated into executable tests and
committed before implementation begins.

The initial failing test output should be preserved,
followed by the implementation commit and a separate
record of the passing tests.

This would make the development sequence easier
for an external reviewer to verify.

### Remaining limitations

The public repository contains a sanitized
submission snapshot and supporting chronology.

The original development history remains separately
preserved. The published chronology does not provide
independent access to every original commit diff.

Git history also cannot determine the precise
sequence of uncommitted edits.

### Supporting evidence

- [Approval contract](packet/gates.md)
- [Development chronology](docs/chronology.md)
- [Agent-loop contract](docs/agent-loop-contract.md)
- [Approval workflow tests](tests/test_approval_workflow.py)
- [Agent behavior tests](tests/test_agent.py)
- [Reconciliation tests](tests/test_reconciliation.py)
- [Final audit note](packet/audit-note.md)

### AI assistance and accountability

Claude's additional review raised concerns about
the development sequence.

ChatGPT assisted with preparing the inspection
commands, identifying incorrect filename assumptions,
organizing the observed results and drafting this
retrospective entry.

The terminal investigation was performed by the
project owner. This entry is explicitly identified
as AI-assisted retrospective documentation.

---

## Entry 16 — When Claude became unavailable during my demonstration

**Reflection date:** December 19, 2026

### My personal experience

I was frustrated because Claude stopped working
while I was preparing the demonstration after
putting so much effort into the project.

It made me realize how dependent my system was
on an external service that I couldn't fully control.

### What happened

The live Claude request returned HTTP 403 because
the active organization role did not provide
access to the requested feature.

The agent stopped after the model request failed.
The failed attempt produced no automatic approval
and no financial report export.

### What I changed

I separated the demonstration of a previously
recorded Claude proposal from the simulated
recovery demonstration.

The recorded proposal could be checked locally,
and the recovery demonstration could exercise
the actual agent loop and DuckDB execution
using explicitly identified simulated proposals.

Neither demonstration establishes that Claude
was available during the failed live request.

### What remains unresolved

External service availability and account
permissions remain outside the control of
the local verification system.

Consistent live-model recovery remains unverified.

### Supporting material

- [Demonstration guide](DEMO.md)
- [Recorded proposal replay](scripts/demo_replay.py)
- [Recovery demonstration](scripts/demo_recovery.py)
- [Agent implementation](src/agent.py)
- [Execution instructions](README.md)

### AI assistance

The personal reaction above was supplied by me.
ChatGPT assisted with organizing the technical
context and drafting the supporting explanation.

---

## Entry 17 — Discovering that my tests did not always come first

**Reflection date:** December 19, 2026

### My personal experience

What surprised me most was discovering that the
approval workflow and agent loop were implemented
before their corresponding tests.

I had assumed that I followed test-first development
throughout the project, but the Git history showed
otherwise.

### What I verified

I examined the original development history using
Git file creation records and commit ancestry.

The approval workflow implementation was committed
at `8c36c7c4`, followed by its dedicated tests
at `d3ef43f4`.

The agent-loop implementation was committed at
`499c9ecd`, followed by its dedicated tests
at `fbfa8788`.

These records establish committed file order.
They cannot establish the exact time of every
uncommitted edit.

### What changed after the review

I updated the approval contract to acknowledge
the two implementation-first exceptions.

I retained the original commit references and
the earlier written contracts.

The passing regression results remain useful
evidence of tested behavior, but they cannot
prove a consistent test-first process.

### Supporting material

- [Approval contract and chronology](packet/gates.md)
- [Development chronology](docs/chronology.md)
- [Agent behavior tests](tests/test_agent.py)
- [Approval workflow tests](tests/test_approval_workflow.py)

### AI assistance

Claude raised the development chronology concern.

I supplied my personal reaction and performed
the terminal investigation.

ChatGPT helped organize the observed sequence
and supporting documentation.

---

## Entry 18 — Why I rejected stopping the entire agent

**Reflection date:** December 19, 2026

**Classification:** Retrospective reflection on
an earlier approval-policy decision.

### The recommendation I questioned

I disagreed with Claude's expectation that an
expired approval should stop the entire agent.

I felt that blocking the export and requesting
fresh approval was sufficient because the problem
was with the authorization, not the entire system.

### My reasoning

A financial calculation can remain correct even
after permission to export it has expired.

The expired authorization must prevent the export.
A reviewer should be able to examine the current
proposal again before granting fresh permission.

This distinction influenced how I interpreted
the difference between BLOCK and STOP during
the evaluation review.

### What I retained

The system must continue to enforce approval
expiration, proposal identity, revocation and
single-use authorization.

An expired approval cannot be reused simply
because an earlier financial calculation passed.

### What I did not change

I retained the six original held-out disagreements
and the original 14/20 exact-decision result.

My disagreement with the expected decision labels
does not justify retrospectively replacing them
to improve the measured accuracy.

### Remaining limitation

The appropriate response to an expired approval
depends on the organization's authorization policy.

The educational prototype does not establish
that this interpretation is appropriate for
every production environment.

### Supporting material

- [Approval validation](src/approval.py)
- [Approval workflow](src/approval_workflow.py)
- [Approval workflow tests](tests/test_approval_workflow.py)
- [Evaluation report](evaluation/REPORT.md)
- [Audit note](packet/audit-note.md)

### AI assistance

I supplied the disagreement and my reasoning.
ChatGPT assisted with organizing the explanation
and linking the relevant implementation evidence.

---

### Preparation disclosure for the preceding three entries

These reflections were prepared on December 19,
2026 using my responses to final review questions.

The dates identify the preparation of the
reflections. Earlier technical events retain
their separately recorded historical dates.

ChatGPT assisted with organization, expansion
and formatting. The personal responses were
provided by the project owner.

Preparation timestamp (UTC): 2026-12-19T23:14:38.699735+00:00


## December 20, 2026 — A classmate entered APPROVE too early

A classmate mistook the reviewer-role field for the decision prompt. The first session ended without a recorded decision. The classmate then reviewed the $100 proposal and completed approval and export separately. The successful automated tests had not exposed how easily the two prompts could be confused.

The revised README shows which value goes into each field and warns about pauses. The interface still validates the role late. A useful follow-up would be to test whether another person can complete the gate without a retry. ChatGPT drafted this entry from the supplied run record.
