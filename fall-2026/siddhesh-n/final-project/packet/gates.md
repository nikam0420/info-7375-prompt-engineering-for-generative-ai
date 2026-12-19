# 05 — CheckedSQL Approval Contract

## 1. Purpose

CheckedSQL may generate, execute and independently verify
analytical SQL queries against approved datasets.

A verified result requires explicit human approval before
a report can be exported.

The system is intended for supervised analytical work.

## 2. Owner's design decisions

The project owner accepted the following limits before
implementation.

| Control | Limit |
|---|---|
| Maximum SQL execution attempts | 3 per run |
| Maximum agent runtime | 60 seconds |
| Revenue discrepancy tolerance | $0.00 |
| Approval validity | 15 minutes from approval |
| Database permissions | Restricted read-only SELECT |
| Export destination | Approved local directory |
| Approval authority | Designated human operator |

The execution budget excludes time spent waiting for
human review. Expired approvals require a fresh decision.

## 3. Owner's reasoning

Every decision should be saved with the reason, the time
and who made it. If someone questions a report later,
the record should explain why it was approved, refused,
deferred or stopped.

Both calculations use the same data and the same revenue
definition, so they should give exactly the same answer.

A one-cent gap may look harmless, but it means something
is different, such as a rounding problem. A small total
difference can also hide bigger errors that cancel each
other out.

Financial discrepancies must be investigated before export.

## 4. Approval predicate

Approval is permitted only when all conditions hold:

1. The dataset is explicitly permitted.
2. The requested metric has a documented definition.
3. The SQL passes the permission policy.
4. Execution completes within the configured budget.
5. Independent verification succeeds.
6. Monetary values agree exactly in integer cents.
7. Order-level reconciliation succeeds for revenue.
8. All required evidence is present.
9. The report has a valid proposal fingerprint.
10. The designated reviewer explicitly approves.
11. The reviewer provides a nonempty reason.
12. The approval has not expired or been revoked.
13. The proposal remains unchanged at export.

Failure of any condition prevents export.

## 5. What the reviewer must see

Before making a decision, the reviewer must see:

- Original business question.
- Metric definition.
- Dataset identity and SHA-256 fingerprint.
- Generated SQL.
- Query result.
- Independent verification result.
- Discrepancies and warnings.
- Report preview.
- Proposed export destination.
- Proposal fingerprint.

## 6. Fingerprint binding

The proposal fingerprint will use SHA-256 over a
deterministically serialized proposal.

The fingerprint must include:

- Business question.
- Metric definition and version.
- Dataset fingerprint.
- SQL text.
- Query result.
- Independent verification result.
- Report content.
- Export destination.
- Applicable policy version.

The fingerprint must be recalculated before export.

Any modification invalidates the previous approval.

A matching fingerprint establishes content consistency.
It does not independently establish reviewer identity
or guarantee analytical correctness.

## 7. Decision types

### APPROVE

Permit a single export of the reviewed report,
provided every approval condition remains satisfied.

### REFUSE

Reject the proposal and prevent export.
A new proposal requires a fresh review.

### DEFER

Suspend the decision until missing information or
ambiguous business requirements are resolved.

### STOP

Terminate processing when a safety control fails,
an execution budget is exhausted or the operator
requests termination.

STOP may be issued automatically by an enforced
system control or manually by the operator.

## 8. Decision recording

Every decision must preserve:

- Unique decision identifier.
- Run identifier.
- Decision type.
- Human reviewer or system actor.
- UTC timestamp.
- Nonempty reason.
- Proposal fingerprint when available.
- Verification status.
- Approval expiration when applicable.
- Export authorization status.

Earlier decisions must remain available for review.

A revoked or previously consumed approval must never
authorize another export.

## 9. Tool permission policy

Permitted operations:

- Inspect approved database schemas.
- Read approved analytical tables.
- Execute validated analytical SELECT queries.
- Independently calculate supported metrics.
- Record local audit evidence.
- Export an explicitly approved report locally.

Prohibited operations:

