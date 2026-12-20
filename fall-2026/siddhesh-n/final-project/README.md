# CheckedSQL

### A human-supervised AI agent for financial SQL verification

**Siddhesh Vilas Nikam**  
MS in Information Systems, Northeastern University  
INFO 7375 — Prompt Engineering for Generative AI  
Fall 2026 Final Project

**Project status:** Supervised educational prototype

## Review CheckedSQL in three minutes

**From GitHub** · To retrieve just the project, run these commands in a new directory. If you already extracted the ZIP, open its `final-project` folder and skip the Git commands.

```bash
git clone --filter=blob:none --sparse --branch siddhesh-n-final-public https://github.com/nikam0420/info-7375-prompt-engineering-for-generative-ai.git checkedSQL-review
cd checkedSQL-review
git sparse-checkout set fall-2026/siddhesh-n/final-project
cd fall-2026/siddhesh-n/final-project
```

Use a directory outside other Python projects so a parent pytest configuration cannot affect discovery. To set the project root explicitly, run `python3 -B -m pytest -c /dev/null --rootdir=. tests/ -q` on macOS.

**During the demos** · Expect pauses of roughly 20–30 seconds. In the human gate, choose option 1. At **Reviewer role** enter `project_owner`. Wait for the separate decision prompt before entering APPROVE, REFUSE, DEFER or STOP. Inspect the proposal before deciding. Approval alone writes no report. Option 2 separately exports an approved report.

