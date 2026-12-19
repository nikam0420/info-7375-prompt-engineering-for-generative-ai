# CheckedSQL — Execution Plan

## 1. Objective

Produce a financially verified response to a
supported completed-order revenue question while
preserving human control over report release.

The agent coordinates model generation, tool use,
financial verification, memory and bounded recovery.

## 2. Preconditions

Before an agent run:

- The approved synthetic fixture must be available.
- Python dependencies must be installed.
- The financial definition must be established.
- The question must fall within supported scope.
- Local storage must be available.
- Live generation requires an authenticated Claude CLI.

Simulated model experiments must be explicitly
identified as simulated.

## 3. Execution sequence

| Stage | Input | Operation | Output |
|---|---|---|---|
| 1 | Business question | Scope validation | Canonical question or deferral |
| 2 | Approved fixture | Reference calculation | Expected order values |
| 3 | Question and schema | Model planning | SQL proposal |
| 4 | Model response | Structure validation | Validated action |
| 5 | Proposed SQL | Permission check | ALLOW or BLOCK |
| 6 | Permitted SQL | Restricted execution | Rows and execution metadata |
| 7 | Query output | Output-shape validation | Comparable order records |
| 8 | Actual and expected records | Reconciliation | Verification result |
| 9 | Failed verification | Bounded feedback | Revised proposal |
| 10 | Verified result | Proposal construction | Review fingerprint |
| 11 | Review package | Human decision | Persistent authorization |
| 12 | Valid authorization | Local export | Report and audit evidence |

### Evidence at each handoff

Each row corresponds to the numbered sequence above. The records span separate experiments. They do not represent a single live recovery.

| Stage | Check before continuing | Evidence |
|---|---|---|
| 1 | Unsupported question defers | [Routing tests](../tests/test_question_routing.py) |
| 2 | Fixture produces a reference | [Independent calculation](../evidence/failures/independent-check.json) |
| 3 | Prompt and response recorded | [Generation metadata](../evidence/model-runs/first-run-metadata.txt) |
| 4 | Invalid model output stops the loop | [Agent tests](../tests/test_agent.py) |
| 5 | Reject forbidden SQL | [Replay log](../docs/fresh-clone/fresh-clone-replay.txt) |
| 6 | Enforce read-only execution and timeout | [Execution tests](../tests/test_execution.py) and [limits](../tests/test_execution_limits.py) |
| 7 | Reject incorrect output shape | [Agent tests](../tests/test_agent.py) |
| 8 | Require matching orders and totals | [Verification](../evidence/model-runs/first-verification.json) |
| 9 | Retry within budget or stop | [Simulated recovery](../docs/fresh-clone/fresh-clone-recovery.txt) |
| 10 | Bind proposal to reviewed content | [Live run](../evidence/agent-runs/live-bcda71e2-4b8f-4830-9fea-875d3da34606.json) |
| 11 | Require an explicit human decision | [Approval record](../evidence/approvals/CF01-approval.json) |
| 12 | Consume valid approval once | [Workflow tests](../tests/test_approval_workflow.py) and [historical report](../evidence/approvals/CF01-exported-report.json) |

## 4. Dependency requirements

Each consequential operation depends on the
successful completion of its preceding controls.

### Query execution

Requires a valid model response and permitted SQL.

### Financial verification

Requires successful query execution, valid output
structure and an available reference calculation.

### Human review

Requires successful financial reconciliation and
a complete proposal.

### Export

Requires a valid human decision bound to the
current proposal.

## 5. Financial verification contract

The synthetic calculation uses integer cents.

Each completed order contributes its order total once.

The reconciliation engine checks for:

- Missing expected order identifiers.
- Unexpected order identifiers.
- Duplicate identifiers.
- Incorrect individual amounts.
- Aggregate financial differences.
- Absolute order-level differences.

Zero aggregate difference alone is insufficient.

An overstatement on one order and an equivalent
understatement on another order must remain detectable.

## 6. Recovery strategy

When the financial comparison fails, the agent
can provide corrective feedback describing likely
causes such as duplicate orders, missing records,
incorrect joins or incorrect aggregation.

A revised proposal must pass the same permission,
execution and verification controls.

The recovery mechanism cannot weaken the original
financial requirements.

## 7. Resource budgets

| Resource | Configured synthetic-agent boundary |
|---|---:|
| Maximum attempts | 3 |
| Agent runtime budget | 60 seconds |
| SQL execution timeout | 10 seconds |
| SQL result-row budget | 1,000 |
| Approval lifetime | 900 seconds |
| Authorized exports per approval | 1 |

The separate public-data experiment uses its own
bounded processing implementation because its
invoice count exceeds the synthetic row budget.

## 8. Stopping conditions

| Condition | Expected outcome |
|---|---|
| Supported verified answer | HUMAN_REVIEW |
| Unsupported financial scope | DEFER |
| Model requests clarification | DEFER |
| Prohibited SQL | BLOCK |
| Invalid model response | STOP |
| Invalid reference data | STOP |
| Infrastructure failure | STOP |
| Runtime budget exhausted | STOP |
| Attempt budget exhausted | STOP |
| Invalid export authorization | Reject export |

The agent must preserve diagnostic information
where the execution environment permits.

## 9. Memory and traceability

The run state is intended to preserve:

- Unique run identifier.
- Execution mode.
- Original and canonical questions.
- Question routing decision.
- Attempt history.
- SQL proposals.
- Permission outcomes.
- Execution metadata.
- Reconciliation results.
- Recovery feedback.
- Final decision.
- Proposal fingerprint when available.

Private execution memory is maintained separately
from selected submission evidence.

Historical runs may contain earlier state formats.

## 10. Observed recovery experiment

The post-audit multi-order experiment used eight
orders with six eligible completed orders.

| Scenario | Observed amount | Final outcome |
|---|---:|---|
| Correct calculation | $650 | HUMAN_REVIEW |
| Missing status restriction | $880 | STOP |
| Duplicate JOIN | $975 | STOP |
| Incorrect January restriction | $400 | STOP |
| Incomplete result | $100 | STOP |
| Corrected retry | $975 to $650 | HUMAN_REVIEW |

Persistent incorrect proposals exhausted the
three-attempt budget.

The successful recovery required two attempts.

All twelve experiment acceptance checks passed.

Model proposals were simulated.
DuckDB execution was performed.

## 11. Development and evaluation separation

The original development and held-out datasets
were evaluated before the post-audit changes.

The original held-out score remains 14/20.

Subsequent routing, approval and multi-order
experiments are recorded separately.

They do not replace the original evaluation.

## 12. Remaining work before deployment

- Independent financial review.
- Broader business definitions.
- Authenticated reviewer identity.
- Separation of preparation and approval.
- Stronger audit record protection.
- Larger independently labelled evaluations.
- Observed live model recovery.
- Production infrastructure review.

## 13. Supporting materials

- [Agent loop contract](../docs/agent-loop-contract.md)
- [Agent implementation](../src/agent.py)
- [Reference calculator](../src/reference.py)
- [Reconciliation](../src/reconciliation.py)
- [Human approval gates](gates.md)
- [Premortem](premortem.md)
- [Evidence register](evidence.md)

## 14. Authorship

ChatGPT assisted with documenting the implemented
workflow and observed experiments.
