"""Independent CSV-based verification of controlled failure CF01."""

import csv
import json
import hashlib
import subprocess
from datetime import datetime, timezone
from pathlib import Path


source = Path("data/synthetic/controlled_failure")
failure_file = Path("evidence/failures/join-failure.json")
output = Path("evidence/failures/independent-check.json")

if output.exists():
    raise SystemExit("STOP: Independent evidence already exists.")

failure = json.loads(failure_file.read_text())

current_hashes = {
    file.name: hashlib.sha256(file.read_bytes()).hexdigest()
    for file in sorted(source.glob("*.csv"))
}

if current_hashes != failure["source_sha256"]:
    raise SystemExit("STOP: Source dataset changed.")

seen_ids = set()
eligible_orders = {}
excluded_orders = []

with (source / "orders.csv").open(
    encoding="utf-8", newline=""
) as file:

    for row in csv.DictReader(file):

        order_id = int(row["order_id"])

        if order_id in seen_ids:
            raise SystemExit("STOP: Duplicate source order.")

        seen_ids.add(order_id)

        amount = int(row["order_total_cents"])

        if row["status"] == "completed":
            eligible_orders[order_id] = amount
        elif row["status"] in {"cancelled", "refunded"}:
            excluded_orders.append(order_id)
        else:
            raise SystemExit("STOP: Unknown order status.")

if not eligible_orders:
    raise SystemExit("STOP: No eligible source orders.")

reference = sum(eligible_orders.values())

observed = failure["observed_revenue_cents"]

if type(observed) is not int:
    raise SystemExit("STOP: Invalid SQL amount.")

difference = observed - reference

percentage = (
    round(difference / reference * 100, 2)
    if reference != 0 else None
)

matched = reference == observed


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


record = {
    "experiment": "CF01",
    "mode": "Independent synthetic CSV verification",
    "verification_method": "Python csv module and integer arithmetic",
    "recorded_at": datetime.now(timezone.utc).isoformat(),
    "execution_commit": get_git_revision(),
    "failure_record_sha256": hashlib.sha256(
        failure_file.read_bytes()
    ).hexdigest(),
    "source_fingerprints_match": True,
    "unique_source_orders": len(seen_ids),
    "eligible_orders": eligible_orders,
    "excluded_orders": excluded_orders,
    "reference_revenue_cents": reference,
    "observed_revenue_cents": observed,
    "difference_cents": difference,
    "overstatement_percent": percentage,
    "verification_passed": matched,
    "recommended_decision": "VERIFIED" if matched else "BLOCK",
    "human_review": "pending"
}

with output.open("x") as file:
    json.dump(record, file, indent=2)
    file.write("\n")

print("===== INDEPENDENT VERIFICATION =====")
print("Source fingerprints: MATCH")
print("Unique source orders:", len(seen_ids))
print("Eligible orders:", len(eligible_orders))
print("Reference revenue: $", reference / 100)
print("SQL revenue: $", observed / 100)
print("Difference: $", difference / 100)
print("Overstatement percentage:", percentage)
print("Verification passed:", matched)
print("Recommended decision:", record["recommended_decision"])
print("Evidence saved:", output)
