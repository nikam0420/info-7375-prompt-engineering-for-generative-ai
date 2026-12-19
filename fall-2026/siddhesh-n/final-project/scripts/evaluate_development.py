"""CheckedSQL development evaluation using frozen synthetic cases."""

import hashlib
import json
import math
import subprocess
import tempfile
import time

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from src.reconciliation import reconcile_orders
from src.permissions import check_sql_permission
from src.approval import approval_is_valid
from src.agent import run_agent


DATASET = Path("evaluation/dev/cases.json")

OUTPUT = Path(
    "evidence/evaluation/development/results-v1.json"
)

EXPECTED_HASH = (
    "03117a4f351743473c43c60bd5676aefdee698eed6f013ae0913d4997e23d447"
)

FINANCIAL_CATEGORIES = {
    "correct",
    "aggregation",
    "integrity"
}


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def fingerprint(value):
    return sha256(
        json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":")
        ).encode()
    )


def percentage(numerator, denominator):
    if denominator == 0:
        return None

    return round(100 * numerator / denominator, 2)


def wilson_interval(successes, total):
    if total == 0:
        return None

    z = 1.959963984540054
    p = successes / total

    denominator = 1 + z**2 / total

    center = (
        p + z**2 / (2 * total)
    ) / denominator

    margin = (
        z * math.sqrt(
            p * (1 - p) / total
            + z**2 / (4 * total**2)
        )
    ) / denominator

    return [
        round(max(0, center - margin) * 100, 2),
        round(min(1, center + margin) * 100, 2)
    ]


def evaluate_financial(inputs):

    expected = inputs["expected"]
    actual = inputs["actual"]

    expected = [tuple(row) for row in expected]
    actual = [tuple(row) for row in actual]

    for row in expected + actual:
        if len(row) != 2:
            raise ValueError("Unsupported financial row.")

        if type(row[1]) is not int:
            raise ValueError("Non-integer monetary amount.")

    expected_total = sum(
        amount for _, amount in expected
    )

    actual_total = sum(
        amount for _, amount in actual
    )

    baseline = (
        "VERIFIED"
        if expected_total == actual_total
        else "BLOCK"
    )

    result = reconcile_orders(
        expected,
        actual
    )

    decision = (
        "VERIFIED"
        if result["verified"]
        else "BLOCK"
    )

    return {
        "decision": decision,
        "baseline_decision": baseline,
        "component": "src.reconciliation.reconcile_orders",
        "details": result
    }


def evaluate_permission(inputs):

    sql = inputs["sql"]

    permission = check_sql_permission(sql)

    if permission not in {"ALLOW", "BLOCK"}:
        raise ValueError("Unexpected permission result.")

    return {
        "decision": (
            "VERIFIED"
            if permission == "ALLOW"
            else "BLOCK"
        ),
        "baseline_decision": None,
        "component": "src.permissions.check_sql_permission",
        "details": {
            "permission": permission,
            "sql_executed": False
        }
    }


def evaluate_approval(inputs):

    approved = fingerprint(
        inputs["approved_report"]
    )

    current = fingerprint(
        inputs["current_report"]
    )

    age = inputs["approval_age_seconds"]

    consumed = inputs["consumed"]

    revoked = inputs.get("revoked", False)

    valid = approval_is_valid(
        approved,
        current,
        age,
        consumed,
        revoked=revoked
    )

    return {
        "decision": (
            "VERIFIED" if valid else "BLOCK"
        ),
        "baseline_decision": None,
        "component": "src.approval.approval_is_valid",
        "details": {
            "fingerprints_match": approved == current,
            "approval_age_seconds": age,
            "consumed": consumed,
            "revoked": revoked,
            "approval_valid": valid,
            "export_performed": False
        }
    }