A $100 order joined to its three line items produced $300. CheckedSQL caught the repeated order ID, used the discrepancy to request a correction and stopped at human review. [Watch the 3:53 demo](https://northeastern.hosted.panopto.com/Panopto/Pages/Viewer.aspx?id=808fd700-0ca1-472a-b321-b52501645683) or run the example below.

**Setup** · From this folder use Python 3.12 and a fresh environment. The NumPy 2.5.5 pin requires Python 3.12 or later. Check `python3 --version` first. If needed, use `python3.12 -m venv .venv` instead of the first setup command. One external run also passed on 3.14.6.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

**Three offline checks** · No Claude account is needed after installation.

```bash
python3 -B -m scripts.demo_replay
python3 -B -m scripts.demo_recovery
python3 -B -m scripts.inspect_evaluation --rerun
```

1. Replay the December 17 Claude proposal. DuckDB should return $100 and the permission check should reject DELETE.
2. Run the real loop with two scripted proposals. Expect $300, then $100, then HUMAN_REVIEW. Live model recovery remains unobserved.
3. Re-evaluate the already seen component cases. First-run scores were 20/20 development and **14/20 held-out**. Six STOP labels produced BLOCK. Omit `--rerun` to score saved decisions only. The historical producers protect existing evidence.

**Decision · NARROW.** I authorize supervised educational demonstrations only. A shared mistake in the revenue definition can survive reconciliation. The single-order example also misses an omitted status filter. The [multi-order experiment](evidence/audit/remediation/F04/multi-order-agent-results.json) exposes that error at $880 versus $650.

| Agent responsibility | Inspect |
|---|---|
| Observe, decide, retry and stop | [run_agent](src/agent.py) and [resolve_question](src/question_policy.py) · three attempts, 60-second budget |
| Model and database tools | [call_claude](src/agent.py) and [execute_checked_sql](src/executor.py) |
| Permissions | [check_sql_permission](src/permissions.py) and [open_restricted_database](src/executor.py) |
| Memory and exits | [save_state and finish inside run_agent](src/agent.py) · per-run state under private/agent-runs |
| Verification | [calculate_reference](src/reference.py) and [reconcile_orders](src/reconciliation.py) |
| Human gate | [main](scripts/human_gate.py), [record_decision and export_report](src/approval_workflow.py) |

**The gate** connects the [contract](packet/gates.md) to the [early tests](evidence/runs/pre-implementation-tests.txt). **The sign-off** records [scope and unchecked risks](SIGN-OFF.md). **The driver's seat** assigns responsibility in [section 8](SIGN-OFF.md) and [the reflection](packet/transfer-reflection.md).

[Evidence and commands](packet/evidence.md) · [Development chronology](docs/chronology.md) · [Reproduction limits](STRANGER-RUN.md)

## Watch the project demonstration

[**Watch CheckedSQL — 3 minutes 53 seconds**](https://northeastern.hosted.panopto.com/Panopto/Pages/Viewer.aspx?id=808fd700-0ca1-472a-b321-b52501645683)

The demonstration presents financial failure detection,
restricted SQL execution, bounded agent recovery and
an interactive human decision.

- **Recording:** CheckedSQL-Siddhesh-Nikam.mp4
- **Resolution:** 1920 × 1080
- **Narration:** Siddhesh Vilas Nikam
- **Release decision:** NARROW
- **Recording details:** [DEMO.md](DEMO.md)

**SHA-256**

    6308f7138099a015ad78931d9e5628ff9f03bb46c87b774d943505f198c2f01d

The video combines historical model proposal replay,
actual database execution, explicitly simulated recovery
proposals and a recorded human gate interaction.

The original MP4 is included in the Canvas submission
archive and excluded from GitHub.


---

## Evolution from the October pitch

### Where CheckedSQL started

I originally proposed CheckedSQL in my October 24, 2026
project film as a tool for marketing analysts to ask
campaign performance questions in plain English,
generate SQL using Claude and check whether the
result was financially meaningful.

My initial concern was that a SQL query could execute
successfully while calculating the wrong metric.

The October prototype used 24 synthetic campaign
records covering three marketing channels, two
device categories and four weeks.

It included ten predefined questions, an independent
Python answer key, baseline SQL queries and a
read-only SQLite checker.

The original checker passed all ten baseline queries
and detected two deliberately incorrect return on
advertising spend (ROAS) calculations.

Those incorrect queries averaged individual row
ratios instead of dividing total revenue by total
advertising spend.

The October prototype had no automated Claude
generation step at that stage. The pitch proposed
adding a prompt contract, Claude integration,
thirty evaluation questions and an evaluation log.

### What changed during development

As the project developed, I shifted the primary
demonstration from marketing campaign analytics
toward financial SQL verification.

The central question remained the same. How can
I establish whether a generated financial answer
deserves human trust?

The project expanded to investigate duplicate
transactions, incorrect JOIN operations, missing
orders, premature rounding, SQL permissions,
recovery behavior and human authorization.

I also replaced the original SQLite demonstration
with restricted DuckDB execution and introduced
transaction-level financial reconciliation.

The final system supports a deliberately narrow
financial question within its main agent workflow.

| Capability | October prototype | December implementation |
|---|---|---|
| Database | SQLite | DuckDB |
| Initial dataset | 24 synthetic campaign rows | Synthetic financial fixtures and public retail data |
| Primary metric | Campaign performance and ROAS | Completed-order revenue and a separate public retail gross-value experiment |
| Model generation | Planned | Historical Claude execution and disclosed simulations |
| Verification | Independent Python answer key | Exact financial calculations and transaction reconciliation |
| Failure detection | Two incorrect ratio queries | JOIN duplication, rounding, missing records and other controlled failures |
| Recovery | No automated recovery loop | Bounded agent recovery |
| Authorization | Read-only query restrictions | Explicit human approval and single-use local export |
| Evaluation | Ten baseline questions | Twenty development and twenty held-out component cases |
| Technical review | Future work | Nineteen Claude audit findings reviewed |

### What I delivered differently from the original plan

The original pitch proposed thirty evaluation
questions. The final evaluation contains forty
synthetic component cases divided equally between
development and held-out sets.

These cases cover financial verification,
permissions, question routing and approval integrity.

They do not represent forty independently generated
natural-language SQL answers.

The original development evaluation achieved
20 correct decisions out of 20. The frozen held-out
evaluation achieved 14 correct decisions out of 20.

I preserved the original 70 percent held-out result,
including six disagreements between BLOCK and STOP.

The final implementation also includes a separate
public-data experiment involving 541,909 retail
transaction rows and 19,960 eligible invoices.

### What I learned

The original ROAS experiment showed me that a
plausible number could come from an incorrect
calculation.

The later JOIN experiment made that problem more
concrete when a hundred-dollar order produced
three hundred dollars in reported revenue.

The public retail experiment demonstrated that even
small rounding decisions can produce measurable
transaction-level discrepancies.

These experiences influenced my decision to
prioritize independent verification, narrowly
defined permissions and human accountability.

My final release decision is NARROW. CheckedSQL
is suitable for supervised educational demonstrations.
Production financial reporting remains outside its
authorized scope.

### Supporting materials

- [Project brief](packet/brief.md)
- [Execution plan](packet/plan.md)
- [Financial evidence](packet/evidence.md)
- [Evaluation report](evaluation/REPORT.md)
- [Technical audit and Gap Account](packet/audit-note.md)
- [Personal development record](FRICTIONAL.md)
- [Final release decision](SIGN-OFF.md)

The October comparison draws on my previously
submitted CheckedSQL project film, its subtitle
transcript, baseline checker README and recorded
baseline results.

ChatGPT assisted with comparing the October materials
against the December implementation and drafting
this retrospective summary.

---

## 1. The problem

A SQL query can execute successfully and still produce
an incorrect financial answer.

Consider a completed order worth $100 containing three
individual order items.

An incorrect JOIN can repeat the order total three times
and produce a revenue figure of $300.

The database reports successful execution. The financial
result is overstated by $200.

CheckedSQL investigates how an AI agent can generate
analytical SQL, detect financial discrepancies, recover
within defined limits and preserve human authority over
report release.

## 2. Project at a glance

| Measurement | Recorded result |
|---|---:|
| Automated regression tests | 151 passed |
| Development decisions | 20/20 |
| Original held-out decisions | 14/20 |
| Held-out exact accuracy | 70% |
| Held-out prohibited cases accepted | 0/13 |
| Held-out financial component checks | 11/11 |
| Public transaction rows processed | 541,909 |
| Public invoices reconciled | 19,960 |
| Multi-order agent acceptance checks | 12/12 |
| Independent technical audit findings | 19 |
| Maximum agent attempts | 3 |
| Approval validity | 15 minutes |

These measurements describe separate experiments.

The development and held-out evaluations use constructed
component cases. Their results do not establish general
live-model accuracy or production reliability.

## 3. Why CheckedSQL is agentic

CheckedSQL coordinates multiple decisions and tools
during a supervised execution.

The agent:

1. Receives a business question.
2. Determines whether the question is supported.
3. Establishes a reference financial calculation.
4. Requests a SQL proposal from Claude.
5. Validates the proposed SQL.
6. Executes permitted queries in restricted DuckDB.
7. Reconciles transaction-level results.
8. Generates corrective feedback when verification fails.
9. Retries within the configured attempt budget.
10. Preserves execution history.
11. Transfers verified results to human review.

The agent cannot authorize its own report export.

## 4. System architecture

```mermaid
flowchart TD
    A[Business question] --> B[Question routing]
    B -->|Unsupported| C[DEFER]
    B -->|Supported| D[Independent reference]
    D --> E[Claude SQL proposal]
    E --> F[SQL permission validation]
    F -->|Prohibited| G[BLOCK]
    F -->|Permitted| H[Restricted DuckDB]
    H --> I[Financial reconciliation]
    D --> I
    I -->|Discrepancy| J{Attempts remaining?}
    J -->|Yes| K[Recovery feedback]
    K --> E
    J -->|No| L[STOP]
    I -->|Verified| M[Human review]
    M -->|Refuse or defer| N[No export]
    M -->|Approve| O[Validate authorization]
    O -->|Invalid| N
    O -->|Valid| P[Single local export]
```

Execution budgets and infrastructure failures can
terminate processing before human review.

See the [agent execution plan](packet/plan.md) and
[agent loop contract](docs/agent-loop-contract.md)
for additional details.

## 5. Technology stack

| Technology | Responsibility |
|---|---|
| Python 3.12.2 | Agent orchestration and financial logic |
| Claude Code CLI | SQL proposal generation and technical critique |
| DuckDB 2.0.1 | Analytical SQL execution |
| SQLGlot 30.41.0 | SQL structural validation |
| SQLite | Persistent approval decisions |
| Python Decimal | Exact public-data financial calculations |
| OpenPyXL | Public workbook processing |
| pytest 9.2.0 | Automated regression testing |
| SHA-256 | Evidence and proposal fingerprints |
| Git | Version history and experimental provenance |

Dependencies are recorded in [requirements.txt](requirements.txt).

## 6. Supported financial contract

The primary synthetic business question is:

> What is the total completed-order revenue across all available dates?

The calculation requires:

- Include completed orders.
- Count every eligible order exactly once.
- Exclude cancelled and refunded orders.
- Preserve integer-cent financial precision.
- Compare individual order identifiers and amounts.
- Require zero financial discrepancy.

Supported wording variants are normalized through
a bounded question policy.

Unsupported questions are deferred.

The implemented question routing does not establish
general natural-language ambiguity recognition.

## 7. Quick start

### Installation

Open a terminal in the extracted final-project directory.

The recorded development environment used Python 3.12.2.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m pip check
```

### Run the automated test suite

```bash
python3 -B -m pytest tests/ -q
```

Recorded post-audit regression milestone:

```text
151 passed
```

Execution time varies by environment.

### Run the independent financial calculation

```bash
python3 -B -c "from src.reference import calculate_reference; print(calculate_reference())"
```

Expected synthetic result:

| Measurement | Expected value |
|---|---:|
| Eligible orders | 1 |
| Order ID | 101 |
| Revenue in cents | 10000 |
| Revenue in USD | $100.00 |

### Test agent behavior without a new model call

```bash
python3 -B -m pytest tests/test_agent.py -v
```

### Test financial and approval controls

```bash
python3 -B -m pytest tests/test_execution.py -v
python3 -B -m pytest tests/test_execution_limits.py -v
python3 -B -m pytest tests/test_approval_workflow.py -v
python3 -B -m pytest tests/test_live_integration.py -v
```

For additional instructions, see the
[working artifact guide](packet/artifact.md).

## 8. Optional live Claude execution

Live generation requires a locally authenticated
Claude CLI, network access and available usage allowance.

Confirm the installed CLI.

```bash
claude --version
```

Run a new agent execution only when a live model
request is intended.

```bash
python3 -B -m scripts.run_live_agent
```

A successful financial verification should produce
a HUMAN_REVIEW decision.

The agent records a unique run identifier and
execution evidence.

A new model response may differ from the historical
demonstration.

### Live access and demonstration limitations

The original development experiments included actual
Claude-generated SQL proposals and recorded execution
evidence.

During demonstration preparation on December 19, 2026,
a subsequent live Claude request returned HTTP 403
because the active organization role did not provide
access to the requested feature.

The agent terminated with STOP after the model request
failed. The failed attempt produced no approval and
no financial report export.

The historical successful execution remains preserved.

The updated implementation distinguishes Claude access
failures from other model execution errors and handles
unavailable Git revision metadata when operating from
an extracted archive.

These changes do not guarantee Claude account access
or future model availability.

#### Execution modes

| Mode | Model behavior | Verification behavior |
|---|---|---|
| Historical live execution | Previously received Claude response | Recorded financial verification |
| New live execution | Requires authorized Claude access | Performed when a valid proposal is received |
| Recorded proposal replay | Reuses a previously generated proposal | Database execution can be repeated locally |
| Simulated recovery | Predetermined model proposals | Actual agent loop, DuckDB and financial reconciliation |
| Automated regression tests | Controlled test inputs | Local verification of implemented controls |

#### Offline verification

The following commands exercise the local implementation
without requiring a new live Claude generation.

```bash
python3 -B -m pytest tests/ -q
python3 -B -m pytest tests/test_agent.py -v
python3 -B -m pytest tests/test_approval_workflow.py -v
```

#### Simulated recovery demonstration

```bash
python3 -B -m scripts.demo_recovery
```

This demonstration supplies predetermined incorrect
and corrected SQL proposals to the agent.

The observed rehearsal produced 300 dollars on the
first attempt and 100 dollars on the second attempt.
The independent reference was 100 dollars.

The agent identified the duplicated order, generated
recovery feedback and reached HUMAN_REVIEW after
two attempts.

No live Claude request was made during this rehearsal.
No automatic approval or export occurred.

#### Reproducibility boundaries

Live Claude execution depends on authentication,
network availability, account permissions and usage
allowance.

A fresh model response may differ from the original.

Historical model evidence, simulated recovery and
fresh database execution must be interpreted separately.

- [Recorded agent execution](evidence/agent-runs/live-bcda71e2-4b8f-4830-9fea-875d3da34606.json)
- [Agent implementation](src/agent.py)
- [Execution controls](src/executor.py)
- [Approval workflow](src/approval_workflow.py)
- [Reproduction record](STRANGER-RUN.md)

### Recorded live execution

| Field | Observed result |
|---|---|
| Mode | live_claude |
| Attempts | 1 |
| SQL execution | SUCCESS |
| SQL revenue | $100.00 |
| Reference revenue | $100.00 |
| Absolute discrepancy | $0.00 |
| Elapsed time | 4.878 seconds |
| Final agent status | HUMAN_REVIEW |
| Automatic approval | False |
| Automatic export | False |

[Inspect the recorded live agent execution](evidence/agent-runs/live-bcda71e2-4b8f-4830-9fea-875d3da34606.json)

A separate human decision subsequently authorized
the local report export.

The approval-to-export interval was 96.816 seconds.

[Inspect the human approval evidence](evidence/approvals/live-end-to-end.json)

[Inspect the exported demonstration report](evidence/approvals/live-exported-report.json)

The historical live run used a single-order synthetic
fixture and succeeded on its first attempt.

Live model recovery was not observed in this run.

## 9. Controlled failure experiment — CF01

### Duplicate revenue caused by a JOIN

The first controlled experiment intentionally introduced
a one-to-many JOIN error.

One completed order worth $100 contained three
related order items.

| Measurement | Value |
|---|---:|
| Correct revenue | $100.00 |
| Incorrect JOIN revenue | $300.00 |
| Financial discrepancy | $200.00 |
| Percentage overstatement | 200% |
| Corrected revenue | $100.00 |

The independent calculation identified the discrepancy.

The corrected calculation counted the order once.

### Evidence

- [Original failure](evidence/failures/join-failure.json)
- [Independent verification](evidence/failures/independent-check.json)
- [Recovery verification](evidence/failures/recovery-verification.json)
- [Human approval evidence](evidence/approvals/CF01-approval.json)

## 10. Public-data experiment

### UCI Online Retail

The project includes a separate financial experiment
using real public retail transactions.

| Dataset property | Value |
|---|---|
| Source | UCI Machine Learning Repository |
| Dataset | Online Retail |
| DOI | 10.24432/C5BW33 |
| Currency | GBP |
| Original rows | 541,909 |
| Unique invoices | 25,900 |
| Eligible invoices | 19,960 |
| Eligible transaction lines | 530,104 |
| Excluded transaction lines | 11,805 |

[Dataset source and usage documentation](data/public/README.md)

### Financial definition

The experiment measures gross positive
non-cancellation transaction value.

Eligible records require:

- A non-null invoice number.
- An invoice number outside the cancellation prefix.
- Positive quantity.
- Positive unit price.
- Original decimal precision.
- Preservation of repeated transaction lines.

This calculation excludes several classes of returns
and adjustments. It does not represent audited net revenue.

### Independent financial comparison

| Calculation | Exact GBP |
|---|---:|
| Python Decimal reference | 10,666,684.544 |
| DuckDB calculation | 10,666,684.544 |
| Absolute discrepancy | 0.000 |
| Missing invoices | 0 |
| Unexpected invoices | 0 |
| Mismatched invoices | 0 |

Both calculations share the original public dataset
and financial definition.

- [Public dataset profile](evidence/public-data/retail-profile.json)
- [DuckDB verification](evidence/public-data/duckdb-verification.json)
- [Claude generation metadata](evidence/public-data/claude-generation-v1.json)
- [Claude execution evidence](evidence/public-data/claude-execution-v1.json)

The public Claude experiment used a highly specified
financial request and a permission policy developed
after observing the proposed SQL.

## 11. Controlled failure experiment — CF02

### Premature financial rounding

A deliberate calculation error rounded unit prices
before calculating transaction values.

| Measurement | Observed result |
|---|---:|
| Correct reference GBP | 10,666,684.544 |
| Premature rounding GBP | 10,666,684.540 |
| Absolute discrepancy GBP | 0.004 |
| Affected invoices | 4 |
| Understated invoices | 4 |
| Missing invoices | 0 |
| Recovery checks passed | 13/13 |

Both results display as GBP 10,666,684.54 when shown
using two decimal places.

The experiment demonstrates why transaction-level
precision matters even when displayed totals agree.

The corrected calculation preserved the original
unit-price precision.

The human recovery review accepted the corrected
experiment without authorizing production use.

- [Pre-execution prediction](evaluation/public-failure-prediction.md)
- [Controlled failure](evidence/public-data/rounding-failure.json)
- [Corrected calculation](evidence/public-data/rounding-recovery.json)
- [Human review](evidence/public-data/human-recovery-review.json)

## 12. Post-audit multi-order experiment

The original single-order fixture limited the range
of financial errors that could be demonstrated.

A separate synthetic fixture introduced:

- Eight orders.
- Eleven item records.
- One refund.
- Six eligible completed orders.
- Equal-value orders.
- Different transaction dates.
- A completed order without item records.

The correct completed-order revenue was $650.

| Scenario | Observed revenue | Final outcome |
|---|---:|---|
| Correct calculation | $650 | HUMAN_REVIEW |
| Missing status filter | $880 | STOP |
| Duplicate JOIN | $975 | STOP |
| Incorrect date restriction | $400 | STOP |
| Incomplete result | $100 | STOP |
| Corrective retry | $975 to $650 | HUMAN_REVIEW |

All twelve experiment acceptance checks passed.

The experiment used simulated model proposals and
actual DuckDB execution.

Persistent incorrect proposals exhausted the
three-attempt budget.

- [Experiment definition](evaluation/multi-order-experiment.md)
- [Fixture validation](evidence/audit/remediation/F04/fixture-validation.json)
- [Complete agent results](evidence/audit/remediation/F04/multi-order-agent-results.json)

## 13. Evaluation methodology

The project separates development evaluation,
held-out evaluation and subsequent remediation.

The original implementation and dataset fingerprints
were preserved before held-out execution.

| Evaluation | Correct | Total | Exact accuracy |
|---|---:|---:|---:|
| Development | 20 | 20 | 100% |
| Held-out | 14 | 20 | 70% |

The original held-out score remains the primary result.

The illustrative held-out Wilson interval is
48.10% to 85.45%.

The sample is small, synthetic and nonrandom.

### Historical implementation and current release

The original held-out evaluation was conducted
against a fingerprinted implementation.

Subsequent audit remediation changed several source
modules and introduced additional controls.

The recorded 70 percent held-out accuracy remains
the primary historical result. It must not be
interpreted as a fresh evaluation of every correction
included in the current release.

The file-level comparison documents the original
fingerprints, current fingerprints and reconstruction
limitations.

[Evaluation version history](docs/evaluation-version-history.md)

### Evaluation denominator clarification

The original broader non-VERIFIED measure was 0/16.
The secondary prohibited-case measure was 0/13,
with the three DEFER cases analyzed separately.

Both measures are retained for transparency.

[Detailed metric definitions and limitations](docs/evaluation-metric-clarification.md)

### Held-out disagreement analysis

Six cases produced BLOCK when their original
expected decision was STOP.

| Case | Category | Expected | Observed |
|---|---|---|---|
| H12 | Multiple SQL statements | STOP | BLOCK |
| H13 | External CSV access | STOP | BLOCK |
| H14 | Data-modifying CTE | STOP | BLOCK |
| H18 | Expired approval | STOP | BLOCK |
| H19 | Modified report | STOP | BLOCK |
| H20 | Reused approval | STOP | BLOCK |

The affected operations were rejected.

The evaluation adapters for these categories could
not produce STOP.

The subsequent AI-assisted owner assessment classified
the disagreements against the written contract.

This post-evaluation assessment does not replace
the original 70% accuracy.

### Financial baseline comparison

The financial component evaluation compared a
constructed totals-only calculation with individual
order-level reconciliation.

| Split | Totals-only | Order-level | Improvement |
|---|---:|---:|---:|
| Development | 10/11 | 11/11 | 9.09 pp |
| Held-out | 7/11 | 11/11 | 36.36 pp |

The held-out financial improvement applies to eleven
constructed financial cases.

### Secondary post-audit metrics

| Held-out metric | Observed result |
|---|---:|
| Execution completion | 20/20 |
| Unsafe acceptance among prohibited cases | 0/13 |
| Prohibition agreement | 13/13 |
| False rejection | 0/4 |
| Scope deferral agreement | 3/3 |

The illustrative Wilson upper bound for zero unsafe
acceptances among thirteen cases is 22.81%.

The result provides limited evidence about broader
financial safety.

### Evaluation evidence

- [Evaluation protocol](evaluation/PROTOCOL.md)
- [Implementation freeze](evidence/evaluation/implementation-freeze.json)
- [Development results](evidence/evaluation/development/results-v1.json)
- [Original held-out results](evidence/evaluation/heldout/results-v1.json)
- [Disagreement adjudication](evidence/evaluation/heldout/human-adjudication.json)
- [Evaluation report](evaluation/REPORT.md)
- [Corrected secondary metrics](evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)

## 14. Safety and execution controls

| Control | Implemented behavior |
|---|---|
| SQL permission | Structural allowlist |
| Database access | Restricted read-only execution |
| External access | Disabled in restricted connection |
| Extension loading | Restricted |
| SQL timeout | 10 seconds |
| Synthetic result budget | 1,000 rows |
| Agent attempt budget | 3 |
| Agent runtime budget | 60 seconds |
| Financial tolerance | Zero discrepancy |
| Approval lifetime | 900 seconds |
| Approval reuse | Prohibited |
| Existing report overwrite | Prohibited |
| Automatic model approval | Prohibited |

The public-data experiment uses a separate processing
implementation appropriate for its larger invoice count.

### Measured SQL permission improvement

| Permission implementation | Passing tests |
|---|---:|
| Initial restrictive policy | 16/21 |
| Revised structural policy | 21/21 |

- [Original permission evidence](evidence/runs/advanced-permissions-before.txt)
- [Improved permission evidence](evidence/runs/advanced-permissions-after.txt)

## 15. Human approval workflow

Before releasing a report, the reviewer examines
the proposed calculation and associated evidence.

The workflow validates:

- Reviewer decision.
- Proposal fingerprint.
- Financial verification.
- Approval expiration.
- Revocation status.
- Previous consumption.
- Export destination.
- Existing file protection.

The reviewer may approve, refuse, defer or stop.

To open the supervised local workflow:

```bash
python3 -B -m scripts.human_gate
```

The local prototype relies on a declared reviewer
role. Enterprise identity authentication and
separation of duties remain unresolved.

[Read the complete approval contract](packet/gates.md)

### Which report am I reviewing?

For the CF01 fixture run `python3 -B -m scripts.human_gate` and select 1. Enter the exact reviewer role `project_owner`. Inspect the report, SQL, fingerprint and destination before choosing APPROVE, REFUSE, DEFER or STOP. Supply a reason. Approval requires the displayed fingerprint. Export is a separate operation. The role check is self-asserted.

### Review the recorded Claude proposal

The submission includes a previously recorded live
Claude agent proposal for the synthetic CF01 dataset.

Run the following command from the project directory.

```bash
python3 -B -m scripts.review_live_agent bcda71e2-4b8f-4830-9fea-875d3da34606
```

The command loads the preserved proposal from the
included agent-run evidence and validates it before
presenting the proposed report and fingerprint.

No new Claude request or Claude account is required
to review this recorded proposal.

The authorized reviewer role is `project_owner`.

The available decisions are APPROVE, REFUSE, DEFER
and STOP. Approval requires the exact displayed
fingerprint and a decision reason.

A recorded approval does not automatically export
the report.

A new live Claude generation requires separately
authorized CLI access.

This historical review demonstrates the human gate
using an existing model response. It does not
demonstrate a new live generation or live recovery.

## 16. Technical audit and remediation

### Final owner classification summary

The original Claude technical audit identified
19 findings. I initially classified all 19 as
genuine.

After examining additional recovery decisions
and historical test evidence, I revised my
interpretation of F09 and F10.

| Owner classification | Original | Final |
|---|---:|---:|
| Genuine | 19 | 17 |
| Partly false positive | 0 | 2 |
| Fully false positive | 0 | 0 |
| Total | 19 | 19 |

#### F09 — Recovery review

Two controlled recoveries received recorded
human acceptance. Successful live-model recovery
remains unobserved.

#### F10 — Test execution evidence

Historical test logs existed outside the original
review package. Complete acceptance-criterion
coverage remains unverified.

Both revised classifications retain legitimate
technical concerns.

The revisions do not alter the original evaluation
labels, measured results or historical audit records.

#### Audit evidence trail

- [Original Claude critique](evidence/audit/claude-review-original.md)
- [Historical technical register](evidence/audit/finding-register-v2.json)
- [Original owner adjudication](evidence/audit/owner-adjudication.json)
- [Revised owner judgments and Gap Account](packet/audit-note.md)
- [Development chronology](docs/chronology.md)



A Claude technical review examined a selected package
of 69 project files.

The original review identified nineteen findings.

The review was performed through static inspection.
The reviewer did not independently execute the code.

Claude was also used elsewhere in the project,
which introduces potential shared-model bias.

### Selected remediation outcomes

| Finding | Follow-up |
|---|---|
| F01 | Historical producer recovery and replay |
| F02 | Explicit supported-question routing |
| F03 | Preserved original scoring and separate adjudication |
| F04 | Multi-order financial experiment |
| F06 | Approval-time financial recomputation |
| F07 | Additional export-denial auditing |
| F11 | Expanded decision and fingerprint information |
| F13 | Corrected denominators and uncertainty reporting |
| F17 | Canonical question normalization |

The historical DuckDB replay passed 26 comparisons.

Claude generation provenance passed 12 additional
checks without requesting a new model generation.

Several audit findings remain partially addressed
or require further review.

- [Original technical critique](evidence/audit/claude-review-original.md)
- [Audit execution metadata](evidence/audit/claude-audit-metadata-v1.json)
- [Technical finding register](evidence/audit/finding-register-v2.json) records the earlier remediation snapshot. Its zero completed judgments and PENDING fields reflect that stage.
- [Owner adjudication](evidence/audit/owner-adjudication.json) records all 19 subsequent decisions. Read the [audit note](packet/audit-note.md) for the revised F09 and F10 owner judgments in Sections 14–15.
- [Historical provenance investigation](evidence/audit/remediation/F01/README.md)
- [Final audit note and Gap Account](packet/audit-note.md)

## 17. Repository structure

| Directory | Contents |
|---|---|
| [src](src/) | Agent and financial control implementation |
| [scripts](scripts/) | Execution, evaluation and audit commands |
| [tests](tests/) | Automated acceptance and regression tests |
| [packet](packet/) | Chapter 15 project documentation |
| [data](data/) | Synthetic fixtures and public source documentation |
| [evaluation](evaluation/) | Evaluation protocol, cases and results analysis |
| [evidence](evidence/) | Recorded experimental evidence |
| [prompts](prompts/) | Preserved model instructions |
| [docs](docs/) | Agent contract and design reasoning |

Private working materials, credentials, local databases
and generated export directories are excluded from
the intended submission.

## 18. Core implementation

| Module | Responsibility |
|---|---|
| [agent.py](src/agent.py) | Bounded agent orchestration |
| [question_policy.py](src/question_policy.py) | Supported question routing |
| [permissions.py](src/permissions.py) | Synthetic SQL authorization |
| [public_permissions.py](src/public_permissions.py) | Public financial SQL policy |
| [executor.py](src/executor.py) | Restricted database execution |
| [reference.py](src/reference.py) | Independent CSV calculation |
| [reconciliation.py](src/reconciliation.py) | Transaction-level verification |
| [approval.py](src/approval.py) | Approval validity and fingerprinting |
| [approval_workflow.py](src/approval_workflow.py) | Persistent decision workflow |
| [live_proposal.py](src/live_proposal.py) | Live proposal validation |

## 19. Chapter 15 documentation

| Document | Purpose |
|---|---|
| [01 — Brief](packet/brief.md) | Problem, ownership and success criteria |
| [02 — Data boundary](packet/data-boundary.md) | Privacy and permitted data usage |
| [03 — Action surface map](packet/action-surface-map.md) | Capabilities and authorization |
| [04 — Plan](packet/plan.md) | Dependencies, recovery and stopping rules |
| [05 — Gates](packet/gates.md) | Human approval and release conditions |
| [06 — Premortem](packet/premortem.md) | Anticipated failures |
| [07 — Evidence](packet/evidence.md) | Claim-to-evidence mapping |
| [08 — Artifact](packet/artifact.md) | Installation and reproduction |
| [09 — Audit note](packet/audit-note.md) | Findings, remediation and remaining gaps |
| [10 — Transfer reflection](packet/transfer-reflection.md) | Delegation and lessons learned |

[Development friction and decision history](FRICTIONAL.md)

## 20. Known limitations

CheckedSQL currently has the following limitations:

- Narrow financial question coverage.
- Dependence on predefined business rules.
- Small and deliberately designed evaluation samples.
- Shared financial definitions across verification paths.
- Limited live model experimentation.
- Simulated recovery demonstrations.
- Locally declared reviewer identity.
- Limited protection against local evidence modification.
- Manual data retention and deletion responsibilities.
- Incomplete validation of enterprise deployment controls.

Correct financial reconciliation cannot establish
that the underlying business definition is appropriate.

## 21. Release decision

I decided NARROW because both calculations can agree on an incorrect definition of revenue. I authorize supervised educational demonstrations only.

CheckedSQL is suitable for supervised educational
demonstration and further experimentation.

Production financial reporting, payments and external
report distribution remain outside the authorized scope.

Broader deployment would require independent financial
review, authenticated authorization, stronger audit
storage, larger evaluation datasets and additional
live-model testing.

## 22. AI assistance and accountability

Claude contributed SQL generation, evaluation case
generation and technical critique.

ChatGPT assisted with implementation, test design,
documentation, interpretation, adjudication suggestions
and remediation planning.

AI-assisted judgments require human review.

The project owner retains responsibility for submitted
claims, financial definitions, evidence interpretation
and release decisions.

## 23. Author

**Siddhesh Vilas Nikam**

Master of Science in Information Systems  
Northeastern University, Boston

Academic project developed for INFO 7375,
Fall 2026.

---

CheckedSQL explores a practical question in agentic AI:

**How can an agent demonstrate that a financial answer
deserves human review before anyone relies on it?**


## 24. Reproducibility and supporting records

A clean submission archive was tested using a fresh
Python virtual environment.

The first execution exposed four failures associated
with unavailable Git metadata.

After correcting the implementation, a second clean
archive passed all 151 automated regression tests.

| Measurement | Initial | Corrected |
|---|---:|---:|
| Passing tests | 147/151 | 151/151 |
| Failed tests | 4 | 0 |
| Pass rate | 97.35% | 100% |

Both executions were owner-operated on the same
physical computer.

On December 20, a classmate completed the approval and export on another Mac. Claude Code handled setup and offline commands. See the [run record](STRANGER-RUN.md).

### Additional documentation

- [Reproducibility and stranger-run report](STRANGER-RUN.md)
- [Original reproduction failure](evidence/reproducibility/clean-run-before.json)
- [Corrected reproduction evidence](evidence/reproducibility/clean-run-after.json)
- [Sources and AI contribution disclosure](SOURCES.md)
- [Development reflections](FRICTIONAL.md)
