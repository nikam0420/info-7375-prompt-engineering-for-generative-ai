import hashlib
import json
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

prompt = Path("prompts/public-retail-v1.md")
response = Path("private/public-model/response-v1.txt")
metadata = Path("evidence/public-data/claude-generation-v1.json")

if response.exists() or metadata.exists():
    raise SystemExit("STOP: Existing evidence protected.")

content = prompt.read_bytes()

started = datetime.now(timezone.utc).isoformat()
timer = time.monotonic()

print("===== PUBLIC RETAIL CLAUDE GENERATION =====")
print("Sending business rules and schema only.")
print("No transaction rows included in prompt.")

with tempfile.TemporaryDirectory() as directory:
    try:
        result = subprocess.run(
            ["claude", "-p", "--tools", ""],
            input=content,
            capture_output=True,
            timeout=60,
            cwd=directory
        )
        raw = result.stdout
        status = result.returncode
    except subprocess.TimeoutExpired as error:
        raw = error.stdout or b""
        status = 124

elapsed = round(time.monotonic() - timer, 3)

with response.open("xb") as file:
    file.write(raw)

record = {
    "experiment": "PUBLIC-MODEL-001",
    "started_at": started,
    "finished_at": datetime.now(timezone.utc).isoformat(),
    "execution_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True
    ).strip(),
    "claude_version": subprocess.check_output(
        ["claude", "--version"], text=True
    ).strip(),
    "prompt_sha256": hashlib.sha256(content).hexdigest(),
    "response_sha256": hashlib.sha256(raw).hexdigest(),
    "exit_status": status,
    "elapsed_seconds": elapsed,
    "response_bytes": len(raw),
    "sql_executed": False,
    "human_approved": False,
    "export_performed": False
}

with metadata.open("x") as file:
    json.dump(record, file, indent=2)
    file.write("\n")

print("Exit status:", status)
print("Elapsed seconds:", elapsed)
print("Response bytes:", len(raw))
print("Evidence saved:", metadata)

if status != 0:
    raise SystemExit("STOP: Claude generation unsuccessful.")

try:
    answer = json.loads(raw)
except (ValueError, UnicodeDecodeError):
    raise SystemExit("STOP: Invalid JSON response.")

print("\n===== CLAUDE RESPONSE =====")
print(json.dumps(answer, indent=2))
print("\nSQL execution: PENDING")
print("Human approval: PENDING")
