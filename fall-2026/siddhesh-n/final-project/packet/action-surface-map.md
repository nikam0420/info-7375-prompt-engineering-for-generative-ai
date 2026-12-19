# CheckedSQL — Action Surface Map

## 1. Purpose

This document identifies the actions available to
CheckedSQL, their authorization requirements and
the consequences of incorrect execution.

Technical capability and authorization are evaluated
separately.

## 2. Actors

| Actor | Responsibility |
|---|---|
| Project owner | Financial definition and release decisions |
| Claude | SQL proposal generation |
| Agent controller | Routing, execution and recovery |
| Permission validator | SQL authorization |
| DuckDB worker | Restricted query execution |
| Reference calculator | Independent financial calculation |
| Reconciliation engine | Transaction-level comparison |
| Approval workflow | Decision validation and local export |

## 3. Action inventory

| Action | Authorization | Control | Consequence of failure |
|---|---|---|---|
| Receive question | Local operator | Scope routing | Unsupported calculation |
| Normalize question | Automatic | Supported formulations | Incorrect interpretation |
| Request model proposal | Operator-initiated run | Prompt restrictions | Incorrect SQL |
| Parse model response | Automatic | Structure validation | Invalid plan |
| Validate SQL | Automatic | Permission policy | Unauthorized query |
| Execute SELECT | Conditional | Restricted worker | Incorrect financial result |
| Read synthetic CSV | Conditional | Approved fixture | Incorrect reference |
| Compare order values | Automatic | Exact reconciliation | Undetected discrepancy |
| Provide retry feedback | Conditional | Attempt budget | Repeated failure |
| Save run memory | Automatic | Local storage | Sensitive record exposure |
| Prepare proposal | Conditional | Verification required | Misleading report |
| Approve report | Human only | Explicit confirmation | Unauthorized release |
| Revoke approval | Human controlled | Persistent decision state | Invalid authorization |
| Export report | Human-authorized | Single-use approval | Unauthorized artifact |
| Record denial | System | Audit workflow | Missing accountability |

## 4. Read-only SQL boundary

The restricted execution path validates SQL before
execution and applies database-level restrictions.

Relevant controls include:

- Approved analytical tables.
- Approved SQL structure.
- Single-statement enforcement.
- Read-only database access.
- Disabled external access.
- Disabled automatic extension installation.
- Disabled automatic extension loading.
- Locked database configuration.
- Result-row restrictions.
- Execution timeout.

A successful permission decision establishes that
the query passed the implemented SQL policy.

Financial correctness requires additional verification.

## 5. Actions outside authorization

The prototype does not authorize the model to:

- Insert, update or delete business records.
- Drop database objects.
- Install external database extensions.
- Access arbitrary local files through proposed SQL.
- Retrieve external URLs through proposed SQL.
- Change its approval requirements.
- Approve its own output.
- Overwrite an existing report.
- Send reports through email.
- Publish reports externally.
- Initiate payments or refunds.
- Change the financial contract independently.

## 6. Human control points

### Before execution

The operator selects a supported question and
initiates the run.

The controller checks whether the request falls
within the supported financial scope.

### Before approval

The reviewer must examine the proposed report,
financial result, reconciliation information,
fingerprint and proposed export destination.

Available decisions include APPROVE, REFUSE,
DEFER and STOP.

### Before export

The workflow checks the approval against the current
proposal and applicable authorization conditions.

Required conditions include:

- Matching proposal fingerprint.
- Valid reviewer decision.
- Unexpired approval.
- Unconsumed authorization.
- No revocation.
- Valid export destination.
- Required verification evidence.
- Existing destination protection.

The approval expires at 900 seconds.

## 7. Decision outcomes

| Decision | Meaning |
|---|---|
| ALLOW | SQL or question policy permits the next operation |
| BLOCK | A specific operation violates a requirement |
| DEFER | Required information or supported scope is missing |
| STOP | Processing terminates under a stopping condition |
| HUMAN_REVIEW | Verified proposal awaits human judgment |
| APPROVE | Human authorizes the specified action |
| REFUSE | Human rejects the proposed action |

HUMAN_REVIEW does not authorize report release.

## 8. Reversibility

| Operation | Reversibility |
|---|---|
| SQL generation | Proposal can be discarded |
| Read-only calculation | Can be repeated |
| Failed reconciliation | Can trigger bounded recovery |
| Pending approval | Can be refused or deferred |
| Unused approval | Can be revoked |
| Consumed approval | Requires fresh authorization |
| Local export | File can be removed, prior access cannot be undone |
| External publication | Outside prototype authorization |

## 9. Observed control demonstrations

The original live agent run reached HUMAN_REVIEW
after one successful attempt.

A subsequent human approval authorized a single
local report export.

The multi-order experiment demonstrated recovery
using simulated model proposals and actual DuckDB
execution.

The post-audit approval changes added financial
recomputation and additional export denial recording.

## 10. Residual risks

The system operates under a trusted local operator.

The prototype does not establish authenticated
enterprise identity, independent approval roles,
tamper-resistant audit storage or complete
operating-system isolation.

Infrastructure failure can also prevent an intended
audit event from being recorded.

## 11. Supporting implementation

- [Agent controller](../src/agent.py)
- [Question policy](../src/question_policy.py)
- [SQL permissions](../src/permissions.py)
- [Restricted executor](../src/executor.py)
- [Approval workflow](../src/approval_workflow.py)
- [Approval validation](../src/approval.py)
- [Approval contract](gates.md)
- [Data boundary](data-boundary.md)

## 12. Authorship

ChatGPT assisted with organizing the action inventory
and documenting authorization boundaries.