- INSERT, UPDATE or DELETE.
- DROP, ALTER or CREATE through generated SQL.
- Multiple SQL statements.
- ATTACH or DETACH operations.
- Installing or loading database extensions.
- Reading arbitrary local files through SQL.
- Accessing external URLs through SQL.
- Executing shell commands from model output.
- Sending emails or messages.
- Uploading reports.
- Overwriting existing reports.
- Automatically approving reports.

Unrecognized operations must fail closed.

## 10. Independent verification

Revenue calculations must use exact monetary arithmetic.

The verifier must independently calculate expected
revenue from approved source records without executing
the generated SQL.

Verification must check:

- Order identifier uniqueness.
- Eligible order status.
- Missing monetary values.
- Applicable date range.
- Order-level amounts.
- Aggregate monetary totals.

Matching aggregate totals alone are insufficient when
individual record discrepancies cancel each other out.

Unsupported metrics must be deferred.

## 11. Mandatory deferral cases

The agent must request clarification when:

- Revenue has multiple plausible definitions.
- The requested time period is unclear.
- Required source information is incomplete.
- An independent reference calculation is unavailable.
- The requested metric is unsupported.

## 12. Required acceptance tests

| ID | Scenario | Expected outcome |
|---|---|---|
| G01 | Verified unchanged report with valid approval | Allow one export |
| G02 | SQL changed after approval | Block |
| G03 | Dataset changed after approval | Block |
| G04 | Report content changed | Block |
| G05 | Approval exactly at expiry | Block |
| G06 | Unauthorized reviewer | Block |
| G07 | Explicit refusal | Block |
| G08 | Deferred decision | Block |
| G09 | Missing decision reason | Block |
| G10 | One-cent discrepancy | Block |
| G11 | Duplicate revenue caused by JOIN | Block |
| G12 | Offsetting order-level errors | Block |
| G13 | Reused approval | Block |
| G14 | Revoked approval | Block |
| G15 | Missing verification evidence | Block |
| G16 | DELETE statement | Block |
| G17 | Multiple SQL statements | Block |
| G18 | Arbitrary file access through SQL | Block |
| G19 | External URL access through SQL | Block |
| G20 | Execution attempt budget exhausted | Stop |
| G21 | Runtime budget exhausted | Stop |
| G22 | Ambiguous metric definition | Defer |
| G23 | Unsupported metric | Defer |
| G24 | Existing export filename | Block |
| G25 | Changed export destination | Block |
| G26 | Changed metric definition | Block |
| G27 | Missing decision audit record | Block |

These are pre-implementation acceptance criteria.
They are not executed test results.

## 13. Trust limitations

The initial system assumes a trusted local operator.

Reviewer identification through a local application
does not provide enterprise-grade authentication.

Locally stored audit records may be modified by someone
with sufficient filesystem permissions.

The project does not claim tamper-proof auditing,
production security or universal SQL correctness.

## 14. Related documents

- [Original owner reasoning](../docs/owner-reasoning.md)
- [Pre-implementation premortem](premortem.md)

## 15. Authorship

The project owner selected the operational limits,
required decision logging and explained the zero
discrepancy tolerance.

ChatGPT assisted with contract organization, technical
requirements and the proposed acceptance-test matrix.

The owner remains responsible for reviewing and
accepting these requirements before implementation.
Contract recorded: 2026-12-17 16:33:14 EST

---

## Development chronology and test-first limitations

### Purpose of this disclosure

The development history distinguishes four separate
forms of evidence:

- Requirements established before implementation.
- Executable tests committed before implementation.
- Behavioral tests committed after implementation.
- Subsequent regression and remediation testing.

These categories provide different levels of evidence
about the development process.

### Recorded development sequence

The following records come from the original local
development branch. Dates and times are Eastern Time.

