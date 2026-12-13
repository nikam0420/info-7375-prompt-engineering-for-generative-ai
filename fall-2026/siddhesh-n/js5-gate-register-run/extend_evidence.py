import json
from pathlib import Path
from collections import Counter

folder = Path("evidence")

def load(name):
    return json.loads((folder / name).read_text())

graph = load("claim-evidence-graph.json")
refined = load("refined-shortlist.json")
verified = load("real-job-verification.json")
review = load("supervised-review.json")

graph["claims"] = [
    c for c in graph["claims"]
    if int(c["id"][1:]) <= 11
]

counts = Counter(
    r["refined_decision"]
    for r in refined["results"]
)

decisions = Counter(
    r["human_decision"]
    for r in review["reviews"]
)

original = len(refined["results"])
remaining = counts["REVIEW"]

if original == 0:
    raise SystemExit("No refinement records.")

reduction = round(
    (original - remaining) / original * 100, 2
)

candidate_ids = {
    str(r["id"]) for r in refined["results"]
    if r["refined_decision"] == "REVIEW"
}

verified_ids = {
    str(r["id"]) for r in verified["results"]
}

reviewed_ids = {
    str(r["posting_id"]) for r in review["reviews"]
}

if not candidate_ids == verified_ids == reviewed_ids:
    raise SystemExit("Posting identity mismatch.")

def add(identifier, claim, source, limitation, supported=True):
    graph["claims"].append({
        "id": identifier,
        "claim": claim,
        "source": source,
        "status": "SUPPORTED" if supported else "UNSUPPORTED",
        "limitation": limitation
    })

add(
    "C12",
    f"Refinement reduced the review queue from {original} to {remaining}.",
    "evidence/refined-shortlist.json",
    "Rules were developed after baseline inspection."
)

add(
    "C13",
    f"Immediate review workload decreased by {reduction}%.",
    "evidence/refined-shortlist.json",
    "Workload reduction does not establish accuracy."
)

add(
    "C14",
    f"Refinement skipped {counts['SKIP']} additional postings.",
    "evidence/refined-shortlist.json",
    "Additional exclusions require independent validation."
)

add(
    "C15",
    f"Refinement deferred {counts['DEFER']} postings.",
    "evidence/refined-shortlist.json",
    "Deferred postings remain unresolved."
)

present = sum(
    r["status"] == "PRESENT_UNCHANGED"
    for r in verified["results"]
)

add(
    "C16",
    f"{present} postings were present and unchanged at verification.",
    "evidence/real-job-verification.json",
    "This does not guarantee future availability."
)

add(
    "C17",
    f"Supervised screening recorded {decisions['REFUSE']} refusals.",
    "evidence/supervised-review.json",
    "Screening judgments received AI assistance."
)

add(
    "C18",
    f"Supervised screening recorded {decisions['DEFER']} deferrals.",
    "evidence/supervised-review.json",
    "Eligibility remained unverified."
)

add(
    "C19",
    "No external actions were recorded during supervised screening.",
    "evidence/supervised-review.json",
    "This describes the submitted execution records only.",
    review.get("external_actions") == 0
    and all(
        r.get("external_action") is False
        for r in review["reviews"]
    )
)

add(
    "C20",
    "The refined filter improves predictive accuracy on unseen postings.",
    None,
    "No independent held-out evaluation establishes this claim.",
    False
)

for claim in graph["claims"]:
    if claim["id"] == "C10":
        claim["claim"] = claim["claim"].replace(
            "human-agent", "AI-assisted worksheet-agent"
        )
        claim["limitation"] = (
            "AI-assisted labels are not independent ground truth."
        )

(folder / "claim-evidence-graph.json").write_text(
    json.dumps(graph, indent=2, ensure_ascii=False)
)

lines = [
    "# Claim-to-Evidence Graph",
    "",
    "## Verification method",
    "",
    "Evaluation counts were recomputed from decision records.",
    "Candidate identities were compared across refinement,",
    "verification and supervised screening records.",
    "",
    "| ID | Claim | Evidence | Status | Limitation |",
    "|---|---|---|---|---|"
]

for c in graph["claims"]:
    source = c.get("source")

    link = (
        f"[Record](../{source})"
        if source else "No supporting record"
    )

    lines.append(
        f"| {c['id']} | {c['claim']} | {link} | "
        f"{c['status']} | {c['limitation']} |"
    )

lines.extend([
    "",
    "## Unsupported claims excluded from conclusions",
    "",
    "### C11 — Continued availability and suitability",
    "",
    "A recorded board observation cannot guarantee that",
    "every posting remains available or personally suitable.",
    "",
    "### C20 — Improved predictive accuracy",
    "",
    "The observed workload reduction does not establish",
    "improved accuracy on unseen job postings.",
    "",
    "## Evidence limitations",
    "",
    "Synthetic experiments and real-board observations",
    "are separate forms of evidence.",
    "",
    "AI-assisted worksheet judgments cannot establish",
    "fully independent classification accuracy.",
    "",
    "## Supporting documents",
    "",
    "- [Machine-readable graph](../evidence/claim-evidence-graph.json)",
    "- [Evaluation report](artifact.md)",
    "- [Approval policy](../APPROVAL.md)",
    "- [Governance register](../REGISTER.md)",
    "- [Audit note](audit-note.md)",
    "- [Transfer reflection](transfer-reflection.md)"
])

Path("packet/evidence.md").write_text(
    "\n".join(lines) + "\n",
    encoding="utf-8"
)

supported = sum(
    c["status"] == "SUPPORTED"
    for c in graph["claims"]
)

print("\n===== EXTENDED EVIDENCE GRAPH =====")
print("Total claims:", len(graph["claims"]))
print("Supported:", supported)
print("Unsupported:", len(graph["claims"]) - supported)
print("Review workload reduction:", reduction, "%")
print("Posting identity verification: PASS")

for c in graph["claims"]:
    print(c["id"], c["status"])
