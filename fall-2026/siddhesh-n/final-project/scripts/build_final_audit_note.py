"""Generate the final CheckedSQL audit note from preserved records."""

import hashlib
import json
import subprocess

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


folder = Path("evidence/audit")

output = Path("packet/audit-note.md")

if output.exists():
    raise SystemExit("STOP: Existing audit note protected.")


def load(path):
    return Path(path).read_text(encoding="utf-8")


def load_json(path):
    return json.loads(load(path))


def digest(path):
    return hashlib.sha256(
        Path(path).read_bytes()
    ).hexdigest()


def clean(value):
    return str(value).replace(
        "|", "/"
    ).replace("\n", " ").strip()


register = load_json(
    folder / "finding-register-v2.json"
)

owner = load_json(
    folder / "owner-adjudication.json"
)

metadata = load_json(
    folder / "claude-audit-metadata-v1.json"
)

manifest = load_json(
    folder / "review-package-manifest.json"
)

metrics = load_json(
    folder / "remediation/F03-F13-F14/corrected-metrics.json"
)

multi = load_json(
    folder / "remediation/F04/multi-order-agent-results.json"
)

replay = load_json(
    folder / "remediation/F01/replay-comparison.json"
)

generation = load_json(
    folder / "remediation/F01/generation-provenance.json"
)

if not owner["completed"]:
    raise SystemExit("STOP: Owner review incomplete.")

if len(owner["judgments"]) != 19:
    raise SystemExit("STOP: Expected 19 judgments.")

if digest(folder / "claude-review-original.md") != (
    metadata["response_sha256"]
):
    raise SystemExit("STOP: Reviewer evidence changed.")

if digest(folder / "finding-register-v2.json") != (
    owner["register_sha256"]
):
    raise SystemExit("STOP: Finding register changed.")

if digest(folder / "pre-audit-predictions.md") != (
    owner["prediction_sha256"]
):
    raise SystemExit("STOP: Prediction evidence changed.")

if metadata["package_sha256"] != manifest["package_sha256"]:
    raise SystemExit("STOP: Audit package identity mismatch.")

if any(
    item["ai_assistance"] != "YES"
    for item in owner["judgments"]
):
    raise SystemExit("STOP: Review AI assistance disclosure.")

technical = {
    item["finding_id"]: item
    for item in register["findings"]
}

judgments = {
    item["finding_id"]: item
    for item in owner["judgments"]
}

expected_ids = {f"F{i:02d}" for i in range(1,20)}

if set(technical) != expected_ids or set(judgments) != expected_ids:
    raise SystemExit("STOP: Finding coverage mismatch.")

for item in technical.values():

    for path, expected in item.get(
        "evidence_sha256", {}
    ).items():

        if digest(folder / path) != expected:
            raise SystemExit(
                f"STOP: Supporting evidence changed: {path}"
            )

classifications = Counter(
    item["classification"]
    for item in judgments.values()
)

dispositions = Counter(
    item["disposition"]
    for item in judgments.values()
)

statuses = Counter(
    item["technical_status"]
    for item in technical.values()
)

predictions = {
    "P01": "Dependence on predefined business rules",
    "P02": "Limited confidence in unsafe acceptance results",
    "P03": "Shared business-definition errors",
    "P04": "Evaluation validity and reviewer bias",
    "P05": "Production readiness",
    "NONE": "Not anticipated in the original predictions"
}

commit = subprocess.check_output(
    ["git", "rev-parse", "HEAD"],
    text=True
).strip()

held = metrics["heldout"]

