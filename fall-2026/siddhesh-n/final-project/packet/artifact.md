# CheckedSQL — Working Artifact

## 1. Artifact description

CheckedSQL is a locally supervised financial
analytics prototype implemented in Python.

The project combines:

- Claude SQL generation.
- SQL permission validation.
- Restricted DuckDB execution.
- Independent Python financial calculations.
- Transaction-level reconciliation.
- Bounded recovery.
- Persistent run memory.
- Human approval and controlled local export.

## 2. Tested development environment

| Component | Recorded version |
|---|---|
| Operating system | macOS |
| Python | 3.12.2 |
| DuckDB | 2.0.1 |
| SQLGlot | 30.41.0 |
| pytest | 9.2.0 |
| Claude Code CLI | 2.1.308 |

Dependency versions are recorded in
[requirements.txt](../requirements.txt).

Compatibility with other environments requires
separate execution testing.

## 3. Installation

Open a terminal in the extracted final-project directory.

Create an isolated Python environment.

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt
    python3 -m pip check

Confirm the environment.

    python3 --version
    python3 -m pytest --version

## 4. Automated regression testing

Run the complete automated test suite.

    python3 -B -m pytest tests/ -q

The recorded post-audit regression milestone contains
151 passing automated tests.

A different result should be investigated and recorded
alongside the environment details.

## 5. Offline financial demonstration

The committed synthetic fixture supports offline
financial verification.

    python3 -B -c "from src.reference import calculate_reference; print(calculate_reference())"

Expected results:

- Eligible orders: 1
- Order identifier: 101
- Revenue: 10000 cents
- Display value: $100.00

No new model generation is required.

## 6. Restricted SQL demonstration

Run the executor and permission tests.

    python3 -B -m pytest tests/test_execution.py -v
    python3 -B -m pytest tests/test_execution_limits.py -v
    python3 -B -m pytest tests/test_advanced_permissions.py -v

These tests cover:

- Permitted analytical queries.
- Prohibited database modifications.
- Restricted database configuration.
- External access restrictions.
- Execution timeouts.
- Result-row budgets.
- Execution metadata.

## 7. Agent behavior and recovery

Run the agent behavior tests.

    python3 -B -m pytest tests/test_agent.py -v

These tests demonstrate successful execution,
bounded recovery, attempt exhaustion, refusal,
persistent memory and prevention of automatic export.

The automated model responses are simulated.

The historical live model execution is preserved
separately in the evidence directory.

## 8. Human approval controls

Run the approval tests.

    python3 -B -m pytest tests/test_owner_approval.py -v
    python3 -B -m pytest tests/test_approval_workflow.py -v
    python3 -B -m pytest tests/test_live_integration.py -v

These tests exercise approval expiration,
revocation, fingerprint consistency, refusal,
single-use authorization and export controls.

## 9. Optional live agent execution

A new live execution requires an authenticated
Claude CLI, network access and available model usage.

Check the installed CLI.

    claude --version

Run the live agent only when model generation
is intentionally requested.

    python3 -B -m scripts.run_live_agent

A verified proposal should reach HUMAN_REVIEW.

Model responses, execution duration and outcomes
may vary between runs.

A new execution receives its own run identifier.

## 10. Human review and controlled release

The supervised workflow can be opened using:

    python3 -B -m scripts.human_gate

The operator must inspect the proposed result
before recording an approval decision.

The available workflow supports proposal review,
controlled export, revocation and decision history.

A historical approval must never be reused.

The approval lifetime is 900 seconds.

Report export requires an explicit, valid decision.

## 11. Public-data experiment

The original UCI workbook and prepared invoice
records remain outside the submitted repository.

The financial experiment uses:

- An original public Excel workbook.
- A privacy-minimized CSV projection.
- A Python Decimal reference.
- DuckDB decimal aggregation.
- Invoice-level reconciliation.

Recorded results include:

- 541,909 source rows.
- 530,104 eligible lines.
- 19,960 eligible invoices.
- Exact gross value of GBP 10,666,684.544.
- Zero remaining invoice discrepancies after recovery.

See the [dataset documentation](../data/public/README.md).

Historical producer revisions are documented in the
[F01 investigation](../evidence/audit/remediation/F01/README.md).

Public-data reproduction requires the corresponding
source inputs and an isolated working environment.

## 12. Controlled failure demonstrations

The original synthetic experiment demonstrates
a duplicate JOIN that increased $100 to $300.

The public experiment demonstrates a premature
rounding error affecting four invoices.

The multi-order experiment demonstrates a scripted
recovery from $975 to $650 using actual DuckDB execution.

See the [evidence register](evidence.md) for the
original measurements and experimental limitations.

## 13. Directory structure

| Directory | Purpose |
|---|---|
| src/ | Agent and financial controls |
| scripts/ | Execution and experiment commands |
| tests/ | Automated acceptance tests |
| packet/ | Project governance documents |
| prompts/ | Model instructions |
| data/ | Synthetic fixtures and dataset documentation |
| evaluation/ | Evaluation design and cases |
| evidence/ | Recorded experimental results |
| private/ | Excluded local runtime materials |
| exports/ | Excluded local reports |

Private runtime directories may be absent from
a clean submission.

## 14. Troubleshooting

### Missing Python dependency

Activate the virtual environment and install
the declared requirements.

### Existing evidence protected

Inspect the existing evidence and preserve it.
Use an isolated workspace for additional experiments.

### Claude unavailable

Use the offline demonstrations and recorded
model execution evidence.

### SQL permission rejected

Review the financial contract and approved SQL
structure before proposing another query.

### Expired approval

Review the current proposal and obtain fresh approval.

### Financial discrepancy

Prevent release and investigate the affected
transaction-level records.

## 15. Reproducibility limitations

- External model generation is nondeterministic.
- Historical evidence requires matching producer versions.
- Private transaction records are excluded.
- Historical approvals cannot authorize new runs.
- Clean-machine execution requires separate verification.
- Production reliability remains unestablished.

## 16. Supporting documentation

- [Project brief](brief.md)
- [Data boundary](data-boundary.md)
- [Execution plan](plan.md)
- [Evidence register](evidence.md)
- [Approval gates](gates.md)
- [Audit note](audit-note.md)

## 17. Authorship

ChatGPT assisted with preparing installation
instructions and organizing the reproduction guide.

The project owner remains responsible for confirming
the final execution instructions.
