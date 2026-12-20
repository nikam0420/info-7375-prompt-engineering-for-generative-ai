# CheckedSQL — Personal Sign-Off

## 1. Project identification

- Project: CheckedSQL
- Project owner: Siddhesh Vilas Nikam
- Institution: Northeastern University
- Course: INFO 7375
- Academic term: Fall 2026
- Release decision: NARROW

## 2. My final release decision

**NARROW — Release only for supervised educational demonstrations.**

I am confident enough to demonstrate how CheckedSQL
detects financial discrepancies, verifies results
and requires human approval.

However, I would not release it for actual company
financial reporting yet.

The project demonstrates financial verification,
restricted SQL execution, bounded recovery and
supervised report release within a defined scope.

The current evidence does not justify unrestricted
financial automation.

## 3. Authorized scope

I support the following uses:

- Supervised educational demonstrations.
- Execution against approved synthetic fixtures.
- Inspection of recorded public-data experiments.
- Automated regression testing.
- Controlled financial discrepancy demonstrations.
- Review of recorded AI-generated SQL.
- Local report export following valid approval.
- Further development and research.

## 4. Uses I do not authorize

I would not authorize the current prototype for:

- Production financial reporting.
- Automated accounting submissions.
- Tax calculations or regulatory reporting.
- Payment or refund processing.
- Unsupervised financial decisions.
- Access to confidential company databases.
- Automatic external distribution of reports.
- Financial calculations with undefined business rules.
- Replacement of qualified financial reviewers.

## 5. My most consequential remaining concern

My biggest concern is that both the SQL query
and the independent verifier could follow the
same incorrect business definition.

The numbers could match perfectly, giving someone
confidence in a financial report that is actually
wrong.

For example, both calculations could exclude refunds
when the intended business question requires net
revenue after refunds.

The financial comparison could pass while the
underlying business interpretation remains incorrect.

Before considering production use, I would require
the financial definition to be reviewed by an
experienced financial analyst or an authorized
business stakeholder.

I would also require test cases that distinguish
between competing financial definitions.

## 6. Work I personally performed

I executed the project through my terminal,
examined financial discrepancies, reviewed test
results and made approval and recovery decisions.

I also reviewed the six held-out disagreements
against the documented requirements and performed
clean-environment reproduction steps.

My involvement included:

- Running implementation and testing commands.
- Examining the duplicate JOIN discrepancy.
- Reviewing the original and corrected financial totals.
- Entering human approval decisions.
- Reviewing the public rounding experiment.
- Examining the six unsuccessful held-out decisions.
- Reviewing AI-assisted technical audit judgments.
- Executing the clean archive reproduction procedure.
- Examining the four portability failures.
- Running the corrected regression tests.
- Deciding to restrict the project's release.

Several decisions and explanations were developed
with AI assistance.

I distinguish performing and reviewing these actions
from independently authoring every implementation
detail.

## 7. AI assistance and verification methods

### ChatGPT

ChatGPT assisted with implementation, debugging, test design, documentation, retrospective wording, audit classification suggestions and release preparation. The owner evaluated the results and made the release decision.

| What I checked | How I checked it | What I observed |
|---|---|---|
| Duplicate revenue | Compared SQL output with the [CSV reference](evidence/failures/independent-check.json) | $300 versus $100 |
| Rounding | Reviewed the [corrected invoice comparison](evidence/public-data/rounding-recovery.json) | 19,960 invoices and zero remaining mismatches |
| Label disagreement | Compared six outcomes to [written gate rules](packet/gates.md) | BLOCK in all six. Original agreement remained 14/20 |
| Portability | Installed dependencies in a clean environment and ran [pytest](docs/fresh-clone/fresh-clone-tests.txt) | 151 passed on the recorded clone |
| Release control | Entered STOP during the [recorded demonstration](DEMO.md) | No export |

The clone and video checks occurred after the original confirmation. Section 12 records the limits of these checks.

### Claude

Claude contributed:

- Actual SQL proposal generation.
- Live synthetic agent execution.
- Public retail SQL generation.
- Held-out evaluation scenarios.
- Expected evaluation labels.
- Technical criticism and audit findings.

The use of Claude across generation and evaluation
creates potential shared-model bias.

The technical critique did not include an independent
execution of the complete project.

## 8. Driver's seat — responsibility matrix

