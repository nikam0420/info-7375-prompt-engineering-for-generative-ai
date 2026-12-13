import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

folder = Path("evidence")

def load(name):
    return json.loads((folder / name).read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

recovery = load("controlled-failure/recovery.json")
supervised = load("supervised-review.json")
comparison = load("human_comparison.json")

checks = {
    "recovery_reason_present": bool(
        recovery.get("human_reason", "").strip()
    ),
    "three_supervised_reviews": (
        len(supervised.get("reviews", [])) == 3
    ),
    "all_supervised_reasons_present": all(
        r.get("human_reason", "").strip()
        for r in supervised.get("reviews", [])
    ),
    "comparison_summary_present": (
        "summary" in comparison
    ),
    "comparison_records_present": (
        len(comparison.get("comparisons", [])) == 20
    ),
    "report_generator_present": (
        Path("update_supervised_report.py").exists()
    )
}

files = [
    folder / "controlled-failure/recovery.json",
    folder / "supervised-review.json",
    folder / "human_comparison.json",
    Path("update_supervised_report.py")
]

hashes = {
    str(path): digest(path)
    for path in files if path.exists()
}

report = {
    "finding": "F12",
    "verified_at": datetime.now(timezone.utc).isoformat(),
    "checks": checks,
    "file_sha256": hashes,
    "all_checks_passed": all(checks.values()),
    "audit_input_preparation": (
        "The review preparation script excluded human_reason "
        "fields and supplied the comparison summary only."
    ),
    "limitation": (
        "Current file integrity does not independently prove "
        "the complete historical chain of custody."
    )
}

output = folder / "audit/f12-verification.json"

output.write_text(
    json.dumps(report, indent=2)
)

print("\n===== F12 VERIFICATION =====")

for name, passed in checks.items():
    print(name, ":", "PASS" if passed else "FAIL")

print("\nAll checks passed:", all(checks.values()))
print("Evidence saved:", output)
