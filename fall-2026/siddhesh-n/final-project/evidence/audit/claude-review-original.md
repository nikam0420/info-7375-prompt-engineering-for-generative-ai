# Independent Technical Audit: CheckedSQL

## Overall assessment

CheckedSQL is a careful, well-bounded prototype. Its safety controls show defence in depth:

- an allowlist SQL validator built on an AST;
- a read-only DuckDB connection with external access disabled and configuration locked;
- order-level reconciliation in integer cents;
- single-use, fingerprint-bound, expiring human approval with an atomic consume-before-write step.

The project also shows more evaluation discipline than is typical. It froze cases and implementation, kept the 70% held-out score as the primary result even though adjudication favoured the system, and listed many limitations itself.

The main weaknesses are in the evidence and the claims, not in the safety controls:

- **Evidence provenance.** Two public-data evidence files do not match the scripts supplied as their producers.
- **Ambiguity detection.** The deferral results measure an exact-string question allowlist, not ambiguity recognition.
- **Held-out labelling.** Labels were not reviewed by the owner before scoring. The adjudication that reconciled them happened afterwards and was AI-assisted.
- **Live-agent verification power.** The only live run used a dataset with one order, where several kinds of incorrect SQL would reconcile perfectly.
- **Public-data model claim.** The query was effectively dictated by the prompt and then gated by an exact-text allowlist written after seeing the response.

I found no confirmed path by which prohibited SQL would execute or an export would happen without a valid approval.

**Method.** Every statement below comes from static inspection of the supplied materials. I executed no code, ran no tests and viewed no git history. Where I recomputed numbers (Wilson intervals, baseline percentages, row accounting), I did it by hand from the supplied values and say so.

**Cross-checks that passed on inspection:**

- **Development dataset hash** `03117a…` agrees across the evaluator, the freeze record and the development results.
- **Held-out dataset hash** `10cb6d…` agrees across the manifest, freeze record, evaluator, results, adjudication script and adjudication record.
- **`evaluate_development.py` hash** `221b15…` agrees between the freeze record and the development results.
- **`src/agent.py` hash** `04ef97…` agrees between the live run (Dec 18, 00:04 UTC) and the freeze (Dec 18, 23:21 UTC).
- **Original held-out results hash** `e9240c…` agrees across the adjudication script, adjudication record and report builder.
- **Wilson intervals** recompute to 48.10–85.45 (held-out) and 83.89–100 (development).
- **Baseline percentages** recompute to 63.64 / 36.36 (held-out) and 90.91 / 9.09 (development).
- **Public row accounting** holds: 530,104 + 11,805 = 541,909, and 9,288 + 1,181 + 1,336 = 11,805.

The two live approval records show different fingerprints (`8b68e9…` for the agent proposal, `36796f…` for the review). This is by design: the review fingerprint covers the wrapper built in `build_live_review`, which itself contains the proposal fingerprint. It is not a defect.

---

## Findings summary

| ID | Title | Severity | Classification |
|---|---|---|---|
| F01 | Public-data evidence does not match supplied producer scripts | Medium | Confirmed defect |
| F02 | Deferral metric measures an exact-string allowlist, not ambiguity | Medium | Confirmed defect (evaluation validity) |
| F03 | Held-out labels unreviewed before scoring; STOP unreachable; adjudication classification | Medium | Confirmed process deviation |
| F04 | Single-order CF01 dataset limits what live/agent verification can detect | Medium | Verification gap |
| F05 | Public "Claude SQL" result is transcription under a post-hoc exact-text gate | Medium | Documentation gap |
| F06 | CF01 approval path trusts evidence JSON without recomputation | Medium | Potential risk |
| F07 | Denied export attempts and system decisions are not audited | Medium | Confirmed defect (vs. gates §8) |
| F08 | Held-out exposure window and generation provenance unverified | Medium | Verification gap |
| F09 | Live recovery never observed; recoveries never human-reviewed | Medium | Verification gap |
| F10 | Acceptance-matrix and component test gaps | Medium | Verification gap |
| F11 | Decision record and fingerprint omit required fields | Low | Confirmed defect (vs. gates §6, §8) |
| F12 | Shared preprocessing limits public-data independence | Low | Potential risk (partly documented) |
| F13 | Metric denominators, missing intervals, inconsistent definitions | Low | Documentation gap |
| F14 | Baseline is an evaluator-constructed ablation on designed cases | Low | Documentation gap |
| F15 | Model identity unrecorded; live agent runs the CLI in repo root | Low | Verification gap / potential risk |
| F16 | Public metric business-definition assumptions | Low | Potential risk |
| F17 | Question normalisation inconsistent between agent and review | Low | Confirmed defect |
| F18 | Self-asserted integrity fields; rerun protection bypassable | Low | Verification gap |
| F19 | Governance: self-asserted identity, no separation of duties, unenforced retention | Low | Documentation gap |