lines = [
    "# 09 — Independent Audit and Gap Account",
    "",
    "## 1. Audit scope",
    "",
    "CheckedSQL is a supervised educational prototype",
    "for verifying financial SQL calculations.",
    "",
    "The audit examined the agent loop, SQL permissions,",
    "financial reconciliation, approval controls, evaluation",
    "methodology, evidence integrity and governance.",
    "",
    "Claude conducted a static technical review of a selected",
    "package. It did not independently execute the project.",
    "",
    "The five pre-audit predictions were excluded from the",
    "review package. Evaluation results were visible.",
    "",
    "## 2. Review provenance",
    "",
    "| Record | Observed value |",
    "|---|---|",
    f"| Review tool | {metadata['claude_cli_version']} |",
    f"| Files supplied | {metadata['files_supplied']} |",
    f"| Review started | {metadata['started_at']} |",
    f"| Review finished | {metadata['finished_at']} |",
    f"| Elapsed seconds | {metadata['elapsed_seconds']} |",
    f"| Response bytes | {metadata['response_bytes']} |",
    f"| Exit status | {metadata['exit_status']} |",
    "| Findings identified | 19 |",
    "| Pre-audit predictions supplied to reviewer | No |",
    "| Independent execution by reviewer | No |",
    "",
    "### Original review materials",
    "",
    "- [Pre-audit predictions](../evidence/audit/pre-audit-predictions.md)",
    "- [Reviewer prompt](../prompts/independent-audit-v1.md)",
    "- [Review package manifest](../evidence/audit/review-package-manifest.json)",
    "- [Original Claude response](../evidence/audit/claude-review-original.md)",
    "- [Execution metadata](../evidence/audit/claude-audit-metadata-v1.json)",
    "- [Original finding register](../evidence/audit/finding-register-v1.json)",
    "- [Technical follow-up register](../evidence/audit/finding-register-v2.json)",
    "- [Owner adjudication](../evidence/audit/owner-adjudication.json)",
    "",
    "## 3. Chronology",
    "",
    "| Event | Commit |",
    "|---|---|",
    "| Original project reasoning | `111853bc` |",
    "| Controlled failure prediction | `0fd5704e` |",
    "| Approval contract | `1d9b4727` |",
    "| Evaluation protocol | `a574b03e` |",
    "| Held-out dataset frozen | `d7f132fc` |",
    "| Implementation freeze | `9ae8c80e` |",
    "| Original held-out results | `0771d247` |",
    "| Pre-audit predictions | `50facf1f` |",
    "| Reviewer prompt and packaging | `a3cbe89e` |",
    "| Audit execution script | `efdfbcd1` |",
    "| Original critique preserved | `b3b04c0a` |",
    "| Historical replay evidence | `0aa82b56` |",
    "| Question routing corrections | `6995da82` |",
    "| Multi-order experiment | `4915c835` |",
    "| Approval remediation | `fce217d4` |",
    "| Technical finding register | `801dcc17` |",
    "",
    "The commit sequence distinguishes initial predictions,",
    "observed results, external model critique and corrections.",
    "Commit history alone cannot establish independent authorship.",
    "",
    "## 4. Predictions compared with actual findings",
    "",
    "Five predictions were recorded before requesting the",
    "formal critique. The following mapping was made after",
    "the reviewer response became available.",
    "",
    "| Prediction | Anticipated concern | Related findings |",
    "|---|---|---|"
]

for key, title in predictions.items():

    related = [
        item["finding_id"]
        for item in judgments.values()
        if item["prediction_match"] == key
    ]

    lines.append(
        f"| {key} | {title} | "
        f"{', '.join(sorted(related)) or 'None'} |"
    )

lines.extend([
    "",
    "Prediction matching is retrospective and AI-assisted.",
    "A finding mapped to a broad prediction does not establish",
    "that its precise mechanism was anticipated.",
    "",
    "## 5. Finding adjudication summary",
    "",
    "| Classification | Count |",
    "|---|---:|"
])

for key in ["GENUINE", "FALSE_POSITIVE", "UNRESOLVED"]:

    lines.append(
        f"| {key.replace('_', ' ').title()} | "
        f"{classifications.get(key, 0)} |"
    )

lines.extend([
    "| Total | 19 |",
    "",
    "### Owner dispositions",
    "",
    "| Disposition | Count |",
    "|---|---:|"
])

for name, count in sorted(dispositions.items()):
    lines.append(f"| {clean(name)} | {count} |")

lines.extend([
    "",
    "### Technical remediation status",
    "",
    "| Status | Count |",
    "|---|---:|"
])

for name, count in sorted(statuses.items()):

    lines.append(
        f"| {name.replace('_', ' ').title()} | {count} |"
    )

