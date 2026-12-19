"""Record post-audit technical progress without inventing owner judgments."""

import hashlib
import json
import re
import subprocess

from datetime import datetime, timezone
from pathlib import Path


folder = Path("evidence/audit")

source = folder / "finding-register-v1.json"

output = folder / "finding-register-v2.json"

if output.exists():
    raise SystemExit("STOP: Existing register protected.")

original = json.loads(source.read_text())

if len(original["findings"]) != 19:
    raise SystemExit("STOP: Unexpected finding count.")


def load_json(filename):
    return json.loads(Path(filename).read_text())


def fingerprint(filename):
    return hashlib.sha256(
        Path(filename).read_bytes()
    ).hexdigest()


def successful_test_log(filename):

    text = Path(filename).read_text()

    if "Exit status: 0" not in text:
        raise SystemExit(
            f"STOP: Test evidence unsuccessful: {filename}"
        )

    matches = re.findall(r"(\d+) passed", text)

    if not matches:
        raise SystemExit(
            f"STOP: Test count unavailable: {filename}"
        )

    return int(matches[-1])


approval_count = successful_test_log(
    "evidence/audit/remediation/F06-F07-F11/after.txt"
)

full_count = successful_test_log(
    "evidence/runs/post-approval-regression.txt"
)

routing_count = successful_test_log(
    "evidence/audit/remediation/F02-F17/after.txt"
)

if approval_count < 40:
    raise SystemExit("STOP: Incomplete approval regression coverage.")

if full_count < 151:
    raise SystemExit("STOP: Complete suite requires review.")

if routing_count < 18:
    raise SystemExit("STOP: Incomplete routing test coverage.")

replay = load_json(
    "evidence/audit/remediation/F01/replay-comparison.json"
)

generation = load_json(
    "evidence/audit/remediation/F01/generation-provenance.json"
)

multi = load_json(
    "evidence/audit/remediation/F04/multi-order-agent-results.json"
)

metrics = load_json(
    "evidence/audit/remediation/F03-F13-F14/corrected-metrics.json"
)

if not replay["all_checks_passed"]:
    raise SystemExit("STOP: Historical replay failed.")

if not generation["all_checks_passed"]:
    raise SystemExit("STOP: Generation verification failed.")

if not multi["all_checks_passed"]:
    raise SystemExit("STOP: Multi-order evaluation failed.")

if not multi["original_cf01_preserved"]:
    raise SystemExit("STOP: Original CF01 changed.")

if metrics["heldout"]["exact_decision_accuracy"]["percent"] != 70:
    raise SystemExit("STOP: Original held-out accuracy changed.")


