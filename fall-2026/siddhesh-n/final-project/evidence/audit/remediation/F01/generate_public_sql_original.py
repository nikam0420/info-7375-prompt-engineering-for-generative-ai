"""Request a real Claude SQL proposal without sending transaction data."""

import hashlib
import json
import subprocess
import tempfile
import time

from datetime import datetime, timezone
from pathlib import Path


prompt_file = Path("prompts/public-retail-v1.md")

private_dir = Path("private/public-model")

private_dir.mkdir(parents=True, exist_ok=True)

response_file = private_dir / "response-v1.txt"

metadata_file = Path(
    "evidence/public-data/claude-generation-v1.json"
)

if response_file.exists() or metadata_file.exists():
    raise SystemExit("STOP: Previous generation already exists.")

prompt = prompt_file.read_text()

started = datetime.now(timezone.utc).isoformat()

timer = time.monotonic()

print("===== CHECKEDSQL PUBLIC AI GENERATION =====")
print("Source: UCI Online Retail")
print("Input: Schema and business rules only")
print("Transaction rows included in prompt: 0")
print("Requesting Claude SQL proposal...", flush=True)

try:
    with tempfile.TemporaryDirectory() as directory:

        process = subprocess.run(
            ["claude", "-p", "--tools", ""],
            input=prompt.encode("utf-8"),
            capture_output=True,
            timeout=60,
            cwd=directory
        )

except subprocess.TimeoutExpired:
    raise SystemExit("STOP: Claude generation timeout.")

elapsed = round(time.monotonic() - timer, 3)

with response_file.open("xb") as file:
    file.write(process.stdout)

metadata = {
    "experiment": "PUBLIC-MODEL-001",
    "mode": "Actual Claude SQL generation",
    "started_at": started,
    "finished_at": datetime.now(timezone.utc).isoformat(),
    "elapsed_seconds": elapsed,
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip(),
    "claude_cli_version": subprocess.check_output(
        ["claude", "--version"],
        text=True
    ).strip(),
    "prompt_sha256": hashlib.sha256(
        prompt_file.read_bytes()
    ).hexdigest(),
    "response_sha256": hashlib.sha256(
        process.stdout
    ).hexdigest(),
    "exit_status": process.returncode,
    "transaction_rows_in_prompt": 0,
    "sql_executed": False,
    "verification": "pending"
}

with metadata_file.open("x") as file:
    json.dump(metadata, file, indent=2)
    file.write("\n")

if process.returncode != 0:
    error_file = private_dir / "generation-error.txt"
    error_file.write_bytes(process.stderr)
    raise SystemExit("STOP: Model generation failed.")

try:
    response = json.loads(process.stdout)

except json.JSONDecodeError:
    raise SystemExit("STOP: Invalid model JSON.")

if not isinstance(response, dict):
    raise SystemExit("STOP: Invalid response structure.")

print("\n===== ACTUAL CLAUDE RESPONSE =====")

print(json.dumps(response, indent=2))

print("\n===== GENERATION METADATA =====")

print("Elapsed seconds:", elapsed)
print("Exit status:", process.returncode)
print("Response SHA-256:", metadata["response_sha256"])
print("SQL executed: NO")
print("Verification: PENDING")
print("Metadata saved:", metadata_file)