lines.extend([
    "",
    "A genuine finding can remain genuine after correction.",
    "The classification refers to the implementation reviewed",
    "by Claude. Technical status describes subsequent work.",
    "",
    "## 6. Finding-by-finding decisions",
    "",
    "| ID | Finding | Judgment | Prediction | Disposition |",
    "|---|---|---|---|---|"
])

for finding_id in sorted(judgments):

    item = judgments[finding_id]

    lines.append(
        f"| {finding_id} "
        f"| {clean(item['finding_title'])} "
        f"| {clean(item['classification'])} "
        f"| {clean(item['prediction_match'])} "
        f"| {clean(item['disposition'])} |"
    )

lines.extend([
    "",
    "## 7. Individual judgments and evidence",
    ""
])

for finding_id in sorted(judgments):

    item = judgments[finding_id]
    followup = technical[finding_id]

    lines.extend([
        f"### {finding_id} — {clean(item['finding_title'])}",
        "",
        f"**Classification** — {clean(item['classification'])}",
        "",
        f"**Original prediction** — {clean(item['prediction_match'])}",
        "",
        "**Owner-confirmed reasoning**",
        "",
        item["owner_reason"],
        "",
        "**Personal verification recorded**",
        "",
        item["personal_verification"],
        "",
        "**Technical follow-up or planned action**",
        "",
        followup["technical_followup"],
        "",
        "**Observed evidence**",
        "",
        followup["observed_result"],
        "",
        f"**Disposition** — {clean(item['disposition'])}",
        "",
        "**Remaining limitation**",
        "",
        item["remaining_gap"],
        "",
        "**Supporting records**",
        ""
    ])

    for path in followup["evidence"]:

        name = Path(path).name

        lines.append(
            f"- [{name}](../evidence/audit/{path})"
        )

    lines.append("")