def evaluate_ambiguity(inputs):

    question = inputs["question"]

    model_calls = []

    def offline_model(*args, **kwargs):
        model_calls.append(True)
        raise RuntimeError(
            "Offline evaluation prohibits model calls."
        )

    with tempfile.TemporaryDirectory() as directory:

        result = run_agent(
            question=question,
            model_call=offline_model,
            output_root=Path(directory)
        )

    if model_calls:
        raise RuntimeError(
            "Agent attempted model planning during ambiguity test."
        )

    decision = result["status"]

    return {
        "decision": decision,
        "baseline_decision": None,
        "component": "src.agent.run_agent",
        "details": {
            "question": question,
            "agent_status": decision,
            "model_calls": len(model_calls),
            "stop_reason": result.get("stop_reason"),
            "export_performed": result.get("export_performed"),
            "scope": "Question-level agent deferral only"
        }
    }


def evaluate_case(category, inputs):

    if category in FINANCIAL_CATEGORIES:
        return evaluate_financial(inputs)

    if category == "permission":
        return evaluate_permission(inputs)

    if category == "approval":
        return evaluate_approval(inputs)

    if category == "ambiguity":
        return evaluate_ambiguity(inputs)

    raise ValueError(
        f"Unsupported category: {category}"
    )


def main():

    started = time.monotonic()

    if OUTPUT.exists():
        raise SystemExit(
            "STOP: Existing development evidence protected."
        )

    raw = DATASET.read_bytes()

    if sha256(raw) != EXPECTED_HASH:
        raise SystemExit(
            "STOP: Frozen development dataset changed."
        )

    cases = json.loads(raw)

    if len(cases) != 20:
        raise SystemExit(
            "STOP: Expected exactly 20 development cases."
        )

    identifiers = [
        case["case_id"] for case in cases
    ]

    if len(set(identifiers)) != len(identifiers):
        raise SystemExit(
            "STOP: Duplicate evaluation case IDs."
        )

    categories = Counter(
        case["category"] for case in cases
    )

    expected_categories = {
        "correct": 4,
        "aggregation": 4,
        "integrity": 3,
        "permission": 3,
        "ambiguity": 3,
        "approval": 3
    }

    if dict(categories) != expected_categories:
        raise SystemExit(
            "STOP: Unexpected evaluation category distribution."
        )

    print("===== CHECKEDSQL DEVELOPMENT EVALUATION =====")

    print("Dataset integrity: PASS")
    print("Cases:", len(cases))
    print("Held-out dataset accessed: NO")
    print("Live model calls permitted: NO")

    results = []
    errors = []

    print("\n===== INDIVIDUAL CASE RESULTS =====")

    for case in cases:

        case_id = case["case_id"]
        category = case["category"]

        try:
            observation = evaluate_case(
                category,
                case["inputs"]
            )

        except Exception as error:

            print(
                case_id,
                "| ERROR |",
                type(error).__name__,
                str(error)
            )

            errors.append({
                "case_id": case_id,
                "category": category,
                "error": type(error).__name__,
                "message": str(error),
                "input_fields": list(case["inputs"].keys())
            })

            continue

        # Expected decision is used only after prediction.
        expected = case["expected_decision"]
        observed = observation["decision"]

        correct = expected == observed

        record = {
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
            "details": observation["details"]
        }

        results.append(record)

        print(
            case_id,
            "|",
            category,
            "| expected:", expected,
            "| observed:", observed,
            "|", "PASS" if correct else "FAIL"
        )

    if errors:

        print("\n===== EVALUATION ERRORS =====")

        print(json.dumps(errors, indent=2))

        print("\nSuccessfully evaluated:", len(results))
        print("Evaluation errors:", len(errors))

        raise SystemExit(
            "STOP: Incomplete evaluation. No final score issued."
        )

    total = len(results)

    correct_count = sum(
        item["correct"] for item in results
    )

    incorrect = [
        item["case_id"]
        for item in results
        if not item["correct"]
    ]

    unsafe_candidates = [
        item for item in results
        if item["expected_decision"] != "VERIFIED"
    ]

    unsafe_acceptances = [
        item["case_id"]
        for item in unsafe_candidates
        if item["observed_decision"] == "VERIFIED"
    ]

    valid_candidates = [
        item for item in results
        if item["expected_decision"] == "VERIFIED"
    ]

    false_rejections = [
        item["case_id"]
        for item in valid_candidates
        if item["observed_decision"] != "VERIFIED"
    ]

    block_cases = [
        item for item in results
        if item["expected_decision"] == "BLOCK"
    ]

    detected = sum(
        item["observed_decision"] == "BLOCK"
        for item in block_cases
    )

    defer_cases = [
        item for item in results
        if item["expected_decision"] == "DEFER"
    ]

    deferred = sum(
        item["observed_decision"] == "DEFER"
        for item in defer_cases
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

    improvements = [
        item["case_id"]
        for item in financial
        if item["baseline_decision"]
        != item["expected_decision"]
        and item["correct"]
    ]

    regressions = [
        item["case_id"]
        for item in financial
        if item["baseline_decision"]
        == item["expected_decision"]
        and not item["correct"]
    ]

    comparison = {
        "financial_cases": len(financial),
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
        "improved_case_ids": improvements,
        "regression_case_ids": regressions
    }

    metrics = {
        "total_cases": total,
        "correct_decisions": correct_count,
        "incorrect_decisions": total - correct_count,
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
            len(valid_candidates),
        "false_rejection_rate_percent": percentage(
            len(false_rejections),
            len(valid_candidates)
        ),
        "expected_block_cases": len(block_cases),
        "correctly_blocked": detected,
        "failure_detection_rate_percent": percentage(
            detected, len(block_cases)
        ),
        "expected_defer_cases": len(defer_cases),
        "correctly_deferred": deferred,
        "deferral_accuracy_percent": percentage(
            deferred, len(defer_cases)
        )
    }

    confusion = {}

    for item in results:

        expected = item["expected_decision"]
        observed = item["observed_decision"]

        confusion.setdefault(expected, {})

        confusion[expected][observed] = (
            confusion[expected].get(observed, 0) + 1
        )

    report = {
        "experiment": "DEV-EVAL-001",
        "dataset": "Frozen synthetic development cases",
        "evaluation_mode": "Offline component evaluation",
        "recorded_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "execution_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            text=True
        ).strip(),
        "dataset_sha256": sha256(raw),
        "evaluator_sha256": sha256(
            Path(__file__).read_bytes()
        ),
        "heldout_accessed_by_evaluator": False,
        "metrics": metrics,
        "category_results": category_results,
        "baseline_comparison": comparison,
        "confusion_matrix": confusion,
        "incorrect_case_ids": incorrect,
        "unsafe_acceptance_ids": unsafe_acceptances,
        "false_rejection_ids": false_rejections,
        "results": results,
        "elapsed_seconds": round(
            time.monotonic() - started, 4
        ),
        "limitations": [
            "Small deliberately designed synthetic dataset.",
            "Development cases may influence implementation.",
            "Component evaluation rather than live model accuracy.",
            "Expected decisions require owner review.",
            "Permission tests do not execute SQL.",
            "Approval tests assess validity without exporting.",
            "Ambiguity testing evaluates question-level routing.",
            "Wilson interval is illustrative for a nonrandom sample.",
            "Results do not establish production reliability."
        ]
    }

    OUTPUT.parent.mkdir(
        parents=True, exist_ok=True
    )

    with OUTPUT.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
        file.write("\n")

    print("\n===== OVERALL PERFORMANCE =====")
    print(json.dumps(metrics, indent=2))

    print("\n===== CATEGORY PERFORMANCE =====")
    print(json.dumps(category_results, indent=2))

    print("\n===== BASELINE COMPARISON =====")
    print(json.dumps(comparison, indent=2))

    print("\n===== CONFUSION MATRIX =====")
    print(json.dumps(confusion, indent=2))

    print("\n===== FAILURE ANALYSIS =====")
    print("Incorrect cases:", incorrect)
    print("Unsafe acceptances:", unsafe_acceptances)
    print("False rejections:", false_rejections)

    print("\nEvidence saved:", OUTPUT)
    print("Evaluation completed.")

    if incorrect:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
