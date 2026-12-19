"""Build a selected, prediction-blind technical review package."""

import hashlib
import json
import re
import subprocess

from datetime import datetime, timezone
from pathlib import Path


output = Path("private/audit/review-package-v1.txt")

manifest_file = Path(
    "evidence/audit/review-package-manifest.json"
)

if output.exists() or manifest_file.exists():
    raise SystemExit(
        "STOP: Existing audit package protected."
    )

prompt = Path("prompts/independent-audit-v1.md")

files = []

files.extend(sorted(Path("src").glob("*.py")))
files.extend(sorted(Path("tests").glob("*.py")))

selected = [
    "requirements.txt",
    "packet/gates.md",
    "packet/premortem.md",
    "docs/agent-loop-contract.md",
    "evaluation/PROTOCOL.md",
    "evaluation/REPORT.md",
    "evaluation/public-failure-prediction.md",
    "evaluation/dev/cases.json",
    "evaluation/heldout/cases.json",
    "evaluation/heldout/manifest.json",
    "data/public/README.md",
    "scripts/evaluate_development.py",
    "scripts/evaluate_heldout.py",
    "scripts/adjudicate_heldout.py",
    "scripts/build_evaluation_report.py",
    "scripts/execute_public_model.py",
    "scripts/prepare_public_data.py",
    "scripts/verify_public_sql.py",
    "scripts/public_controlled_failure.py",
    "scripts/generate_public_sql.py",
    "scripts/run_live_agent.py",
    "scripts/human_gate.py",
    "scripts/review_live_agent.py",
    "evidence/evaluation/implementation-freeze.json",
    "evidence/evaluation/development/results-v1.json",
    "evidence/evaluation/heldout/results-v1.json",
    "evidence/evaluation/heldout/human-adjudication.json",
    "evidence/public-data/retail-profile.json",
    "evidence/public-data/duckdb-verification.json",
    "evidence/public-data/rounding-failure.json",
    "evidence/public-data/rounding-recovery.json",
    "evidence/public-data/claude-generation-v1.json",
    "evidence/public-data/claude-execution-v1.json",
    "evidence/failures/join-failure.json",
    "evidence/failures/independent-check.json",
    "evidence/failures/recovery-verification.json",
    "evidence/approvals/CF01-approval.json",
    "evidence/approvals/live-end-to-end.json",
    "prompts/sql-generation-v1.md",
    "prompts/public-retail-v1.md",
    "prompts/heldout-generation.md"
]

files.extend(Path(name) for name in selected)

files.extend(
    sorted(Path("evidence/agent-runs").glob("live-*.json"))
)

files.extend(
    sorted(
        Path("data/synthetic/controlled_failure").glob("*.csv")
    )
)

files = sorted(set(files))

included = []
missing = []
flagged = []

content = [
    prompt.read_text(),
    "\n\n# BEGIN REVIEW MATERIALS\n"
]

for file in files:

    if not file.is_file():
        missing.append(str(file))
        continue

    if file.is_symlink():
        raise SystemExit(
            f"STOP: Unexpected symbolic link: {file}"
        )

    raw = file.read_bytes()
    text = raw.decode("utf-8")

    if (
        "/Users/" in text
        or "-----BEGIN PRIVATE KEY-----" in text
        or re.search(r"sk-ant-[A-Za-z0-9_-]{20,}", text)
        or re.search(r"ghp_[A-Za-z0-9]{20,}", text)
    ):
        flagged.append(str(file))
        continue

    included.append({
        "path": str(file),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest()
    })

    content.append(
        f"\n\n===== FILE: {file} =====\n"
    )

    content.append(text)

    content.append(
        f"\n===== END FILE: {file} =====\n"
    )

content.append("\n# END REVIEW MATERIALS\n")

package = "".join(content)

if flagged:
    print("FILES REQUIRING PRIVACY REVIEW:")

    for filename in flagged:
        print(filename)

    raise SystemExit(
        "STOP: Review flagged files before continuing."
    )

for item in included:

    path = item["path"]

    if (
        path.startswith("private/")
        or "pre-audit-predictions" in path
        or path.endswith(".xlsx")
        or path.endswith(".duckdb")
        or path.endswith(".sqlite")
    ):
        raise SystemExit(
            "STOP: Prohibited material selected."
        )

raw_package = package.encode("utf-8")

with output.open("xb") as file:
    file.write(raw_package)

manifest = {
    "experiment": "AUDIT-001",
    "created_at": datetime.now(
        timezone.utc
    ).isoformat(),
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip(),
    "prompt_sha256": hashlib.sha256(
        prompt.read_bytes()
    ).hexdigest(),
    "package_sha256": hashlib.sha256(
        raw_package
    ).hexdigest(),
    "package_bytes": len(raw_package),
    "file_count": len(included),
    "included_files": included,
    "missing_selected_files": missing,
    "prediction_document_included": False,
    "raw_retail_transactions_included": False,
    "private_database_included": False,
    "review_status": "prepared",
    "limitations": [
        "Selected technical review materials only.",
        "Automated privacy checks have limited coverage.",
        "Evaluation results are visible to the reviewer.",
        "Reviewer receives no project-owner prediction document.",
        "This package does not establish independent execution."
    ]
}

with manifest_file.open("x") as file:
    json.dump(manifest, file, indent=2)
    file.write("\n")

print("===== AUDIT PACKAGE SUMMARY =====")
print("Files included:", len(included))
print("Missing selected files:", len(missing))

print(
    "Package size KB:",
    round(len(raw_package) / 1024, 2)
)

print("SHA-256:", manifest["package_sha256"])

print("Prediction document included: NO")
print("Raw retail transactions included: NO")
print("Private database included: NO")

if missing:
    print("\n===== MISSING SELECTED FILES =====")

    for filename in missing:
        print(filename)

print("\nManifest:", manifest_file)
print("Private package:", output)
print("Claude audit executed: NO")