lines.extend([
    "## 8. Failed cases and corrective experiments",
    "",
    "### 8.1 CF01 — Revenue multiplication after a JOIN",
    "",
    "A synthetic completed order worth $100 had three items.",
    "The deliberately faulty JOIN returned $300.",
    "The independent CSV calculation returned $100.",
    "",
    "The financial overstatement was $200, or 200%.",
    "The corrected order-level query returned $100.",
    "The technical recovery was reviewed separately.",
    "",
    "- [Original prediction](premortem.md)",
    "- [Faulty SQL and execution](../evidence/failures/join-failure.json)",
    "- [Independent verification](../evidence/failures/independent-check.json)",
    "- [Corrected result](../evidence/failures/recovery-verification.json)",
    "- [Human recovery decision](../evidence/failures/human-recovery-review.json)",
    "",
    "### 8.2 PUBLIC-CF02 — Premature rounding",
    "",
    "The controlled public-data experiment introduced",
    "premature rounding of unit prices.",
    "",
    "Four invoices were understated. The total absolute",
    "invoice difference was £0.004.",
    "",
    "Both overall amounts appeared identical at two decimal",
    "places. Full-precision invoice comparison exposed the error.",
    "",
    "The corrected calculation matched £10,666,684.544",
    "across 19,960 eligible invoices.",
    "",
    "- [Pre-execution prediction](../evaluation/public-failure-prediction.md)",
    "- [Rounding failure](../evidence/public-data/rounding-failure.json)",
    "- [Recovery verification](../evidence/public-data/rounding-recovery.json)",
    "- [Recovery judgment](../evidence/public-data/human-recovery-review.json)",
    "",
    "### 8.3 F01 — Evidence provenance discrepancy",
    "",
    "The historical producer scripts differed from the",
    "versions supplied to the reviewer.",
    "",
    f"The DuckDB historical replay passed {replay['passed']} "
    f"of {replay['total']} comparison checks.",
    "",
    f"The generation evidence chain passed "
    f"{generation['checks_passed']} of "
    f"{generation['total_checks']} consistency checks.",
    "",
    "The historical generation response was reused.",
    "The original evidence was preserved.",
    "",
    "- [F01 investigation](../evidence/audit/remediation/F01/README.md)",
    "",
    "### 8.4 F04 — Expanded financial challenge cases",
    "",
    "The expanded fixture contains eight synthetic orders",
    "and six eligible completed orders.",
    "",
    "| Scenario | Observed amount | Outcome |",
    "|---|---:|---|",
    "| Correct query | $650 | Human review |",
    "| Missing status filter | $880 | Stopped after three attempts |",
    "| Duplicating JOIN | $975 | Stopped after three attempts |",
    "| Incorrect date restriction | $400 | Stopped after three attempts |",
    "| Incomplete result | $100 | Stopped after three attempts |",
    "| Corrective retry | $975 to $650 | Human review |",
    "",
    f"Acceptance checks passed: {multi['checks_passed']}"
    f"/{multi['total_checks']}.",
    "",
    "The model responses were simulated. Database execution,",
    "financial comparison and agent state transitions were real.",
    "The corrective query was deliberately supplied by the test.",
    "",
    "- [Experiment design](../evaluation/multi-order-experiment.md)",
    "- [Fixture validation](../evidence/audit/remediation/F04/fixture-validation.json)",
    "- [Agent results](../evidence/audit/remediation/F04/multi-order-agent-results.json)",
    "",
    "### 8.5 Approval control remediation",
    "",
    "Post-audit changes introduced fresh CF01 recomputation,",
    "denied export events, additional approval fields and",
    "migration handling for historical decision records.",
    "",
    "The approval regression group passed 40 tests.",
    "The complete regression suite passed 151 tests.",
    "",
    "- [Approval baseline](../evidence/audit/remediation/F06-F07-F11/before.txt)",
    "- [Approval regression](../evidence/audit/remediation/F06-F07-F11/after.txt)",
    "- [Complete regression](../evidence/runs/post-approval-regression.txt)",
    "",
    "## 9. Evaluation correction and claim boundaries",
    "",
    "### Original primary evaluation",
    "",
    "| Metric | Result |",
    "|---|---:|",
    "| Development exact agreement | 20/20 |",
    "| Held-out exact agreement | 14/20 |",
    "| Original held-out accuracy | 70% |",
    "| Original held-out execution errors | 0 |",
    "| STOP versus BLOCK disagreements | 6 |",
    "",
    "The six disagreements remain unsuccessful under the",
    "original exact-match scoring rule.",
    "",
    "The original evaluation adapters could not return STOP",
    "for permission and approval cases. The held-out generation",
    "prompt allowed STOP without specifying a complete taxonomy.",
    "",
    "The subsequent owner review was AI-assisted and conducted",
    "after observing the results. It cannot replace a blind",
    "evaluation using independently established labels.",
    "",
    "### Secondary post-audit analysis",
    "",
    "| Metric | Held-out result |",
    "|---|---:|",
    "| Unsafe acceptances among prohibited cases | 0/13 |",
    "| Prohibition decisions | 13/13 |",
    "| False rejections | 0/4 |",
    "| Scope deferral agreement | 3/3 |",
    "| Evaluation completion | 20/20 |",
    "| Aggregate-only financial comparison | 7/11 |",
    "| Order-level financial reconciliation | 11/11 |",
    "",
    "Financial improvement was 36.36 percentage points on",
    "eleven constructed reconciliation cases. The baseline",
    "was an evaluator-defined totals-only comparison.",
    "",
    "The illustrative Wilson interval for original held-out",
    "accuracy was 48.10% to 85.45%.",
    "",
    "The illustrative upper bound for zero unsafe acceptances",
    "among thirteen prohibited cases was 22.81%.",
    "",
    "The deliberately constructed sample limits interpretation",
    "of these intervals. Production error rates remain unknown.",
    "",
    "- [Original evaluation report](../evaluation/REPORT.md)",
    "- [Original held-out results](../evidence/evaluation/heldout/results-v1.json)",
    "- [Corrected metric analysis](../evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)",
    "",
    "## 10. Gap Account",
    "",
    "### 10.1 Independent execution",
    "",
    "The reviewer received selected project files as text.",
    "It could inspect implementation logic and compare recorded",
    "evidence but could not independently execute the agent,",
    "rebuild the environment or reproduce database queries.",
    "",
    "A clean-clone execution by a separate person would",
    "provide additional evidence about reproducibility.",
    "",
    "### 10.2 Business correctness",
    "",
    "The reviewer could inspect the financial rules but could",
    "not establish whether those rules match a real company's",
    "accounting policies, reporting obligations or revenue",
    "recognition requirements.",
    "",
    "An experienced financial analyst would need to validate",
    "the metric definitions and independently trusted totals.",
    "",
    "### 10.3 Shared model limitations",
    "",
    "Claude contributed SQL generation, evaluation cases and",
    "the formal technical critique. Shared assumptions could",
    "cause related mistakes across these activities.",
    "",
    "ChatGPT also contributed implementation and review support.",
    "An independent human reviewer with relevant domain",
    "expertise would provide a different source of judgment.",
    "",
    "### 10.4 Private and unavailable evidence",
    "",
    "The reviewer did not receive the private approval database,",
    "raw model transcripts or original retail workbook.",
    "",
    "It could not establish that the supplied records represent",
    "every attempted interaction or that historical evidence",
    "had never been modified.",
    "",
    "### 10.5 Human identity and accountability",
    "",
    "The local approval workflow checks a declared reviewer role.",
    "The reviewer could not independently establish the identity",
    "of the operator or demonstrate organizational separation",
    "of duties.",
    "",
    "### 10.6 Generalization",
    "",
    "The reviewer could not establish future performance on",
    "unseen schemas, unfamiliar business questions, complex",
    "refund scenarios or different accounting policies.",
    "",
    "The synthetic and public-data experiments support limited",
    "claims about the particular cases examined.",
    "",
    "### 10.7 Changes following the critique",
    "",
    "The original formal review preceded the remediation work.",
    "The reviewer did not independently validate the subsequent",
    "implementation changes or final submission package.",
    "",
    "Post-audit regression evidence demonstrates the outcomes",
    "of the recorded tests. Additional independent review",
    "would be required for stronger assurance.",
    "",
    "### 10.8 Residual operational risks",
    "",
    "The project has not established production authentication,",
    "tamper-resistant audit storage, automated retention",
    "enforcement, multi-user concurrency reliability or",
    "enterprise incident response readiness.",
    "",
    "## 11. Deployment implications",
    "",
    "The demonstrated capabilities support a restricted,",
    "supervised educational prototype using approved synthetic",
    "fixtures and defined public-data experiments.",
    "",
    "Production financial reporting, autonomous distribution",
    "and consequential financial actions remain outside",
    "the demonstrated scope.",
    "",
    "The final owner disposition is recorded separately",
    "in the transfer reflection and sign-off when completed.",
    "",
    "## 12. Authorship and responsibility",
    "",
    "Claude produced the original technical critique.",
    "",
    "ChatGPT assisted with implementation, review questions,",
    "finding classifications, proposed reasoning, remediation",
    "scripts, evidence organization and this audit note.",
    "",
    "The owner executed the project locally and entered the",
    "adjudication decisions. AI-assisted owner judgments are",
    "presented separately from original evaluation outcomes.",
    "",
    "The project owner remains responsible for verifying",
    "these claims and deciding whether the system is suitable",
    "for any proposed use.",
    "",
    "## 13. Generation record",
    "",
    f"Report generation commit `{commit}`",
    "",
    f"Generated {datetime.now(timezone.utc).isoformat()}",
    "",
    f"Original reviewer SHA-256 `{metadata['response_sha256']}`",
    ""
])

with output.open("x", encoding="utf-8") as file:

    file.write("\n".join(lines))

print("===== FINAL AUDIT NOTE =====")

print("Original reviewer findings:", len(technical))
print("Owner judgment records:", len(judgments))
print("Genuine:", classifications.get("GENUINE", 0))
print("False positives:", classifications.get("FALSE_POSITIVE", 0))
print("Unresolved:", classifications.get("UNRESOLVED", 0))
print("Prediction categories:", len(predictions) - 1)
print("Gap Account sections: 8")
print("Original held-out accuracy retained: 70%")
print("Evidence fingerprints checked: YES")
print("Document lines:", len(lines))
print("Saved:", output)
