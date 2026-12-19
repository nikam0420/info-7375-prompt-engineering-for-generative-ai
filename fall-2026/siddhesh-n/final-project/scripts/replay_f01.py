"""Replay the original PUBLIC-002 implementation for F01."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile

from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path


COMMIT = "36896a33d3e6886bd5bd8c56260b560c8db48072"

HISTORICAL_HASH = (
    "d50d9642836d3f1620270c5842f5fbd9603d5339d97bf82defea71e9e610b84b"
)

ORIGINAL_EVIDENCE_HASH = (
    "b1c80198bb8cc734f4e0ad6a9ad534b70fff1d1235505d56d7d6d8a5e3004476"
)

root = Path.cwd()

folder = Path("evidence/audit/remediation/F01")

historical = folder / "verify_public_sql_original.py"

original_file = Path(
    "evidence/public-data/duckdb-verification.json"
)

profile_file = Path(
    "evidence/public-data/retail-profile.json"
)

source = Path("private/public-data/retail-lines.csv")

reference = Path(
    "private/public-data/invoice-reference.json"
)

output = folder / "replay-comparison.json"

replay_output = folder / "replayed-verification.json"


def sha256(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise SystemExit("STOP: " + message)


require(
    not output.exists() and not replay_output.exists(),
    "Existing replay evidence protected."
)

require(
    sha256(historical) == HISTORICAL_HASH,
    "Historical implementation changed."
)

require(
    sha256(original_file) == ORIGINAL_EVIDENCE_HASH,
    "Original evidence changed."
)

original = json.loads(original_file.read_text())

profile = json.loads(profile_file.read_text())

require(
    original["execution_commit"] == COMMIT,
    "Recorded execution commit mismatch."
)

require(
    sha256(source) == original["projection_sha256"],
    "Source CSV fingerprint mismatch."
)

require(
    sha256(reference) == original["reference_sha256"],
    "Reference fingerprint mismatch."
)

require(
    profile["projection_sha256"] == sha256(source),
    "Profile source mismatch."
)

require(
    profile["reference_sha256"] == sha256(reference),
    "Profile reference mismatch."
)

repo = subprocess.check_output(
    ["git", "rev-parse", "--show-toplevel"],
    text=True
).strip()

prefix = subprocess.check_output(
    ["git", "rev-parse", "--show-prefix"],
    text=True
).strip()

print("===== F01 HISTORICAL REPLAY =====")
print("Historical implementation integrity: PASS")
print("Original evidence integrity: PASS")
print("Source CSV integrity: PASS")
print("Reference integrity: PASS")

with tempfile.TemporaryDirectory() as temporary:

    checkout = Path(temporary) / "historical"

    subprocess.run([
        "git", "clone",
        "--quiet",
        "--no-checkout",
        "--shared",
        repo,
        str(checkout)
    ], check=True)

    subprocess.run([
        "git", "-C", str(checkout),
        "checkout", "--quiet",
        "--detach", COMMIT
    ], check=True)

    project = checkout / prefix

    replay_script = project / "scripts/verify_public_sql.py"

    require(
        sha256(replay_script) == HISTORICAL_HASH,
        "Checked-out implementation does not match."
    )

    private_data = project / "private/public-data"
    private_data.mkdir(parents=True, exist_ok=True)

    for item in (source, reference):
        shutil.copy2(item, private_data / item.name)

    replay_profile = project / profile_file

    require(
        replay_profile.exists(),
        "Historical retail profile missing."
    )

    require(
        sha256(replay_profile) == sha256(profile_file),
        "Historical retail profile differs."
    )

    generated = project / original_file

    require(
        not generated.exists(),
        "Historical checkout already contains output."
    )

    print("Historical commit checked out:", COMMIT)

    process = subprocess.run(
        [sys.executable, "-B", "-m", "scripts.verify_public_sql"],
        cwd=project,
        capture_output=True,
        text=True,
        timeout=90
    )

    print("Historical execution exit status:", process.returncode)

    if process.returncode != 0:
        print(process.stderr[-1500:])
        raise SystemExit("STOP: Historical execution unsuccessful.")

    require(
        generated.exists(),
        "Replay did not generate verification evidence."
    )

    replay_bytes = generated.read_bytes()

    replay = json.loads(replay_bytes)

fields = [
    "experiment",
    "execution_commit",
    "duckdb_version",
    "projection_sha256",
    "reference_sha256",
    "currency",
    "metric",
    "aggregate_sql",
    "invoice_sql",
    "source_rows",
    "eligible_lines",
    "eligible_invoices",
    "missing_invoice_count",
    "unexpected_invoice_count",
    "mismatched_invoice_count",
    "invoice_records_compared",
    "checks",
    "all_checks_passed"
]

checks = {
    field: (
        field in original
        and field in replay
        and original[field] == replay[field]
    )
    for field in fields
}

financial_fields = [
    "python_reference_gbp",
    "duckdb_result_gbp",
    "display_result_gbp",
    "net_discrepancy_gbp",
    "absolute_discrepancy_gbp"
]

for field in financial_fields:

    checks[field] = (
        field in original
        and field in replay
        and Decimal(original[field]) == Decimal(replay[field])
    )

checks["original_evidence_preserved"] = (
    sha256(original_file) == ORIGINAL_EVIDENCE_HASH
)

checks["replay_verification_successful"] = (
    replay["all_checks_passed"] is True
)

checks["original_verification_successful"] = (
    original["all_checks_passed"] is True
)

with replay_output.open("xb") as file:
    file.write(replay_bytes)

report = {
    "finding": "F01",
    "experiment": "HISTORICAL-REPLAY-001",
    "recorded_at": datetime.now(timezone.utc).isoformat(),
    "replay_tool_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip(),
    "historical_execution_commit": COMMIT,
    "historical_script_sha256": sha256(historical),
    "current_script_sha256": sha256(
        Path("scripts/verify_public_sql.py")
    ),
    "original_evidence_sha256": sha256(original_file),
    "replayed_evidence_sha256": sha256(replay_output),
    "original_gbp": original["duckdb_result_gbp"],
    "replayed_gbp": replay["duckdb_result_gbp"],
    "original_invoices": original["eligible_invoices"],
    "replayed_invoices": replay["eligible_invoices"],
    "checks": checks,
    "passed": sum(checks.values()),
    "total": len(checks),
    "all_checks_passed": all(checks.values()),
    "excluded_comparison_fields": [
        "recorded_at",
        "sql_execution_seconds",
        "total_execution_seconds"
    ],
    "limitations": [
        "Historical implementation replay using the current environment.",
        "Previously prepared CSV and reference inputs are reused.",
        "The original workbook was not independently reprocessed.",
        "Runtime metadata is expected to differ.",
        "This replay does not validate the revised verifier."
    ]
}

with output.open("x") as file:
    json.dump(report, file, indent=2)
    file.write("\n")

print("\n===== REPLAY COMPARISON =====")

for key, passed in checks.items():
    print(key, ":", "PASS" if passed else "FAIL")

print("\nOriginal GBP:", original["duckdb_result_gbp"])
print("Replayed GBP:", replay["duckdb_result_gbp"])

print("Original invoices:", original["eligible_invoices"])
print("Replayed invoices:", replay["eligible_invoices"])

print("\nChecks passed:", sum(checks.values()), "/", len(checks))
print("All checks passed:", all(checks.values()))
print("Evidence saved:", output)

if not all(checks.values()):
    raise SystemExit(1)
