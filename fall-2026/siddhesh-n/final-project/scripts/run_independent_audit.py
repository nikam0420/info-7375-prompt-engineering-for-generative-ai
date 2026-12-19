"""Execute a prediction-blind Claude technical audit."""

import hashlib
import json
import subprocess
import tempfile
import time

from datetime import datetime, timezone
from pathlib import Path


package = Path(
    "private/audit/review-package-v1.txt"
)

manifest_file = Path(
    "evidence/audit/review-package-manifest.json"
)

response_file = Path(
    "private/audit/claude-response-v1.md"
)

error_file = Path(
    "private/audit/claude-stderr-v1.txt"
)

metadata_file = Path(
    "evidence/audit/claude-audit-metadata-v1.json"
)

timeout_seconds = 600


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def utc_now():
    return datetime.now(timezone.utc).isoformat()


for file in [
    response_file,
    error_file,
    metadata_file
]:
    if file.exists():
        raise SystemExit(
            f"STOP: Existing audit evidence protected: {file}"
        )


manifest = json.loads(
    manifest_file.read_text()
)

content = package.read_bytes()

if sha256(content) != manifest["package_sha256"]:
    raise SystemExit(
        "STOP: Audit package fingerprint mismatch."
    )

if manifest["missing_selected_files"]:
    raise SystemExit(
        "STOP: Selected review materials missing."
    )

if manifest["prediction_document_included"]:
    raise SystemExit(
        "STOP: Prediction document included."
    )

for item in manifest["included_files"]:

    file = Path(item["path"])

    if sha256(file.read_bytes()) != item["sha256"]:
        raise SystemExit(
            f"STOP: Review source changed: {file}"
        )

version = subprocess.check_output(
    ["claude", "--version"],
    text=True
).strip()

commit = subprocess.check_output(
    ["git", "rev-parse", "HEAD"],
    text=True
).strip()

started_at = utc_now()
started = time.monotonic()

print("===== INDEPENDENT CLAUDE AUDIT =====", flush=True)
print("Claude version:", version, flush=True)
print("Files supplied:", manifest["file_count"], flush=True)
print("Package integrity: PASS", flush=True)
print("Prediction document included: NO", flush=True)
print("Claude tools requested: NONE", flush=True)
print("Timeout seconds:", timeout_seconds, flush=True)
print("Review started:", started_at, flush=True)
print("\nWaiting for Claude review...", flush=True)

with tempfile.TemporaryDirectory() as directory:

    try:

        process = subprocess.run(
            ["claude", "-p", "--tools", ""],
            input=content,
            capture_output=True,
            timeout=timeout_seconds,
            cwd=directory
        )

        response = process.stdout
        errors = process.stderr
        status = process.returncode
        timed_out = False

    except subprocess.TimeoutExpired as error:

        response = error.stdout or b""
        errors = error.stderr or b""
        status = 124
        timed_out = True


elapsed = round(time.monotonic() - started, 3)

with response_file.open("xb") as file:
    file.write(response)

with error_file.open("xb") as file:
    file.write(errors)

metadata = {
    "experiment": "AUDIT-001",
    "attempt": 1,
    "reviewer": "Claude Code",
    "review_method": "Prompt-based static technical inspection",
    "claude_cli_version": version,
    "execution_commit": commit,
    "started_at": started_at,
    "finished_at": utc_now(),
    "elapsed_seconds": elapsed,
    "timeout_seconds": timeout_seconds,
    "timed_out": timed_out,
    "exit_status": status,
    "files_supplied": manifest["file_count"],
    "package_sha256": sha256(content),
    "prompt_sha256": manifest["prompt_sha256"],
    "manifest_sha256": sha256(
        manifest_file.read_bytes()
    ),
    "response_sha256": sha256(response),
    "response_bytes": len(response),
    "stderr_bytes": len(errors),
    "tools_argument": "",
    "prediction_document_included": False,
    "response_review_status": "pending",
    "finding_adjudication": "pending",
    "limitations": [
        "AI-based static technical review.",
        "No independent project execution requested.",
        "Selected project materials supplied.",
        "Evaluation outcomes visible to reviewer.",
        "Review completeness requires owner inspection.",
        "No independent financial analyst participated."
    ]
}

with metadata_file.open("x") as file:
    json.dump(metadata, file, indent=2)
    file.write("\n")

print("\n===== AUDIT EXECUTION SUMMARY =====")
print("Exit status:", status)
print("Timed out:", timed_out)
print("Elapsed seconds:", elapsed)
print("Response bytes:", len(response))
print("Response SHA-256:", sha256(response))
print("Private response:", response_file)
print("Metadata:", metadata_file)

if status != 0 or not response.strip():
    raise SystemExit(
        "STOP: Audit unsuccessful. Original attempt preserved."
    )

print("\nClaude response received.")
print("Reviewer findings require human inspection.")
print("No findings automatically accepted.")