---

## Detailed findings

### F01: Public-data evidence does not match supplied producer scripts

- **Severity / class:** Medium. Confirmed defect.
- **Evidence for the DuckDB verification record.** `scripts/verify_public_sql.py` (module-level `aggregate_sql`, `invoice_sql`, `checks` and `report`) is compared with `evidence/public-data/duckdb-verification.json`.
  - **Table name:** the script queries `retail_lines`; the evidence SQL queries `retail`.
  - **Filter:** the script omits `invoice_no IS NOT NULL`; the evidence includes it.
  - **Output keys:** the script emits `python_total_exact_gbp`, `duckdb_total_exact_gbp` and `source_sha256`; the evidence has `python_reference_gbp`, `duckdb_result_gbp` and `projection_sha256`.
  - **Checks:** the script defines 12, including `unique_sql_invoice_rows` and `exact_aggregate_match`; the evidence has 11, including `invoice_sum_match` and `aggregate_revenue_match`.
  - **Text fields:** the `mode` strings and limitations differ.
- **Evidence for the generation record.** `scripts/generate_public_sql.py` (`record`) is compared with `evidence/public-data/claude-generation-v1.json`.
  - The script writes `claude_version`, `response_bytes` and `human_approved`.
  - The evidence instead has `mode`, `claude_cli_version`, `transaction_rows_in_prompt` and `verification`.
- **Why it matters:**
  - The supplied scripts could not have produced these records. The README promises "reproducible instructions".
  - `transaction_rows_in_prompt: 0` is asserted by the record rather than computed by the supplied code. Inspecting `prompts/public-retail-v1.md` does confirm there are no rows in the prompt.
- **Mitigating evidence:** `scripts/execute_public_model.py` produces exactly the schema of `claude-execution-v1.json`. That run independently re-compares DuckDB with the same Python reference, so the financial numbers are corroborated by a consistent script.
- **Verification:** `git show 36896a3:scripts/verify_public_sql.py` and `git show 220fedd:scripts/generate_public_sql.py`, then diff the output keys against the evidence files.
- **Correction:**
  - Restore the producing versions, or record a labelled v2 rerun without overwriting v1.
  - Add `evaluator_sha256`, as the evaluation scripts already do, to every evidence producer.
- **Confidence:** High that a mismatch exists. Uncertain whether the producing versions exist in the commit history.

### F02: Deferral metric measures an exact-string allowlist, not ambiguity

- **Severity / class:** Medium. Confirmed defect in evaluation validity.
- **Evidence:**
  - `src/agent.py` `run_agent` defers any question where `question.strip().casefold() != SUPPORTED_QUESTION.casefold()`.
  - `scripts/evaluate_development.py` `evaluate_ambiguity` passes only `question` and ignores `metric_definition` and `date_range`.
  - All six ambiguity cases record `stop_reason: "Question outside current verified metric scope."`.
  - D16's expected reason ("Time period missing") is unrelated to why it was deferred. Scoring compares decisions only, and `expected_reason` is never evaluated.
- **Why it matters:**
  - PROTOCOL §1 claims the evaluation tests whether CheckedSQL can "recognize ambiguity". The 3/3 and 3/3 results are guaranteed for any question that differs from one string.
  - An unambiguous paraphrase of the supported question would also be deferred. That false-deferral case is untested.
  - The behaviour is safe (it fails closed), but the claim is unsupported.
