import json
from pathlib import Path
from datetime import datetime, timezone
from copy import deepcopy
from gate import create_proposal, validate_proposal

folder = Path("evidence/controlled-failure")

original = json.loads(
    (folder / "original.json").read_text()
)

job = original["jobs"][0]
now = datetime.now(timezone.utc)

results = {}

def diagnose(name, jobs, expected):
    proposal = create_proposal(jobs, now)
    actual = validate_proposal(proposal, now)

    results[name] = {
        "expected": expected,
        "observed": actual["decision"],
        "reason": actual["reason"],
        "passed": actual["decision"] == expected
    }

    print(
        name,
        "| Expected:", expected,
        "| Observed:", actual["decision"],
        "|", "PASS" if actual["decision"] == expected else "DEFECT"
    )

changed = deepcopy(job)
changed["location"] = "London, United Kingdom"
diagnose("F01_location_scope", [changed], "REFUSE")

changed = deepcopy(job)
changed["title"] = "Sales Manager"
diagnose("F01_role_scope", [changed], "REFUSE")

changed = deepcopy(job)
changed["url"] = "https://unauthorized.example/jobs/101"
diagnose("F01_url_scope", [changed], "REFUSE")

changed = deepcopy(job)
changed["description_sha256"] = "invalid"
diagnose("F02_invalid_hash", [changed], "REFUSE")

changed = deepcopy(job)
changed["experience"] = "Unknown"
diagnose("F02_unknown_experience", [changed], "DEFER")

closed = deepcopy(job)
closed["id"] = "TEST-201"
closed["status"] = "closed"

missing = deepcopy(job)
missing["id"] = "TEST-202"
missing["evidence"] = ""

diagnose(
    "F03_closed_then_missing",
    [closed, missing],
    "REFUSE"
)

diagnose(
    "F03_missing_then_closed",
    [missing, closed],
    "REFUSE"
)

report = {
    "mode": "Synthetic pre-correction diagnostics",
    "executed_at": now.isoformat(),
    "results": results,
    "total_checks": len(results),
    "defects_observed": sum(
        not item["passed"] for item in results.values()
    )
}

output = Path("evidence/audit/gate-before.json")

with output.open("x") as f:
    json.dump(report, f, indent=2)

print("\nTotal checks:", report["total_checks"])
print("Observed defects:", report["defects_observed"])
print("Evidence saved:", output)