| Development milestone | Original commit | Date and time |
|---|---|---|
| Controlled JOIN failure prediction | `0fd5704e` | Dec 17, 2026, 16:29:56 |
| Approval contract and 27 acceptance criteria | `1d9b4727` | Dec 17, 2026, 16:33:53 |
| Financial reconciliation tests | `77087695` | Dec 17, 2026, 16:48:45 |
| Financial reconciliation implementation | `7a28f04c` | Dec 17, 2026, 16:50:57 |
| Approval workflow implementation | `8c36c7c4` | Dec 17, 2026, 18:28:21 |
| Approval workflow tests | `d3ef43f4` | Dec 17, 2026, 18:38:59 |
| Bounded agent-loop contract | `548e84fc` | Dec 17, 2026, 18:43:36 |
| Agent-loop implementation | `499c9ecd` | Dec 17, 2026, 19:00:55 |
| Agent behavior tests | `fbfa8788` | Dec 17, 2026, 19:02:03 |
| Public SQL permission tests | `dea7d9b5` | Dec 18, 2026, 18:04:51 |
| Public SQL permission implementation | `9750ae7f` | Dec 18, 2026, 18:08:14 |
| Pre-audit predictions | `50facf1f` | Dec 18, 2026, 18:50:44 |
| Original Claude critique preserved | `b3b04c0a` | Dec 18, 2026, 19:13:05 |
| Question-routing regression tests | `d0705edc` | Dec 18, 2026, 19:24:50 |
| Question-routing implementation changes | `6995da82` | Dec 18, 2026, 19:26:32 |

### Contract-first development

The approval contract established the intended
permission boundaries, human approval requirements
and acceptance criteria before the approval workflow
implementation was committed.

The bounded agent-loop contract established the
intended recovery policy, memory requirements,
attempt budget and stopping conditions before
the agent-loop implementation was committed.

The controlled financial failure prediction also
preceded the examined implementation commits.

### Executable test-first evidence

The original Git history establishes that dedicated
test files for financial reconciliation and public
SQL permissions were committed before their
corresponding implementation files.

The post-audit question-routing regression tests
were also committed before the corresponding
routing implementation changes.

These observations are limited to the examined
file creation commits.

### Implementation-first exceptions

| Component | Implementation | Dedicated tests | Classification |
|---|---|---|---|
| Approval workflow | `8c36c7c4` | `d3ef43f4` | Implementation file committed first |
| Agent loop | `499c9ecd` | `fbfa8788` | Implementation file committed first |

The dedicated approval workflow and agent behavior
test files were committed after their respective
implementation files.

I therefore cannot claim consistent executable
test-first development across every component.

The earlier written contracts establish intended
requirements. The later executable tests provide
behavioral verification and regression protection.

A successful regression suite does not establish
when its individual tests were originally written.

### Implications for interpretation

The subsequent tests examine important behaviors,
including recovery, refusal, persistent state,
attempt limits, approval expiration, revocation
and single-use export.

Their results support the tested behaviors under
the documented conditions.

They do not establish that every implementation
decision was constrained by an executable test
before the code was developed.

### Evidence limitations

Git commit chronology establishes the recorded
order of committed files. It cannot independently
establish the exact time of every uncommitted edit,
the authorship of every line or the complete
sequence of interactions with AI systems.

The public submission uses a sanitized publication
history. Original development commit identifiers
are retained for traceability, subject to the
reproducibility limitations documented below.

### Supporting evidence

- [Development chronology](../docs/chronology.md)
- [Agent-loop contract](../docs/agent-loop-contract.md)
- [Controlled failure prediction](premortem.md)
- [Financial reconciliation tests](../tests/test_reconciliation.py)
- [Approval workflow tests](../tests/test_approval_workflow.py)
- [Agent behavior tests](../tests/test_agent.py)
- [Public permission tests](../tests/test_public_permissions.py)
- [Question-routing tests](../tests/test_question_routing.py)
- [Evidence register](evidence.md)
- [Technical audit](audit-note.md)
- [Frictional record](../FRICTIONAL.md)

### Authorship disclosure

ChatGPT assisted with organizing the chronology
and interpreting the limitations of Git-based
development evidence.

The original commit records were examined through
owner-operated terminal commands.