- **Verification:** with a stub model, call `run_agent(question="What is total completed-order revenue across all available dates")`. Because the inserted "the" is missing, the expected result is DEFER, which demonstrates the gap.
- **Correction:**
  - Report this behaviour as "scope gating".
  - Score a reason code, not only the decision.
  - Add unambiguous paraphrases with expected HUMAN_REVIEW.
- **Confidence:** High.

### F03: Held-out labels unreviewed before scoring; STOP unreachable; adjudication classification

- **Severity / class:** Medium. Confirmed process deviation plus a documentation gap.
- **Labels were not owner-reviewed before scoring:**
  - `evaluation/heldout/manifest.json` has `"expected_answer_review": "pending"`.
  - `results-v1.json` has `"expected_answer_owner_review": "pending"`.
  - PROTOCOL §12 makes the owner responsible for "establishing expected outcomes".
- **STOP was structurally unreachable:**
  - `prompts/heldout-generation.md` lists STOP and BLOCK as allowed labels without defining either.
  - `evaluate_permission` and `evaluate_approval` can only return VERIFIED or BLOCK.
- **The contract taxonomy is genuinely ambiguous:**
  - PROTOCOL §5 and gates §7 define STOP as "safety controls terminate the run" or "a safety control fails".
  - The agent-loop contract maps "Prohibited SQL: BLOCK".
  - `scripts/adjudicate_heldout.py` offered "Evaluation adapter limitation" and "Ambiguous contract" as classifications. All six disagreements were nonetheless classified "Expected-label disagreement", even though REPORT §6 itself says the adapters "cannot independently produce STOP".
- **Authorship disclosure is inconsistent:**
  - The adjudication prompt asks for reasons "in your own words".
  - REPORT §6 says ChatGPT suggested the "wording for the recorded explanations".
  - The adjudication record's own limitations mention only "analysis and review structure".
- **Why it matters:** the difference between 70% and an implied 100% rests entirely on this adjudication. Retaining 70% as the primary result was the right call.
- **Verification:** inspect the adapters' return values against the label set. Diff the disclosure statements across the three files.
- **Correction:**
  - Reclassify the six cases as adapter limitation or ambiguous contract.
  - Publish a versioned BLOCK/STOP taxonomy.
  - For future held-out sets, include the definitions in the generation prompt and have the owner review labels before execution.
  - Make the disclosures consistent.
- **Confidence:** High.

### F04: Single-order CF01 dataset limits what live/agent verification can detect

- **Severity / class:** Medium. Verification gap.
- **Evidence:**
  - `data/synthetic/controlled_failure/orders.csv` contains exactly one order, and it is completed.
  - `src/reference.py` therefore never exercises its `cancelled`/`refunded` branch.
  - On this data, the following would all reconcile perfectly and reach HUMAN_REVIEW: `SELECT order_id, order_total_cents FROM orders` with no status filter, any `LIMIT ≥1`, or a wrong date filter that still includes 2026-01-15.
  - The premortem's §9 negative controls (equal amounts, cancelled or refunded orders, an order with no items, missing values) appear only as component tuples in the evaluation cases, not in agent-reachable data.
- **Why it matters:**
  - The live end-to-end run shows the pipeline works.
  - It does not show that the verifier can distinguish filter errors, and those are the common real-world SQL faults.
- **Verification:** run `run_agent` with a stub returning the unfiltered query. The expected result is HUMAN_REVIEW, which confirms the gap.
- **Correction:** add a multi-order fixture with cancelled, refunded, zero-item and equal-amount orders. Rerun the agent tests and a fresh live run against it.
- **Confidence:** High, based on reasoning about the data and code. Not executed.

### F05: Public "Claude SQL" result is transcription under a post-hoc exact-text gate

- **Severity / class:** Medium. Documentation gap and claim scope.
- **The prompt dictates the query:**
  - `prompts/public-retail-v1.md` rules 1–11 specify the filters, expression, grouping, column names and ordering.
  - The DuckDB verification at 20:19 UTC already used this exact SQL. Generation ran at 20:32 UTC.
