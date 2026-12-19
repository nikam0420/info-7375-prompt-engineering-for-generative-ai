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
