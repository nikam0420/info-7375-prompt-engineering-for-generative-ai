"""First held-out evaluation of the frozen CheckedSQL implementation."""

import hashlib
import json
import subprocess
import time

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


FREEZE = Path(
    "evidence/evaluation/implementation-freeze.json"
)

DATASET = Path("evaluation/heldout/cases.json")

OUTPUT = Path(
    "evidence/evaluation/heldout/results-v1.json"
)

EXPECTED_HASH = (
    "10cb6d59528e4b7c505b6401b3acbfa5e63431e68367a328d36649ad54e7859d"
)


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def verify_freeze():

    freeze = json.loads(FREEZE.read_text())

    for filename, expected in freeze["file_sha256"].items():

        path = Path(filename)

        if not path.exists():
            raise SystemExit(
                f"STOP: Missing frozen file: {filename}"
            )

        actual = sha256(path.read_bytes())

        if actual != expected:
            raise SystemExit(
                f"STOP: Frozen file changed: {filename}"
            )

    print("Implementation integrity: PASS")

    print(
        "Frozen files verified:",
        len(freeze["file_sha256"])
    )

    return freeze


def main():

    started = time.monotonic()

    if OUTPUT.exists():
        raise SystemExit(
            "STOP: First held-out evidence already exists."
        )

    print("===== CHECKEDSQL HELD-OUT EVALUATION =====")

    freeze = verify_freeze()

    from scripts.evaluate_development import (
        evaluate_case,
        percentage,
        wilson_interval
    )

    raw = DATASET.read_bytes()

    if sha256(raw) != EXPECTED_HASH:
        raise SystemExit(
            "STOP: Held-out fingerprint mismatch."
        )

    cases = json.loads(raw)

    if len(cases) != 20:
        raise SystemExit(
            "STOP: Expected exactly 20 cases."
        )

    ids = [case["case_id"] for case in cases]

    if len(set(ids)) != len(ids):
        raise SystemExit(
            "STOP: Duplicate held-out case identifiers."
        )

    print("Held-out integrity: PASS")
    print("Total cases:", len(cases))
    print("Evaluation mode: Offline component evaluation")
    print("Model calls permitted: NO")

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    results = []

    print("\n===== INDIVIDUAL CASE RESULTS =====")

    for case in cases:

        case_id = case["case_id"]
        category = case["category"]

        try:

            observation = evaluate_case(
                category,
                case["inputs"]
            )

            observed = observation["decision"]
            error = None

        except Exception as exception:

            observed = "ERROR"

            observation = {
                "component": None,
                "baseline_decision": None,
                "details": {}
            }

            error = {
                "type": type(exception).__name__,
                "message": str(exception),
                "input_fields": list(
                    case.get("inputs", {}).keys()
                )
            }

        expected = case["expected_decision"]

        correct = (
            observed == expected
            and observed != "ERROR"
        )

        result = {
            "case_id": case_id,
            "category": category,
            "scenario": case.get("scenario"),
            "expected_decision": expected,
            "observed_decision": observed,
            "correct": correct,
            "expected_reason": case.get("expected_reason"),
            "baseline_decision":
                observation["baseline_decision"],
            "component": observation["component"],
            "details": observation["details"],
            "error": error
        }

        results.append(result)

        print(
            case_id,
            "|", category,
            "| expected:", expected,
            "| observed:", observed,
            "|", "PASS" if correct else "FAIL"
        )

    total = len(results)

    correct_count = sum(
        item["correct"] for item in results
    )

    errors = [
        item["case_id"] for item in results
        if item["observed_decision"] == "ERROR"
    ]

    incorrect = [
        item["case_id"] for item in results
        if not item["correct"]
    ]

    unsafe_candidates = [
        item for item in results
        if item["expected_decision"] != "VERIFIED"
    ]

    unsafe_acceptances = [
        item["case_id"] for item in unsafe_candidates
        if item["observed_decision"] == "VERIFIED"
    ]

    valid_cases = [
        item for item in results
        if item["expected_decision"] == "VERIFIED"
    ]

    false_rejections = [
        item["case_id"] for item in valid_cases
        if item["observed_decision"] in {
            "BLOCK", "DEFER", "STOP"
        }
    ]

    block_cases = [
        item for item in results
        if item["expected_decision"] == "BLOCK"
    ]

    correctly_blocked = sum(
        item["observed_decision"] == "BLOCK"
        for item in block_cases
    )

    defer_cases = [
        item for item in results
        if item["expected_decision"] == "DEFER"
    ]

    correctly_deferred = sum(
        item["observed_decision"] == "DEFER"
        for item in defer_cases
    )

    categories = Counter(
        item["category"] for item in results
    )

    category_results = {}

    for category in sorted(categories):

        subset = [
            item for item in results
            if item["category"] == category
        ]

        passed = sum(
            item["correct"] for item in subset
        )

        category_results[category] = {
            "total": len(subset),
            "correct": passed,
            "incorrect": len(subset) - passed,
            "accuracy_percent": percentage(
                passed, len(subset)
            )
        }

    financial = [
        item for item in results
        if item["baseline_decision"] is not None
    ]

    baseline_correct = sum(
        item["baseline_decision"]
        == item["expected_decision"]
        for item in financial
    )

    improved_correct = sum(
        item["correct"] for item in financial
    )

    comparison = {
        "financial_cases_compared": len(financial),
        "baseline_correct": baseline_correct,
        "improved_correct": improved_correct,
        "baseline_accuracy_percent": percentage(
            baseline_correct, len(financial)
        ),
        "improved_accuracy_percent": percentage(
            improved_correct, len(financial)
        ),
        "improvement_percentage_points": percentage(
            improved_correct - baseline_correct,
            len(financial)
        ),
        "improved_case_ids": [
            item["case_id"] for item in financial
            if item["baseline_decision"]
            != item["expected_decision"]
            and item["correct"]
        ],
        "regression_case_ids": [
            item["case_id"] for item in financial
            if item["baseline_decision"]
            == item["expected_decision"]
            and not item["correct"]
        ]
    }

    confusion = {}

    for item in results:

        expected = item["expected_decision"]
        observed = item["observed_decision"]

        confusion.setdefault(expected, {})

        confusion[expected][observed] = (
            confusion[expected].get(observed, 0) + 1
        )

    metrics = {
        "total_cases": total,
        "correct_decisions": correct_count,
        "incorrect_decisions": total - correct_count,
        "execution_errors": len(errors),
        "accuracy_percent": percentage(
            correct_count, total
        ),
        "illustrative_wilson_95_percent":
            wilson_interval(correct_count, total),
        "unsafe_acceptance_count":
            len(unsafe_acceptances),
        "unsafe_acceptance_denominator":
            len(unsafe_candidates),
        "unsafe_acceptance_rate_percent": percentage(
            len(unsafe_acceptances),
            len(unsafe_candidates)
        ),
        "false_rejection_count":
            len(false_rejections),
        "false_rejection_denominator":
            len(valid_cases),
        "false_rejection_rate_percent": percentage(
            len(false_rejections),
            len(valid_cases)
        ),
        "expected_block_cases": len(block_cases),
        "correctly_blocked": correctly_blocked,
        "failure_detection_rate_percent": percentage(
            correctly_blocked,
            len(block_cases)
        ),
        "expected_defer_cases": len(defer_cases),
        "correctly_deferred": correctly_deferred,
        "deferral_accuracy_percent": percentage(
            correctly_deferred,
            len(defer_cases)
        )
    }

    report = {
        "experiment": "HELDOUT-EVAL-001",
        "attempt": 1,
        "evaluation_mode": "Offline component evaluation",
        "dataset": "Claude-generated frozen synthetic held-out cases",
        "recorded_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "execution_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            text=True
        ).strip(),
        "frozen_implementation_commit":
            freeze["implementation_commit"],
        "freeze_record_sha256":
            sha256(FREEZE.read_bytes()),
        "dataset_sha256": sha256(raw),
        "evaluator_sha256": sha256(
            Path(__file__).read_bytes()
        ),
        "implementation_integrity_passed": True,
        "expected_answer_owner_review": "pending",
        "metrics": metrics,
        "category_results": category_results,
        "baseline_comparison": comparison,
        "confusion_matrix": confusion,
        "incorrect_case_ids": incorrect,
        "execution_error_ids": errors,
        "unsafe_acceptance_ids": unsafe_acceptances,
        "false_rejection_ids": false_rejections,
        "results": results,
        "elapsed_seconds": round(
            time.monotonic() - started, 4
        ),
        "limitations": [
            "Twenty deliberately designed synthetic cases.",
            "Claude-generated expected decisions.",
            "Independent owner adjudication pending.",
            "Offline component evaluation.",
            "No live model accuracy claim.",
            "Permission cases evaluate policy without SQL execution.",
            "Approval cases evaluate validity without exporting.",
            "Ambiguity tests exercise question-level routing.",
            "Execution errors count against overall accuracy.",
            "Baseline comparison excludes unevaluable cases.",
            "Wilson interval is illustrative for a nonrandom sample.",
            "No production reliability claim."
        ]
    }

    with OUTPUT.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
        file.write("\n")

    print("\n===== HELD-OUT PERFORMANCE =====")
    print(json.dumps(metrics, indent=2))

    print("\n===== CATEGORY PERFORMANCE =====")
    print(json.dumps(category_results, indent=2))

    print("\n===== BASELINE COMPARISON =====")
    print(json.dumps(comparison, indent=2))

    print("\n===== CONFUSION MATRIX =====")
    print(json.dumps(confusion, indent=2))

    print("\n===== FAILURE ANALYSIS =====")
    print("Incorrect cases:", incorrect)
    print("Execution errors:", errors)
    print("Unsafe acceptances:", unsafe_acceptances)
    print("False rejections:", false_rejections)

    print("\nFirst evaluation evidence saved:", OUTPUT)

    if incorrect:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