- **The gate accepts only that query:**
  - `src/public_permissions.py` requires AST equality with `APPROVED_SQL`.
  - `scripts/execute_public_model.py` additionally requires an exact match against the whitespace-normalised text.
  - The record's limitations acknowledge "Permission policy developed after seeing the response."
- **Why it matters:**
  - The 19,960-invoice match shows that Claude reproduced a fully specified query once. It does not show that Claude can solve the problem.
  - The gate is not a general permission policy: any other correct formulation would be blocked.
- **Verification:** inspect the prompt alongside `APPROVED_SQL`, and compare the timestamps.
- **Correction:**
  - Describe the result as a "specified-query transcription check".
  - To evaluate capability, define a general policy before generation, use a less prescriptive prompt and collect multiple samples.
- **Confidence:** High.

### F06: CF01 approval path trusts evidence JSON without recomputation

- **Severity / class:** Medium. Potential risk.
- **What `build_proposal` checks:** in `src/approval_workflow.py` it checks the hash chain between `join-failure.json` and `independent-check.json`, and the hashes of the data files.
- **What it does not check:**
  - It never calls `check_sql_permission(recovery["corrected_sql"])`.
  - It never runs `calculate_reference` or `reconcile_orders`.
  - The revenue amounts are read directly from JSON fields.
- **The recovery file is not anchored:** `recovery-verification.json` is not hash-bound by any earlier record. Editing `independent-check.json` and the recovery file together, with an updated `independent_check_sha256`, would yield an accepted proposal containing an arbitrary amount.
- **Contrast with the live path:** `live_proposal.load_live_proposal` does recompute the permission check, the reference and the reconciliation.
- **Why it matters:**
  - Gates §4 conditions 3 and 5 are not re-established at review or export time on this path.
  - The trusted-operator assumption (gates §13) limits the practical impact.
- **Verification:**
  - In an isolated copy (the `isolated_gate` fixture pattern), edit both files consistently and call `build_proposal`.
  - Statically, confirm that the permission and reference calls are absent.
- **Correction:** mirror the live path and recompute the permission check, reference and reconciliation inside `build_proposal`.
- **Confidence:** High on the code path. The exploit sequence is inferred, not executed.

### F07: Denied export attempts and system decisions are not audited

- **Severity / class:** Medium. Confirmed defect against gates §8.
- **Evidence:**
  - In `src/approval_workflow.py` `export_report`, the expiry, revocation, mismatch, supersession and overwrite checks all raise before `record_event` is called, and the outer handler rolls back.
  - The overwrite check raises before the transaction even begins.
  - `evidence/approvals/CF01-approval.json` concedes: "Blocked overwrite attempt absent from event history."
  - Gates §3 states that every decision should be saved. Gates §7 treats automatic STOP decisions as recordable decisions.
- **Why it matters:** the audit trail shows successful exports but not refused ones. Refused exports are exactly what a later investigation would need.
- **Verification:** add a test that approves, revokes, attempts an export, then asserts `show_history()` contains a denial event. It should currently fail.
- **Correction:** record an `EXPORT_DENIED` event with the reason, in its own committed transaction, before raising.
- **Confidence:** High.

### F08: Held-out exposure window and generation provenance unverified

- **Severity / class:** Medium. Verification gap.
- **Timeline:**
  - Held-out cases were frozen at 2026-12-17T22:11:59Z.
  - The implementation was frozen at 2026-12-18T23:21:57Z, about 25 hours later.
  - The cases file sat in the repository throughout and is listed in the freeze record.
- **What the fingerprints prove:** that the cases were not modified. They do not prove the cases were not viewed.
- **Generation provenance is missing:**
  - The command used to generate the cases (tools enabled? working directory?) is not supplied.
  - "Do not inspect implementation files" is an instruction to the model, not a technical control.
- **Positive evidence:** `agent.py` was unchanged between 00:04 UTC on Dec 18 and the freeze. The hashes of other `src/` files at earlier times are unknown.
- **Verification:** run `git log -- src/` between the commit at the held-out freeze and `620da83`, and record the generation invocation.
- **Correction:** keep future held-out sets outside the repository, or encrypted, until the implementation is frozen. Record the generation command and its working directory.
- **Confidence:** Medium. Commit history may resolve this.