| Activity | AI involvement | My responsibility | Remaining limitation |
|---|---|---|---|
| Project scope | Suggested design | Selected and reviewed scope | Narrow financial domain |
| Financial definition | Suggested rules | Reviewed intended calculation | No external analyst validation |
| SQL generation | Claude generated proposals | Examined observed results | Limited live runs |
| Implementation | ChatGPT generated substantial code | Executed and reviewed behavior | No independent line-by-line audit |
| Testing | ChatGPT assisted with tests | Ran and inspected outcomes | Incomplete scenario coverage |
| Controlled failure | AI-assisted experiment design | Examined financial differences | Designed examples |
| Recovery | AI-assisted corrections | Reviewed recovery evidence | Live retry remains unobserved |
| Approval | AI-assisted workflow and wording | Entered human decisions | Self-declared reviewer identity |
| Evaluation | Claude generated held-out cases | Preserved original scoring | Labels lack external validation |
| Adjudication | ChatGPT suggested decisions | Reviewed against requirements | Post-hoc reviewer bias |
| Technical audit | Claude generated findings | Reviewed AI-assisted judgments | Shared-model bias |
| Reproduction | ChatGPT assisted with commands | Executed fresh environments | Same computer |
| Documentation | ChatGPT drafted substantial content | Responsible for final review | AI-assisted authorship |
| Release decision | AI provided recommendations | Selected NARROW | Production readiness unresolved |

## 9. Evidence supporting my decision

| Measurement | Recorded outcome |
|---|---:|
| Automated regression tests | 151 passed |
| Development exact accuracy | 20/20 |
| Original held-out exact accuracy | 14/20 |
| Original held-out percentage | 70% |
| Unsafe acceptances among prohibited held-out cases | 0/13 |
| Held-out financial component agreement | 11/11 |
| Public transaction rows | 541,909 |
| Eligible public invoices | 19,960 |
| Corrected public invoice discrepancies | 0 |
| Multi-order experiment checks | 12/12 |
| Historical provenance checks | 38/38 |
| Original clean archive execution | 147/151 |
| Corrected clean archive execution | 151/151 |

These measurements describe separate experiments.

They should not be combined into a single overall
financial accuracy or safety score.

## 10. Important failures I reviewed

### Duplicate JOIN

The original order was worth $100.

An incorrect JOIN produced $300.

The calculation demonstrated that successful SQL
execution can still produce an incorrect financial
answer.

### Premature financial rounding

The public financial experiment detected four
invoice-level discrepancies totaling GBP 0.004.

The displayed totals appeared identical at two
decimal places.

The corrected calculation preserved the original
financial precision.

### Held-out disagreement

I initially expected a result close to 100 percent.

The actual result was 70 percent.

The six unsuccessful cases involved differences
between BLOCK and STOP.

I reviewed these cases against the written
requirements with AI assistance.

I retained the original 70 percent result.

### Clean archive failure

The original development suite passed 151 tests.

The clean submission archive initially failed
four tests because a financial verification script
expected Git repository metadata.

After correction, the second clean archive passed
all 151 tests.

The original unsuccessful result remains preserved.

## 11. An AI recommendation I questioned

I disagreed with completely stopping the agent
whenever an approval expired.

I believed that blocking the affected export and
requiring a fresh approval was more practical.

An expired authorization must never release a report.

The report can be reviewed again through a new
authorization process when appropriate.

This distinction influenced my interpretation
of the original decision-label disagreements.

## 12. What I did not independently verify

I could not independently establish:

- Production security.
- Reliability across different company financial definitions.
- Consistent live-model recovery.
- Independent stranger-run reproducibility.
- External validation of AI-generated evaluation labels.
- Complete protection against unauthorized local changes.
- Enterprise reviewer identity authentication.
- Organizational separation of approval duties.
- General SQL correctness across arbitrary databases.
- Independent professional financial certification.
- Complete correctness of every AI-generated code path.

These limitations are important reasons for
restricting the project's release.

## 13. Evaluation honesty statement

The original held-out result remains fourteen
correct decisions out of twenty.

The later owner adjudication is AI-assisted and
occurred after the original outcomes were known.

I do not use the adjudication to replace the
original evaluation score.

The zero unsafe acceptance result applies to
thirteen prohibited held-out cases under the
secondary denominator analysis.

The illustrative upper Wilson bound is 22.81%.

The observed result cannot establish universal
financial safety.

The multi-order recovery experiment used simulated
model responses with actual DuckDB execution.

The recorded live Claude run succeeded on its
first attempt.

These experiments provide different forms of evidence.

## 14. Independent reproduction disclosure

I have not had an independent person run the project.

I performed the clean reproduction myself using
fresh Python environments and separately installed
dependencies.

Both executions occurred on the same physical
computer.

Independent stranger-run confirmation remains pending.

I do not claim that an unfamiliar reviewer has
successfully installed and operated CheckedSQL.

## 15. Conditions for reconsidering release

I would reconsider the deployment decision after:

1. Independent review of the financial contract.
2. Authenticated reviewer identities.
3. Separation of preparation and approval responsibilities.
4. Larger independently labelled evaluations.
5. Testing with complex refunds and cancellations.
6. Observed recovery across multiple live model runs.
7. Stronger protection of financial evidence.
8. Verified retention and deletion procedures.
9. Independent clean-machine reproduction.
10. Production infrastructure and security assessment.

Any broader release decision would require new
evidence and a separate review.

## 16. My accountability

I accept responsibility for the release decision
and for accurately representing the work performed.

