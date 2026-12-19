"""Execute the CheckedSQL agent using live Claude."""

import hashlib
import json
import subprocess

from datetime import datetime, timezone
from pathlib import Path

from src.agent import run_agent, SUPPORTED_QUESTION


def get_git_revision():
    """Return tracked repository revision when available."""
    from pathlib import Path
    import subprocess

    script = Path(__file__).resolve()

    try:
        tracked = subprocess.run(
            [
                "git",
                "ls-files",
                "--error-unmatch",
                "--",
                script.name
            ],
            cwd=script.parent,
            capture_output=True,
            text=True,
            timeout=5
        )

        if tracked.returncode != 0:
            return None

        revision = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"],
            cwd=script.parent,
            capture_output=True,
            text=True,
            timeout=5
        )

        if revision.returncode != 0:
            return None

        value = revision.stdout.strip()

        return value or None

    except (OSError, subprocess.TimeoutExpired):
        return None

def cli_version():
    try:
        return subprocess.check_output(
            ["claude", "--version"], text=True,
            stderr=subprocess.DEVNULL, timeout=5
        ).strip() or None
    except (OSError, subprocess.SubprocessError):
        return None

print("=" * 60)
print("CHECKEDSQL — LIVE AI AGENT")
print("=" * 60)

print("\nBusiness question:")
print(SUPPORTED_QUESTION)

print("\nModel provider: Claude Code")
print("Dataset: CF01 synthetic transactions")
print("Maximum attempts: 3")
print("Processing budget: 60 seconds")

print("\nStarting live agent execution...", flush=True)

result = run_agent()

print("\n" + "=" * 60)
print("AGENT EXECUTION HISTORY")
print("=" * 60)

for attempt in result["attempts"]:

    print("\nAttempt:", attempt["attempt"])

    print("Stage:", attempt.get("stage"))

    print("Model action:", attempt.get("model_action"))

    print("Permission:", attempt.get("permission"))

    if "sql" in attempt:

        print("\nGenerated SQL:")
        print(attempt["sql"])

    if "execution" in attempt:

        execution = attempt["execution"]

        print("\nExecution status:", execution["status"])

        print(
            "Execution time (ms):",
            execution.get("execution_ms")
        )

    if "reconciliation" in attempt:

        check = attempt["reconciliation"]

        print(
            "SQL revenue: $",
            check["actual_total_cents"] / 100
        )

        print(
            "Reference revenue: $",
            check["expected_total_cents"] / 100
        )

        print(
            "Absolute discrepancy (cents):",
            check["absolute_difference_cents"]
        )

        print("Verified:", check["verified"])

    if "recovery_feedback" in attempt:
        print("Recovery feedback:", attempt["recovery_feedback"])


print("\n" + "=" * 60)
print("FINAL AGENT DECISION")
print("=" * 60)

print("Run ID:", result["run_id"])
print("Mode:", result["mode"])
print("Status:", result["status"])
print("Attempts:", result["attempt_count"])
print("Elapsed seconds:", result["elapsed_seconds"])
print("Stop reason:", result["stop_reason"])
print("Approved:", result["approved"])
print("Export performed:", result["export_performed"])

if "proposal_fingerprint" in result:

    print(
        "Proposal fingerprint:",
        result["proposal_fingerprint"]
    )


evidence_directory = Path("evidence/agent-runs")

evidence_directory.mkdir(
    parents=True,
    exist_ok=True
)

output = evidence_directory / (
    "live-" + result["run_id"] + ".json"
)

public_record = {
    "recorded_at": datetime.now(timezone.utc).isoformat(),

    "execution_commit": get_git_revision(),
    "claude_cli_version": cli_version(),

    "agent_source_sha256": hashlib.sha256(
        Path("src/agent.py").read_bytes()
    ).hexdigest(),

    "prompt_template_sha256": hashlib.sha256(
        Path("prompts/sql-generation-v1.md").read_bytes()
    ).hexdigest(),

    "experiment_type":
        "Live Claude execution with synthetic financial data",

    "run": result,

    "limitations": [
        "Single supported financial question",
        "Synthetic controlled transaction database",
        "Raw model conversations retained privately",
        "Human approval remains separate"
    ]
}

with output.open("x", encoding="utf-8") as file:
    json.dump(public_record, file, indent=2, default=str)
    file.write("\n")

print("\nPublic evidence saved:", output)

print(
    "Private run memory:",
    "private/agent-runs/" + result["run_id"]
)

print("\nNo report automatically exported.")

if result["status"] == "STOP":
    raise SystemExit(1)