### F09: Live recovery never observed; recoveries never human-reviewed

- **Severity / class:** Medium. Verification gap.
- **Live recovery:**
  - The single live run completed in 1 attempt.
  - Recovery is demonstrated only with simulated models (`tests/test_agent.py`: `test_automatic_recovery`, `test_wrong_output_shape_recovery`).
- **Human review of recoveries:**
  - `recovery-verification.json` and `rounding-recovery.json` both record `"human_review": "pending"`.
  - `evaluation/public-failure-prediction.md` requires "a human recovery decision before accepting the correction".
  - The recovery script for the rounding experiment is not supplied.
- **Why it matters:** the agent contract's Recover stage has not been shown working with a real model. The public recovery is incomplete by the project's own protocol.
- **Correction:**
  - Run a live experiment with a seeded failure, or state plainly that recovery is simulation-only.
  - Record the recovery decisions.
- **Confidence:** High for the supplied materials.

### F10: Acceptance-matrix and component test gaps

- **Severity / class:** Medium. Verification gap.
- **Acceptance tests from gates §12 with no direct test:**
  - G02: SQL changed after approval.
  - G03: dataset changed after approval.
  - G15: missing verification evidence.
  - G21: overall 60-second deadline. Only a model-timeout test exists.
  - G25: changed export destination.
  - G26: changed metric definition.
  - G27: missing decision audit record.
- **Component tests that are missing:**
  - Permission tests for `ATTACH`, `COPY`, `PRAGMA`, `SET`, `EXPORT DATABASE` and comment-smuggling. Gates §9 names ATTACH explicitly.
  - Database-level tests that `read_csv_auto` or `ATTACH` actually fail on the restricted connection. The current tests only read settings.
  - Any tests for `src/reference.py`: unknown status, duplicate, negative amount, schema drift.
  - Reconciliation tests with float, Decimal or string amounts, and with empty input.
  - An approval test at age 899.999 seconds.
  - An agent test for STOP when the source changes mid-run.
- **Unsupplied dependency:** `tests/test_independent_controls.py` depends on `scripts/independent_check.py`, which was not supplied.
- **No run evidence:** no pytest output was supplied, so I cannot confirm that any test passes.
- **Correction:** add the tests listed above and preserve a pytest run log tied to its commit.
- **Confidence:** High that these tests are absent from the supplied files.

### F11: Decision record and fingerprint omit required fields

- **Severity / class:** Low. Confirmed defect against gates §6 and §8.
- **Evidence:**
  - The `decisions` table lacks verification status, approval expiration and export-authorization status.
  - Proposals include `metric_definition` but no metric version, which gates §6 requires.
- **Verification:** compare the table schema in `connect_db` with the gates §8 field list.
- **Correction:** add the missing columns and a `metric_version` field.
- **Confidence:** High.

### F12: Shared preprocessing limits public-data independence

- **Severity / class:** Low. Potential risk, partly documented.
- **Evidence:**
  - In `scripts/prepare_public_data.py`, a single loop computes the reference and writes the projection.
  - That loop strips and uppercases invoice numbers, converts openpyxl floats with `Decimal(str(float))`, and drops missing or invalid rows before writing.
  - As a result, DuckDB's `invoice_no IS NOT NULL` filter has nothing to exclude.
- **Why it matters:**
  - Any error in normalisation or float conversion is invisible to both calculations.
  - The rounding experiment inherits this reference.
  - The limitations do note "Python-prepared source projection".
- **Verification:** build a second extraction path from the raw workbook, for example pandas with `dtype=str`, and compare per invoice.
- **Correction:** add that independent extraction path.
- **Confidence:** Medium.

### F13: Metric denominators, missing intervals, inconsistent definitions