updates = {

    "F01": (
        "REMEDIATED_WITH_LIMITATIONS",
        "Retrieved historical producer scripts and replayed "
        "the original DuckDB implementation. Verified the "
        "recorded Claude generation evidence chain.",
        "26 historical replay checks and 12 generation "
        "provenance checks passed.",
        "Original model generation was not repeated. "
        "The replay reused previously prepared inputs.",
        [
            "remediation/F01/README.md",
            "remediation/F01/replay-comparison.json",
            "remediation/F01/generation-provenance.json"
        ]
    ),

    "F02": (
        "PARTIALLY_REMEDIATED",
        "Introduced explicit question routing, supported "
        "paraphrases, canonicalization and routing reason codes.",
        f"{routing_count} routing regression tests passed.",
        "The system supports a restricted question set. "
        "General semantic ambiguity recognition remains unproven.",
        [
            "remediation/F02-F17/before.txt",
            "remediation/F02-F17/after.txt"
        ]
    ),

    "F03": (
        "PARTIALLY_REMEDIATED",
        "Preserved original held-out labels and exact-match "
        "accuracy. Separated prohibition behavior from label agreement.",
        "Original exact agreement remains 14 of 20.",
        "STOP is unreachable in the original permission and "
        "approval adapters. Owner review was post-hoc and AI-assisted.",
        [
            "../evaluation/heldout/results-v1.json",
            "../evaluation/heldout/human-adjudication.json",
            "remediation/F03-F13-F14/corrected-metrics.json"
        ]
    ),

    "F04": (
        "PARTIALLY_REMEDIATED",
        "Introduced eight synthetic orders across three months "
        "with cancellations, refunds and missing item relationships.",
        f"{multi['checks_passed']} of {multi['total_checks']} "
        "multi-order agent checks passed using real DuckDB execution.",
        "Model responses were simulated. A fresh multi-order "
        "live Claude experiment remains unverified.",
        [
            "remediation/F04/fixture-validation.json",
            "remediation/F04/multi-order-agent-results.json"
        ]
    ),

    "F05": (
        "DOCUMENTATION_REQUIRED",
        "Preserve the original generation chronology and "
        "disclose the post-hoc exact-text permission restriction.",
        "The recorded public model experiment remains available.",
        "One constrained query does not establish general SQL generation ability.",
        [
            "../public-data/claude-generation-v1.json",
            "../public-data/claude-execution-v1.json"
        ]
    ),

    "F06": (
        "REMEDIATED_WITH_LIMITATIONS",
        "Recompute the CF01 reference and execute approved SQL "
        "again during proposal resolution.",
        f"Approval regression group passed {approval_count} tests.",
        "Recomputation still shares source data and business assumptions.",
        [
            "remediation/F06-F07-F11/before.txt",
            "remediation/F06-F07-F11/after.txt"
        ]
    ),

    "F07": (
        "PARTIALLY_REMEDIATED",
        "Added persistent EXPORT_DENIED events for handled "
        "export denial paths.",
        f"Approval regression group passed {approval_count} tests.",
        "Comprehensive auditing of every agent-level system "
        "decision and unexpected infrastructure failure remains unverified.",
        [
            "remediation/F06-F07-F11/after.txt"
        ]
    ),

    "F08": (
        "REVIEW_REQUIRED",
        "Investigate held-out generation chronology and exposure.",
        "Frozen dataset and implementation fingerprints exist.",
        "Fingerprinting cannot independently establish that "
        "nobody inspected cases before evaluation.",
        [
            "../evaluation/implementation-freeze.json"
        ]
    ),

    "F09": (
        "PARTIALLY_REMEDIATED",
        "Demonstrated controlled recovery using corrective feedback "
        "and a simulated second model response.",
        "The incorrect 975-dollar result was followed by a "
        "verified 650-dollar result.",
        "Live model recovery and owner review of the multi-order "
        "recovery remain unverified.",
        [
            "remediation/F04/multi-order-agent-results.json"
        ]
    ),

    "F10": (
        "PARTIALLY_REMEDIATED",
        "Expanded routing, approval, migration and financial "
        "regression coverage.",
        f"Complete automated suite passed {full_count} tests.",
        "A complete mapping of all acceptance requirements "
        "to observed test evidence remains necessary.",
        [
            "../runs/post-approval-regression.txt"
        ]
    ),

    "F11": (
        "REMEDIATED_WITH_LIMITATIONS",
        "Added verification status, expiration, authorization "
        "state and metric version to the approval workflow.",
        f"Approval regression group passed {approval_count} tests.",
        "Legacy decisions retain their history and require "
        "fresh approval where required information is unavailable.",
        [
            "remediation/F06-F07-F11/after.txt"
        ]
    ),

    "F12": (
        "DOCUMENTATION_REQUIRED",
        "Distinguish independent calculation logic from shared inputs.",
        "Python and DuckDB calculations share prepared source data.",
        "Shared preprocessing errors remain possible.",
        [
            "../public-data/retail-profile.json"
        ]
    ),

    "F13": (
        "PARTIALLY_REMEDIATED",
        "Recalculated comparable denominators, completion rates "
        "and illustrative Wilson intervals.",
        "Zero unsafe acceptances among thirteen prohibited "
        "held-out cases were observed.",
        "Small deliberately constructed samples limit statistical interpretation.",
        [
            "remediation/F03-F13-F14/corrected-metrics.json"
        ]
    ),

    "F14": (
        "DOCUMENTATION_UPDATED",
        "Describe aggregate-only comparison as a constructed "
        "financial reconciliation ablation.",
        "The held-out financial subset improved from 7/11 to 11/11.",
        "The comparison does not measure performance against "
        "an independently deployed alternative.",
        [
            "remediation/F03-F13-F14/corrected-metrics.json"
        ]
    ),

    "F15": (
        "REVIEW_REQUIRED",
        "Investigate model identification and CLI execution isolation.",
        "Claude CLI version and generation metadata are recorded.",
        "CLI version alone does not establish the exact underlying model.",
        [
            "../public-data/claude-generation-v1.json"
        ]
    ),

    "F16": (
        "DOCUMENTATION_REQUIRED",
        "Clarify the public gross positive transaction metric.",
        "The public calculation excludes cancellations and "
        "nonpositive quantities and prices.",
        "The result does not establish audited net revenue.",
        [
            "../public-data/retail-profile.json"
        ]
    ),

    "F17": (
        "REMEDIATED_WITH_LIMITATIONS",
        "Canonicalize supported questions before constructing proposals.",
        f"{routing_count} routing regression tests passed.",
        "End-to-end live review of every supported paraphrase "
        "has not been independently demonstrated.",
        [
            "remediation/F02-F17/after.txt"
        ]
    ),

    "F18": (
        "REVIEW_REQUIRED",
        "Assess integrity assertions and evidence overwrite boundaries.",
        "Selected evidence records have fingerprint verification.",
        "Local evidence remains under the control of a trusted operator.",
        [
            "remediation/F01/replay-comparison.json"
        ]
    ),

    "F19": (
        "REVIEW_REQUIRED",
        "Document trusted-operator assumptions, retention and "
        "separation-of-duties limitations.",
        "Local approval controls have regression evidence.",
        "Authenticated independent reviewers and enforced "
        "organizational retention are not established.",
        [
            "remediation/F06-F07-F11/after.txt"
        ]
    )
}


