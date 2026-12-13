import json
from pathlib import Path
from datetime import datetime, timezone

folder = Path("evidence/controlled-failure")

def load(name):
    return json.loads((folder / name).read_text())

before = load("original.json")["jobs"][0]
after = load("modified.json")["jobs"][0]

changes = {}

for field in sorted(set(before) | set(after)):
    if before.get(field) != after.get(field):
        changes[field] = {
            "before": before.get(field),
            "after": after.get(field)
        }

caught = (
    before["id"] == after["id"]
    and before["experience"] == "2 years"
    and after["experience"] == "7 years"
)

report = {
    "mode": "Synthetic controlled experiment",
    "checked_at": datetime.now(timezone.utc).isoformat(),
    "same_posting_id": before["id"] == after["id"],
    "changed_fields": changes,
    "predicted_failure_detected": caught
}

(folder / "independent-check.json").write_text(
    json.dumps(report, indent=2)
)

print(json.dumps(report, indent=2))

if not caught:
    raise SystemExit("FAIL: Expected change not detected.")

print("PASS: Independent check detected the change.")