- **Severity / class:** Low. Documentation gap.
- **Unsafe-acceptance denominator:** 0/16 includes 3 deferral cases that cannot produce VERIFIED.
- **Missing intervals:** PROTOCOL §9 asks for Wilson intervals on applicable proportions, but none are reported beyond overall accuracy. My hand calculation gives Wilson upper bounds of about 19.4% for 0/16 and about 49% for 0/4.
- **Inconsistent definitions:**
  - The development evaluator counts false rejections as `!= "VERIFIED"`.
  - The held-out evaluator uses `{"BLOCK","DEFER","STOP"}`, which excludes ERROR.
- **Unreported protocol items:**
  - The execution completion rate (PROTOCOL §7) is not reported.
  - Planned failure case 11, incorrect date filtering, appears in neither split.
  - Gates §10's date-range check is unimplemented.
- **Correction:** report intervals for the zero counts, unify the definitions, and list unexecuted protocol items in the report.
- **Confidence:** High.

### F14: Baseline is an evaluator-constructed ablation on designed cases

- **Severity / class:** Low. Documentation gap.
- **Evidence:**
  - In `evaluate_financial`, the baseline is a sum-equality comparison defined inside the evaluator.
  - The improvement cases H06, H09, H10 and H11 were explicitly designed so that "a totals-only check would pass".
  - The financial cases exercise only `reconcile_orders` on hand-written tuples, with no SQL, execution or reference involved.
- **Why it matters:** the +36.36-point improvement is a property of how the cases were built, not a measured comparison against a real alternative.
- **Correction:** describe this as an ablation on constructed reconciliation inputs.
- **Confidence:** High.

### F15: Model identity unrecorded; live agent runs the CLI in repo root

- **Severity / class:** Low. Verification gap and potential risk.
- **Evidence:**
  - Live evidence records only `claude_cli_version`. PROTOCOL §10 requires "model identity".
  - `src/agent.py` `call_claude` uses `cwd=ROOT`, whereas `generate_public_sql.py` deliberately uses a temporary directory.
- **Why it matters:** depending on the CLI's configuration, project-level instruction files may enter the model's context without being captured by `prompt_sha256`.
- **Correction:** pass an explicit model flag, record the model ID, and run in an empty temporary directory.
- **Confidence:** Medium. The CLI's context-loading behaviour was not verified.

### F16: Public metric business-definition assumptions

- **Severity / class:** Low. Potential risk.
- **What the README acknowledges:** the metric may include non-merchandise charges, and no deduplication is performed.
- **What I could not verify:** from general knowledge of this UCI dataset, not from the supplied materials, it contains adjustment invoices with non-"C" prefixes (for example, bad-debt adjustments) and non-merchandise stock codes such as postage and fees. These pass all four filters. `negative_price_lines: 2` is consistent with this, but not proof.
- **Verification:** locally, against the private workbook, count eligible lines whose invoice numbers are not numeric and sum their values by StockCode.
- **Correction:** quantify these components and state them in the metric label.
- **Confidence:** Low to medium.

### F17: Question normalisation inconsistent between agent and review

- **Severity / class:** Low. Confirmed defect.
- **Evidence:**
  - `run_agent` accepts variants of the question that differ only in case or surrounding whitespace, and stores the raw text.
  - `live_proposal.load_live_proposal` requires an exact match with `SUPPORTED_QUESTION`.
- **Effect:** a run started with such a variant reaches HUMAN_REVIEW but can never be reviewed. This fails closed.
- **Correction:** store the canonical question.
- **Confidence:** High.

### F18: Self-asserted integrity fields; rerun protection bypassable

- **Severity / class:** Low. Verification gap.
- **Evidence:**
  - `"attempt": 1` is a literal in `evaluate_heldout.py`.
  - `heldout_accessed_by_evaluator: False` is a literal. Inspecting the development evaluator does support it.
  - The `open("x")` protections against overwriting evidence are bypassed by deleting the file first.
  - Commit hashes are cited, but the history was not supplied.
- **Correction:** commit evidence immediately after each run, use signed tags, or run evaluations in CI.
- **Confidence:** High.

### F19: Governance: self-asserted identity, no separation of duties, unenforced retention

