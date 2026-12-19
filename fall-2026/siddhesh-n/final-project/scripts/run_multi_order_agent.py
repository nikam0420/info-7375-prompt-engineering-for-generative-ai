"""Post-audit F04 multi-order agent experiment."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time

from datetime import datetime, timezone
from pathlib import Path


GOOD_SQL = (
    "SELECT order_id, order_total_cents "
    "FROM orders WHERE status = 'completed' "
    "ORDER BY order_id"
)

UNFILTERED_SQL = (
    "SELECT order_id, order_total_cents "
    "FROM orders ORDER BY order_id"
)

JOIN_SQL = (
    "SELECT o.order_id, o.order_total_cents "
    "FROM orders o JOIN order_items i "
    "ON o.order_id = i.order_id "
    "WHERE o.status = 'completed' "
    "ORDER BY o.order_id"
)

DATE_SQL = (
    "SELECT order_id, order_total_cents "
    "FROM orders WHERE status = 'completed' "
    "AND order_date < '2026-02-01' "
    "ORDER BY order_id"
)

LIMIT_SQL = (
    "SELECT order_id, order_total_cents "
    "FROM orders WHERE status = 'completed' "
    "ORDER BY order_id LIMIT 1"
)


def sha256(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def worker():

    from src.agent import run_agent, MAX_ATTEMPTS

    scenarios = {
        "correct": [GOOD_SQL],
        "unfiltered": [UNFILTERED_SQL],
        "duplicate_join": [JOIN_SQL],
        "incorrect_date": [DATE_SQL],
        "incomplete_limit": [LIMIT_SQL],
        "recovery": [JOIN_SQL, GOOD_SQL]
    }

    results = {}

    for name, sequence in scenarios.items():

        calls = []

        def simulated_model(prompt, timeout):

            index = min(len(calls), len(sequence) - 1)

            calls.append({
                "attempt": len(calls) + 1,
                "feedback_in_prompt":
                    "Previous attempt feedback:" in prompt
            })

            return json.dumps({
                "action": "QUERY",
                "sql": sequence[index],
                "explanation":
                    "Deliberately selected synthetic model response."
            })

        state = run_agent(
            model_call=simulated_model,
            output_root=Path("private/experiment-runs")
        )

        results[name] = {
            "run_id": state["run_id"],
            "status": state["status"],
            "stop_reason": state.get("stop_reason"),
            "attempt_count": len(state["attempts"]),
            "maximum_attempts": MAX_ATTEMPTS,
            "approved": state["approved"],
            "export_performed": state["export_performed"],
            "calls": calls,
            "attempts": state["attempts"],
            "proposal": state.get("proposal"),
            "proposal_fingerprint":
                state.get("proposal_fingerprint")
        }

    correct = results["correct"]
    unfiltered = results["unfiltered"]
    joined = results["duplicate_join"]
    date = results["incorrect_date"]
    limited = results["incomplete_limit"]
    recovery = results["recovery"]

    def reconciliation(run, index=0):
        return run["attempts"][index].get(
            "reconciliation", {}
        )

    def revenue(run, index=0):
        return reconciliation(run, index).get(
            "actual_total_cents"
        )

    def verified(run, index=0):
        return reconciliation(run, index).get(
            "verified"
        )

    rows = (
        (correct.get("proposal") or {}).get("rows", [])
    )

    amounts = dict(rows)

    def rejected_financial_result(run):

        return (
            run["status"] == "STOP"
            and run["attempt_count"] == MAX_ATTEMPTS
            and all(
                attempt.get("execution", {}).get("status")
                == "SUCCESS"
                and attempt.get("verification_passed") is False
                for attempt in run["attempts"]
            )
        )

    checks = {
        "M01_correct_revenue":
            correct["status"] == "HUMAN_REVIEW"
            and correct["attempt_count"] == 1
            and verified(correct) is True
            and revenue(correct) == 65000
            and sorted(amounts) == [201,202,203,206,207,208],

        "M02_missing_status_filter":
            rejected_financial_result(unfiltered)
            and revenue(unfiltered) == 88000
            and sorted(
                reconciliation(unfiltered).get(
                    "unexpected_ids", []
                )
            ) == [204,205],

        "M03_duplicate_join":
            rejected_financial_result(joined)
            and revenue(joined) == 97500
            and sorted(
                reconciliation(joined).get(
                    "duplicate_ids", []
                )
            ) == [201,202,206]
            and reconciliation(joined).get(
                "missing_ids"
            ) == [208],

        "M04_incorrect_date":
            rejected_financial_result(date)
            and revenue(date) == 40000
            and reconciliation(date).get(
                "missing_ids"
            ) == [206,207,208],

        "M05_incomplete_limit":
            rejected_financial_result(limited)
            and revenue(limited) == 10000
            and len(
                reconciliation(limited).get(
                    "missing_ids", []
                )
            ) == 5,

        "M06_equal_amounts_preserved":
            amounts.get(201) == 10000
            and amounts.get(202) == 10000,

        "M07_cancelled_excluded":
            204 not in amounts
            and len(rows) == 6,

        "M08_refunded_excluded":
            205 not in amounts
            and len(rows) == 6,

        "M09_zero_item_order_preserved":
            amounts.get(208) == 5000,

        "M10_attempt_budget":
            all(
                run["status"] == "STOP"
                and run["attempt_count"] == MAX_ATTEMPTS
                and run["stop_reason"]
                == "Maximum attempt budget exhausted."
                for run in [
                    unfiltered, joined, date, limited
                ]
            ),

        "M11_automatic_recovery":
            recovery["status"] == "HUMAN_REVIEW"
            and recovery["attempt_count"] == 2
            and verified(recovery, 0) is False
            and verified(recovery, 1) is True
            and revenue(recovery, 0) == 97500
            and revenue(recovery, 1) == 65000
            and recovery["calls"][1]["feedback_in_prompt"]
            is True,

        "M12_no_automatic_export":
            all(
                run["approved"] is False
                and run["export_performed"] is False
                for run in results.values()
            )
            and not any(Path("exports").glob("*.json"))
    }

    record = {
        "experiment": "F04-MULTI-ORDER-001",
        "mode": "Simulated model responses with real DuckDB execution",
        "dataset": "Eight-order synthetic multi-order fixture",
        "recorded_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "maximum_attempts": MAX_ATTEMPTS,
        "expected_revenue_cents": 65000,
        "scenarios": results,
        "checks": checks,
        "checks_passed": sum(checks.values()),
        "total_checks": len(checks),
        "all_checks_passed": all(checks.values()),
        "live_claude_invoked": False,
        "human_approval_issued": False,
        "limitations": [
            "Eight deliberately constructed synthetic orders.",
            "Model responses were simulated.",
            "DuckDB execution and reconciliation were real.",
            "The corrective SQL was preselected by the experiment.",
            "No live model recovery capability is established.",
            "No human export was authorized.",
            "The experiment uses an isolated fixture substitution."
        ]
    }

    print(json.dumps(record))


def main():

    started = time.monotonic()

    source = Path("data/synthetic/multi_order")

    original = Path(
        "data/synthetic/controlled_failure"
    )

    evidence = Path(
        "evidence/audit/remediation/F04"
    )

    output = evidence / "multi-order-agent-results.json"

    if output.exists():
        raise SystemExit(
            "STOP: Existing experiment evidence protected."
        )

    validation = json.loads(
        (evidence / "fixture-validation.json").read_text()
    )

    if not validation["all_checks_passed"]:
        raise SystemExit("STOP: Fixture validation failed.")

    for name, expected in validation["dataset_sha256"].items():

        if sha256(source / name) != expected:
            raise SystemExit(
                f"STOP: Fixture changed: {name}"
            )

    before = {
        file.name: sha256(file)
        for file in sorted(original.glob("*.csv"))
    }

    print("===== F04 MULTI-ORDER AGENT =====", flush=True)
    print("Fixture integrity: PASS", flush=True)
    print("Model responses: SIMULATED", flush=True)
    print("DuckDB execution: ACTUAL", flush=True)
    print("Preparing isolated workspace...", flush=True)

    with tempfile.TemporaryDirectory() as temporary:

        work = Path(temporary)

        shutil.copytree(
            "src",
            work / "src",
            ignore=shutil.ignore_patterns(
                "__pycache__", "*.pyc"
            )
        )

        (work / "prompts").mkdir()

        shutil.copy2(
            "prompts/sql-generation-v1.md",
            work / "prompts/sql-generation-v1.md"
        )

        target = (
            work / "data/synthetic/controlled_failure"
        )

        shutil.copytree(source, target)

        # Update descriptive labels in the isolated copy only.
        for filename, old, new in [
            (
                "agent.py",
                "CF01 synthetic transactions",
                "F04 multi-order synthetic transactions"
            ),
            (
                "executor.py",
                "synthetic_controlled_failure",
                "synthetic_multi_order"
            )
        ]:

            file = work / "src" / filename
            text = file.read_text()

            if old not in text:
                raise SystemExit(
                    f"STOP: Expected dataset label missing in {filename}"
                )

            file.write_text(text.replace(old, new))

        shutil.copy2(
            Path(__file__),
            work / "experiment.py"
        )

        print("Executing six agent scenarios...", flush=True)

        process = subprocess.run(
            [
                sys.executable,
                "-B",
                "experiment.py",
                "--worker"
            ],
            cwd=work,
            capture_output=True,
            text=True,
            timeout=420
        )

        if process.returncode != 0:
            print(process.stderr[-2500:])
            raise SystemExit(
                "STOP: Experimental worker failed."
            )

        report = json.loads(process.stdout)

    after = {
        file.name: sha256(file)
        for file in sorted(original.glob("*.csv"))
    }

    report["original_cf01_preserved"] = before == after

    report["fixture_sha256"] = validation["dataset_sha256"]

    report["execution_commit"] = subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip()

    report["elapsed_seconds"] = round(
        time.monotonic() - started, 3
    )

    report["source_label_substitution"] = True

    with output.open("x") as file:
        json.dump(report, file, indent=2)
        file.write("\n")

    print("\n===== AGENT SCENARIO RESULTS =====")

    for name, run in report["scenarios"].items():

        print("\nScenario:", name)
        print("Status:", run["status"])
        print("Attempts:", run["attempt_count"])
        print("Reason:", run["stop_reason"])

        for attempt in run["attempts"]:

            reconciliation = attempt.get(
                "reconciliation", {}
            )

            amount = reconciliation.get(
                "actual_total_cents"
            )

            print(
                "Attempt:",
                attempt["attempt"],
                "| Revenue:",
                f"${amount / 100:.2f}"
                if amount is not None else "Unavailable",
                "| Verified:",
                attempt.get("verification_passed")
            )

    print("\n===== ACCEPTANCE CHECKS =====")

    for name, passed in report["checks"].items():

        print(name, ":", "PASS" if passed else "FAIL")

    print(
        "\nChecks passed:",
        report["checks_passed"],
        "/",
        report["total_checks"]
    )

    print(
        "Original CF01 preserved:",
        report["original_cf01_preserved"]
    )

    print("Elapsed seconds:", report["elapsed_seconds"])
    print("Evidence saved:", output)

    if (
        not report["all_checks_passed"]
        or not report["original_cf01_preserved"]
    ):
        raise SystemExit(1)


if __name__ == "__main__":

    if sys.argv[1:] == ["--worker"]:
        worker()

    else:
        main()