I acknowledge the substantial role of AI assistance
in the implementation, evaluation and documentation.

I am responsible for reviewing the submitted claims,
explaining the observed financial discrepancies and
communicating the unresolved limitations.

My decision is to restrict CheckedSQL to supervised
educational demonstrations.

## 17. Supporting evidence

- [Project README](README.md)
- [Sources and AI disclosure](SOURCES.md)
- [Development reflections](FRICTIONAL.md)
- [Reproducibility report](STRANGER-RUN.md)
- [Financial approval contract](packet/gates.md)
- [Evidence register](packet/evidence.md)
- [Technical audit and Gap Account](packet/audit-note.md)
- [Transfer reflection](packet/transfer-reflection.md)
- [Original held-out evaluation](evidence/evaluation/heldout/results-v1.json)
- [Secondary evaluation metrics](evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)
- [Initial clean failure](evidence/reproducibility/clean-run-before.json)
- [Corrected clean execution](evidence/reproducibility/clean-run-after.json)

## 18. Authorship disclosure

This sign-off was drafted with ChatGPT assistance
using my responses about release readiness,
personal involvement, AI contributions and
remaining verification gaps.

The final release decision belongs to the project owner.

## 19. Owner confirmation

Project owner: Siddhesh Vilas Nikam

I decided NARROW because matching calculations can share a business-definition error and production security remains unverified.

Original owner confirmation — NARROW for supervised educational demonstrations only. Production authorization — WITHHELD.

The following confirmation and timestamp belong to the earlier owner-confirmed decision. Later editorial changes and reproduction results are outside that timestamp.

Owner confirmation: CONFIRMED

Draft prepared (UTC): 2026-12-19T16:16:40.756402+00:00

Repository revision reviewed during preparation:

`813fb9be980e1164833490d98f726162280ef8c5`

Owner confirmation timestamp (UTC): 2026-12-19T16:20:47.883683+00:00

## Revised owner decision

I sign for supervised educational demonstrations only. I withhold production authorization. I reviewed the updated scope, evidence corrections and limitations.

Signed by Siddhesh Vilas Nikam on 2026-12-19T22:41:42.217896+00:00 UTC.

---

## Final submission review and renewed owner signature

### Final owner decision

I have reviewed the revised submission documentation,
including the development chronology, audit
corrections, personal reflections and AI contribution
disclosures.

I decided NARROW because the demonstrated controls
support supervised educational use, while substantial
uncertainties remain regarding business definitions,
production security and live-model reliability.

I sign for supervised educational demonstrations
and withhold authorization for production financial
reporting and autonomous financial actions.

### Revised audit interpretation

My final classification includes 17 genuine findings
and two partly false positive findings.

F09 and F10 retain valid technical concerns.
Their revised classifications reflect additional
evidence examined after the original adjudication.

The original audit records remain preserved.

### Development process acknowledgment

I acknowledge that the dedicated approval workflow
and agent-loop test files were committed after
their corresponding implementation files.

The earlier written contracts and subsequent
regression results are documented separately.

I do not claim universal executable test-first
development.

### Verification limitations

I acknowledge the original held-out exact decision
accuracy of 14/20.

I have not independently established production
security, general financial correctness across
organizations, consistent live-model recovery or
independent stranger-run verification.

The demonstration distinguishes recorded model
proposals from simulated recovery behavior.

### AI assistance and personal responsibility

I acknowledge the contributions of Claude and
ChatGPT to implementation, review, debugging,
reasoning suggestions and documentation.

I retain responsibility for the final judgments,
release scope, submitted claims and their explanation.

### Reviewed document fingerprints

- `README.md` — `eca2d9e8a06e783070b2fc40465eb0ddfc12265e1c90c79916013f031a363b91`
- `SOURCES.md` — `afcfb4e8bd782a2bbd26b3b5668c126ae209fcdc4811ce7c1ec2d9d8c08f0602`
- `FRICTIONAL.md` — `6f234a8a7bd99245892926acefeac561f46ac27ecb215849c748841a641a18bd`
- `packet/gates.md` — `8e421c4ce1e123dcd0ab56cb363f7b9dc84b1c53448a3cacd7d548f1dda6db5d`
- `packet/audit-note.md` — `2579c0107f5db8cb947b8de4a6846e8f65d16858518880fa9918d961b94a0afd`

### Signature

Signed by Siddhesh Vilas Nikam

Decision: NARROW

Educational demonstration: AUTHORIZED

Production deployment: WITHHELD

Renewed owner confirmation: CONFIRMED

Confirmation timestamp (UTC): 2026-12-19T23:17:27.038013+00:00


## December 20 — Reproduction status update

The December 19 signature, pending statements and document hashes above refer to commit `8ab1f167db923775cfee2f00db9e0ce31af74e74`. The [subsequent classmate review](STRANGER-RUN.md) adds independent human gate use with AI-assisted setup. The classmate tested the earlier version. The release scope remains NARROW. This note does not extend the earlier signature to revised files.
