"""Recorded demonstration of the real CheckedSQL recovery loop."""

import json
import time
from pathlib import Path

from src.agent import run_agent, SUPPORTED_QUESTION

GREEN = "\033[92m"
RED = "\033[91m"
BLUE = "\033[96m"
YELLOW = "\033[93m"
PURPLE = "\033[95m"
BOLD = "\033[1m"
RESET = "\033[0m"

WRONG_SQL = """
SELECT o.order_id, o.order_total_cents
FROM orders o
JOIN order_items i ON o.order_id = i.order_id
WHERE o.status = 'completed'
ORDER BY o.order_id
""".strip()

CORRECT_SQL = """
SELECT order_id, order_total_cents
FROM orders
WHERE status = 'completed'
ORDER BY order_id
""".strip()


def heading(text):

    print()
    print(BLUE + "=" * 64 + RESET)
    print(BOLD + text.center(64) + RESET)
    print(BLUE + "=" * 64 + RESET)
    print()


def pause(seconds=2):
    time.sleep(seconds)


def main():

    heading("CHECKEDSQL | AGENT RECOVERY LOOP")

    print("Model proposals : SIMULATED")
    print("Agent loop      : ACTUAL")
    print("SQL execution   : ACTUAL DUCKDB")
    print("Verification    : INDEPENDENT CSV REFERENCE")
    print("Attempt budget  : 3")

    pause(3)

    calls = []

    def simulated_model(prompt, timeout):

        calls.append(prompt)

        if len(calls) == 1:

            return json.dumps({
                "action": "QUERY",
                "sql": WRONG_SQL,
                "explanation":
                    "Deliberate duplicate JOIN demonstration."
            })

        if len(calls) == 2:

            return json.dumps({
                "action": "QUERY",
                "sql": CORRECT_SQL,
                "explanation":
                    "Return each completed order exactly once."
            })

        raise RuntimeError(
            "Unexpected additional model request."
        )

    print(BLUE + "\nRunning bounded agent loop..." + RESET)

    result = run_agent(
        question=SUPPORTED_QUESTION,
        model_call=simulated_model
    )

    attempts = result.get("attempts", [])

    if not isinstance(attempts, list):
        raise SystemExit("STOP: Missing attempt history.")

    print("Observed attempts:", len(attempts))
    print("Run ID:", result.get("run_id"))

    if not attempts:
        print("Status:", result.get("status"))
        print("Reason:", result.get("stop_reason"))
        raise SystemExit("STOP: No execution attempts.")

    pause(2)

    for index, attempt in enumerate(attempts, 1):

        reconciliation = attempt.get("reconciliation")

        if index == 1:
            heading("ATTEMPT 01 | INCORRECT JOIN")
            print(RED + WRONG_SQL + RESET)
        else:
            heading("ATTEMPT 02 | CORRECTED QUERY")
            print(GREEN + CORRECT_SQL + RESET)

        pause(3)

        if not isinstance(reconciliation, dict):

            print("Observed stage:", attempt.get("stage"))

            print(
                "Available fields:",
                list(attempt.keys())
            )

            print("Final status:", result.get("status"))

            print(
                "Stop reason:",
                result.get("stop_reason")
            )

            raise SystemExit(
                "STOP: Reconciliation was not reached."
            )

        actual = reconciliation["actual_total_cents"]
        expected = reconciliation["expected_total_cents"]

        difference = abs(actual - expected)

        verified = reconciliation["verified"]

        print("\nFINANCIAL COMPARISON")

        print(
            f"SQL revenue           : ${actual/100:,.2f}"
        )

        print(
            f"Independent reference : ${expected/100:,.2f}"
        )

        print(
            f"Absolute difference   : ${difference/100:,.2f}"
        )

        print(
            "Duplicate order IDs   :",
            reconciliation.get("duplicate_ids", [])
        )

        pause(3)

        if verified:

            print(
                GREEN + BOLD +
                "\nVERIFICATION PASSED"
                + RESET
            )

        else:

            print(
                RED + BOLD +
                "\nVERIFICATION FAILED"
                + RESET
            )

        print("Observed agent stage:", attempt.get("stage"))

        feedback = attempt.get("recovery_feedback")

        if feedback:

            print(
                YELLOW + BOLD +
                "\nRECOVERY FEEDBACK"
                + RESET
            )

            print(feedback)

            pause(4)

            if len(attempts) > index:

                print(
                    PURPLE +
                    "\nRetry initiated within attempt budget."
                    + RESET
                )

                pause(3)

        else:
            pause(2)

    heading("FINAL AGENT DECISION")

    print("Attempts used     :", len(attempts), "/ 3")
    print("Model calls       :", len(calls))

    print(
        "Final status      :",
        GREEN + str(result.get("status")) + RESET
    )

    print("Approved          :", result.get("approved"))

    print(
        "Export performed  :",
        result.get("export_performed")
    )

    checks = {
        "Two attempts": len(attempts) == 2,

        "First calculation rejected":
            attempts[0]["reconciliation"]["verified"] is False,

        "Original overstatement detected":
            attempts[0]["reconciliation"][
                "actual_total_cents"
            ] == 30000,

        "Corrected revenue verified":
            attempts[-1]["reconciliation"][
                "actual_total_cents"
            ] == 10000,

        "Second calculation accepted":
            attempts[-1]["reconciliation"][
                "verified"
            ] is True,

        "Human review required":
            result.get("status") == "HUMAN_REVIEW",

        "Automatic approval prevented":
            result.get("approved") is False,

        "Automatic export prevented":
            result.get("export_performed") is False
    }

    if not all(checks.values()):

        print("\nUnexpected result:")

        for name, passed in checks.items():
            print(name, ":", passed)

        raise SystemExit(
            "STOP: Expected recovery was not demonstrated."
        )

    print(
        GREEN + BOLD +
        "\nRECOVERY SUCCESSFUL"
        + RESET
    )

    print(
        YELLOW +
        "Verified result awaiting human review."
        + RESET
    )

    print("\nSimulation disclosed: YES")
    print("Live Claude request: NO")


if __name__ == "__main__":
    main()
