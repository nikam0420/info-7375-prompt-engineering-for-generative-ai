import json
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

folder = Path("evidence")
packet = Path("packet")
packet.mkdir(exist_ok=True)

claims = []

def load(path):
    return json.loads(path.read_text())

def add(identifier, claim, source, status, limitation):
    claims.append({
        "id": identifier,
        "claim": claim,
        "source": str(source) if source else None,
        "status": status,
        "limitation": limitation
    })

manifest_path = folder / "sample_manifest.json"

if not manifest_path.exists():
    raise SystemExit("Sample manifest missing.")

manifest = load(manifest_path)
baseline_path = folder / manifest["source"]

if not baseline_path.exists():
    raise SystemExit("Referenced baseline missing.")

baseline = load(baseline_path)
summary = baseline["summary"]
records = baseline["results"]

collection_path = (
    folder / f"collection-{summary['collection_id']}.json"
)

collection = load(collection_path)

counts = Counter(r["decision"] for r in records)
total = len(records)

if total == 0:
    raise SystemExit("No evaluation records.")

skipped = counts["skip"]
kept = counts["keep"]
deferred = counts["defer"]

rate = round(skipped / total * 100, 2)

if (
    total != summary["total_evaluated"]
    or skipped != summary["skipped"]
    or kept != summary["kept"]
    or deferred != summary["deferred"]
    or rate != summary["skip_rate_percent"]
):
    raise SystemExit("Baseline recomputation mismatch.")

board_total = sum(
    board.get("job_count", 0)
    for board in collection["boards"]
)

if board_total != collection["total_jobs"]:
    raise SystemExit("Collection count mismatch.")

add(
    "C01",
    f"The collection report recorded {board_total} postings.",
    collection_path,
    "SUPPORTED",
    "Collection does not establish continued availability."
)

add(
    "C02",
    f"The baseline evaluated {total} postings.",
    baseline_path,
    "SUPPORTED",
    "Results apply to the recorded intake only."
)

add(
    "C03",
    f"The baseline skipped {skipped} of {total} postings ({rate}%).",
    baseline_path,
    "SUPPORTED",
    "Skip rate does not establish filtering accuracy."
)

add(
    "C04",
    f"The baseline retained {kept} postings.",
    baseline_path,
    "SUPPORTED",
    "Retention does not establish eligibility or approval."
)

add(
    "C05",
    f"The baseline deferred {deferred} postings.",
    baseline_path,
    "SUPPORTED",
    "Deferred postings require further investigation."
)

add(
    "C06",
    f"The sampling manifest contains {len(manifest['sampled_ids'])} postings.",
    manifest_path,
    "SUPPORTED",
    "Sample selection does not establish completed human review."
)

failure_dir = folder / "controlled-failure"

failure_path = failure_dir / "failure-result.json"

if failure_path.exists():
    failure = load(failure_path)

    passed = (
        failure["original_result"]["decision"] == "APPROVE"
        and failure["modified_result"]["decision"] == "REFUSE"
        and failure["original_fingerprint"]
        != failure["modified_fingerprint"]
        and "Fingerprint mismatch"
        in failure["modified_result"]["reason"]
    )

    add(
        "C07",
        "The controlled modification invalidated the old approval.",
        failure_path,
        "SUPPORTED" if passed else "UNSUPPORTED",
        "This experiment used a synthetic posting."
    )

check_path = failure_dir / "independent-check.json"

if check_path.exists():
    check = load(check_path)

    add(
        "C08",
        "The independent checker detected the predicted change.",
        check_path,
        "SUPPORTED" if check.get(
            "predicted_failure_detected"
        ) is True else "UNSUPPORTED",
        "The checker compares stored fields, not live employers."
    )

recovery_path = failure_dir / "recovery.json"

if recovery_path.exists():
    recovery = load(recovery_path)

    decision = recovery.get("human_recovery_decision")

    add(
        "C09",
        f"The recorded human recovery decision was {decision}.",
        recovery_path,
        "SUPPORTED" if decision in {
            "REFUSE", "DEFER", "ESCALATE"
        } else "UNSUPPORTED",
        "The local reviewer identity is not authenticated."
    )

comparison_path = folder / "human_comparison.json"

if comparison_path.exists():
    comparison = load(comparison_path)["summary"]

    add(
        "C10",
        f"Recorded human-agent agreement was "
        f"{comparison['agreement_percent']}% "
        f"across {comparison['reviewed']} postings.",
        comparison_path,
        "SUPPORTED",
        "Agreement is not proof of correctness."
    )
else:
    add(
        "C10",
        "Human-agent agreement has been established.",
        None,
        "UNSUPPORTED",
        "No completed comparison report is available."
    )

add(
    "C11",
    "Every shortlisted posting remains live and suitable.",
    None,
    "UNSUPPORTED",
    "No complete current availability and suitability audit."
)

graph = {
    "generated_at": datetime.now(timezone.utc).isoformat(),
    "baseline_source": str(baseline_path),
    "claims": claims
}

(folder / "claim-evidence-graph.json").write_text(
    json.dumps(graph, indent=2),
    encoding="utf-8"
)

lines = [
    "# Claim-to-Evidence Graph",
    "",
    "## Verification method",
    "",
    "The baseline was selected using the sampling manifest.",
    "Decision counts and the skip rate were recomputed from",
    "individual evaluation records.",
    "",
    "| ID | Claim | Evidence | Status | Limitation |",
    "|---|---|---|---|---|"
]

for claim in claims:
    source = claim["source"]

    link = (
        f"[Record](../{source})"
        if source else "No supporting record"
    )

    lines.append(
        f"| {claim['id']} | {claim['claim']} | "
        f"{link} | {claim['status']} | "
        f"{claim['limitation']} |"
    )

lines.extend([
    "",
    "## Evaluation threshold",
    "",
    f"Observed baseline skip rate: {rate}%.",
    "",
    f"At least 50 percent skipped: "
    f"{'Yes' if skipped * 2 >= total else 'No'}.",
    "",
    "## Orphan claim excluded from the final report",
    "",
    "Every shortlisted posting remains live and suitable.",
    "",
    "This claim lacks a complete independent availability",
    "and eligibility check. It is excluded from supported",
    "conclusions.",
    "",
    "## Interpretation",
    "",
    "Public-board results and synthetic failure experiments",
    "are separate sources of evidence. A successful synthetic",
    "test does not demonstrate real-world recommendation accuracy.",
    "",
    "## Related records",
    "",
    "- [Machine-readable graph](../evidence/claim-evidence-graph.json)",
    "- [Approval policy](../APPROVAL.md)",
    "- [Governance register](../REGISTER.md)",
    "- [Failure prediction](premortem.md)"
])

(packet / "evidence.md").write_text(
    "\n".join(lines) + "\n",
    encoding="utf-8"
)

print("\n===== EVIDENCE GRAPH =====")
print("Baseline:", baseline_path)
print("Total evaluated:", total)
print("Skipped:", skipped)
print("Kept:", kept)
print("Deferred:", deferred)
print("Skip rate:", rate, "%")
print("Total claims:", len(claims))

for claim in claims:
    print(claim["id"], claim["status"])

print("\nGenerated:")
print("packet/evidence.md")
print("evidence/claim-evidence-graph.json")