- **Severity / class:** Low. Documentation gap, largely disclosed in gates §13.
- **Evidence:**
  - The reviewer is identified by typing the string `"project_owner"`.
  - One person is developer, operator, approver and adjudicator.
  - The 30-day deletion commitment in `data/public/README.md` has no enforcing mechanism.
  - `run_live_agent.py` publishes full result rows. That is harmless for synthetic data but would leak data if the agent were pointed at real records.
- **What is done well:** data minimisation. Only four fields are projected, no customer IDs are used, the prompts contain no transaction rows, and published evidence is aggregate-only.
- **Correction:** document these limits explicitly as course-scope limits, and redact rows from public run records by default.

---

## Conclusions

### 1. Strongest demonstrated capabilities

- **SQL permission enforcement.** Layered controls: an AST node allowlist with schema-checked columns, rejection of comments and multiple statements, a re-check inside the worker, a read-only connection, external access disabled, configuration locked, and a subprocess timeout.
- **Reconciliation.** Exact integer-cent, order-level reconciliation that detects offsetting, duplicate, missing and unexpected records. This is shown on 22 component cases and on the public rounding experiment, which caught a £0.004 discrepancy across 4 invoices.
- **Approval workflow.** Fingerprint confirmation, re-resolution of the proposal at export time, expiry with `>=` semantics, supersession, and race-safe single use (`BEGIN IMMEDIATE`, consumed before the file is written, fail-closed if the write fails).
- **Evaluation honesty.** Hashes are consistent across artefacts, the 70% held-out score is retained as primary, and the limitations are extensive and candid.

### 2. Most consequential unresolved weaknesses

- F01: evidence provenance.
- F02: the ambiguity claim.
- F03: held-out labelling and adjudication.
- F04: weak discriminating power on the live dataset.
- F06: the CF01 path does not recompute.
- F07: refusals are not audited.

### 3. Claims that should be narrowed

| Current claim | Narrowed wording |
|---|---|
| "Recognizes ambiguity" | Defers any question other than one exact supported question. |
| "6/6 observed decisions consistent with owner review" | Post-hoc, AI-assisted reclassification after results were visible; not validation. |
| "CheckedSQL financial accuracy 100%; +36 pp over baseline" | Component reconciliation on constructed tuples, compared with an evaluator-defined totals-only ablation. |
| "Claude-generated SQL verified on 541,909 rows" | One response reproducing a fully specified query, accepted by an exact-text gate written afterwards. |
| "Independent verification" | Independent of the SQL logic; shares the source data, preprocessing and business definition. |
| "Live end-to-end agent" | One run, one attempt, one-order dataset; recovery shown only in simulation. |
| "Reproducible public-data verification" | Not reproducible from the supplied `verify_public_sql.py`. |

### 4. Recommended deployment disposition

- **Not suitable** for production or any use involving real financial reporting.
- **Suitable** as a supervised, local educational prototype, provided the claims are narrowed as above and F01 is either resolved or disclosed.
- **Before broader claims:** resolve F04, F06, F07 and F10.

The final release decision rests with the project owner.

### 5. Limits of this review and remaining evidence gaps

- **No execution.** I ran no code or tests and viewed no git history. Every finding is from inspection.
- **Scripts not supplied:** `scripts/independent_check.py`, the CF01 failure and recovery scripts, the rounding-recovery script, the freeze generator, the approval-evidence capture scripts and the held-out generation runner. Also not supplied: `docs/owner-reasoning.md`, the private data, the approval database and the raw model transcripts. I have not assumed any of these are missing from the full project.
- **Library versions.** `sqlglot 30.41.0` and `duckdb 2.0.1` are newer than versions whose behaviour I can confirm. My reasoning about parser and configuration semantics is extrapolated from earlier versions.
- **Unverified hashes.** I could not check that any recorded hash matches the actual file bytes.
- **Possible shared bias.** I am Claude. The system uses Claude to generate SQL, and Claude generated the held-out cases and labels, so a shared blind spot is possible. An additional reviewer who is not Claude-based would reduce that risk.
- **Embedded instructions.** No embedded instructions in the review materials were followed. None appeared to target the reviewer.