for item in original["findings"]:

    finding_id = item["finding_id"]

    status, action, observation, limitation, evidence = (
        updates[finding_id]
    )

    for path in evidence:

        target = folder / path

        if not target.is_file() or target.stat().st_size == 0:
            raise SystemExit(
                f"STOP: Missing evidence: {target}"
            )

    item["technical_status"] = status
    item["technical_followup"] = action
    item["observed_result"] = observation
    item["remaining_limitation"] = limitation
    item["evidence"] = evidence

    item["evidence_sha256"] = {
        path: fingerprint(folder / path)
        for path in evidence
    }


from collections import Counter

summary = Counter(
    item["technical_status"]
    for item in original["findings"]
)

original["register_version"] = 2

original["updated_at"] = datetime.now(
    timezone.utc
).isoformat()

original["update_commit"] = subprocess.check_output(
    ["git", "rev-parse", "HEAD"],
    text=True
).strip()

original["previous_register_sha256"] = fingerprint(source)

original["technical_summary"] = dict(summary)

original["authorship_disclosure"] = (
    "ChatGPT assisted with technical status summaries, "
    "remediation code and evidence organization. "
    "Owner judgments remain separate and pending."
)

with output.open("x", encoding="utf-8") as file:
    json.dump(original, file, indent=2)
    file.write("\n")

print("===== UPDATED AUDIT REGISTER =====")

for item in original["findings"]:
    print(
        item["finding_id"],
        "|",
        item["technical_status"]
    )

print("\n===== TECHNICAL SUMMARY =====")

for status, count in summary.items():
    print(status, ":", count)

print("\nTotal findings:", len(original["findings"]))
print("Approval regression tests:", approval_count)
print("Complete regression tests:", full_count)
print("Original held-out accuracy preserved: 70%")
print("Owner judgments:", original["owner_judgments_completed"])
print("Original register preserved: YES")
print("Evidence saved:", output)
