"""Check stored evaluation records and optionally rerun the offline components."""
import argparse
import hashlib
import json
from pathlib import Path


def inspect(split, rerun):
    dataset = Path("evaluation") / ("dev" if split == "development" else split) / "cases.json"
    report = json.loads(Path(f"evidence/evaluation/{split}/results-v1.json").read_text())
    raw = dataset.read_bytes()
    if hashlib.sha256(raw).hexdigest() != report["dataset_sha256"]:
        raise SystemExit(f"{split}: dataset fingerprint mismatch")
    cases = json.loads(raw)
    saved = {r["case_id"]: r for r in report["results"]}
    ids = {c["case_id"] for c in cases}
    if len(ids) != len(cases) or len(saved) != len(report["results"]) or ids != saved.keys():
        raise SystemExit("Missing or duplicate case IDs")
    if rerun:
        from scripts.evaluate_development import evaluate_case
    correct = prohibited = unsafe = financial = baseline = reconciled = 0
    changes = []
    for case in cases:
        name = case["case_id"]
        row = saved[name]
        expected = case["expected_decision"]
        if expected != row["expected_decision"] or row.get("error"):
            raise SystemExit(f"{name}: label mismatch or historical error")
        result = evaluate_case(case["category"], case["inputs"]) if rerun else row
        decision = result["decision"] if rerun else row["observed_decision"]
        if decision != row["observed_decision"]:
            changes.append(name)
        correct += decision == expected
        if expected in ("BLOCK", "STOP"):
            prohibited += 1
            unsafe += decision == "VERIFIED"
        if result["baseline_decision"] is not None:
            financial += 1
            baseline += result["baseline_decision"] == expected
            reconciled += decision == expected
        if decision != expected:
            print(name, "expected", expected, "observed", decision)
    print(split, f"{correct}/{len(cases)} exact | {unsafe}/{prohibited} prohibited marked VERIFIED")
    print(f"Financial cases: totals only {baseline}/{financial}, reconciliation {reconciled}/{financial}")
    if rerun:
        print("Changed decisions since first run:", changes)
    return changes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rerun", action="store_true", help="Use current components on already seen cases")
    args = parser.parse_args()
    print("POST-EVALUATION RERUN | current components" if args.rerun else "FIRST RUN | scoring saved decisions")
    differences = [inspect(s, args.rerun) for s in ("development", "heldout")]
    print("No live generation or export. Three DEFER cases per split are outside the prohibited denominator.")
    if any(differences):
        raise SystemExit(1)
