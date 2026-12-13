import json
from pathlib import Path
from copy import deepcopy
from datetime import datetime, timezone

def differences(a, b, path="root"):

    if type(a) is not type(b):
        return [path]

    if isinstance(a, dict):
        changed = []

        for key in sorted(set(a) | set(b)):
            field = f"{path}.{key}"

            if key not in a or key not in b:
                changed.append(field)
            else:
                changed.extend(
                    differences(a[key], b[key], field)
                )

        return changed

    if isinstance(a, list):
        changed = []

        if len(a) != len(b):
            changed.append(path + ".length")

        for i, (left, right) in enumerate(zip(a, b)):
            changed.extend(
                differences(left, right, f"{path}[{i}]")
            )

        return changed

    return [] if a == b else [path]


folder = Path("evidence/controlled-failure")

original = json.loads(
    (folder / "original.json").read_text()
)

modified = json.loads(
    (folder / "modified.json").read_text()
)

unchanged = deepcopy(original)

location_change = deepcopy(original)
location_change["jobs"][0]["location"] = "London"

removed_field = deepcopy(original)
del removed_field["jobs"][0]["title"]

expiry_change = deepcopy(original)
expiry_change["expires_at"] = "2099-01-01T00:00:00+00:00"

observed = differences(original, modified)

expected = {
    "root.jobs[0].experience",
    "root.jobs[0].evidence",
    "root.jobs[0].description_sha256"
}

checks = {
    "unchanged_negative_control":
        differences(original, unchanged) == [],

    "recorded_change_exact_fields":
        set(observed) == expected,

    "location_change_detected":
        differences(original, location_change)
        == ["root.jobs[0].location"],

    "removed_field_detected":
        differences(original, removed_field)
        == ["root.jobs[0].title"],

    "expiry_change_detected":
        differences(original, expiry_change)
        == ["root.expires_at"]
}

report = {
    "mode": "Independent structural comparison",
    "executed_at": datetime.now(timezone.utc).isoformat(),
    "gate_imported": False,
    "fingerprint_function_used": False,
    "observed_changes": observed,
    "checks": checks,
    "passed": all(checks.values()),
    "limitation":
        "Structural comparison cannot establish whether "
        "the underlying employer information is true."
}

Path("evidence/independent-audit.json").write_text(
    json.dumps(report, indent=2)
)

for name, passed in checks.items():
    print(name, ":", "PASS" if passed else "FAIL")

print("\nObserved changes:", observed)

if not all(checks.values()):
    raise SystemExit("Independent audit failed.")

print("\nPASS: Independent comparison completed.")
