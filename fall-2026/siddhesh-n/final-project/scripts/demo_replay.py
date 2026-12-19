import hashlib
import json
import time
from pathlib import Path

from src.executor import execute_checked_sql
from src.reference import calculate_reference

GREEN = "\033[92m"
RED = "\033[91m"
BLUE = "\033[96m"
YELLOW = "\033[93m"
RESET = "\033[0m"
BOLD = "\033[1m"


def heading(title):
    print()
    print(BLUE + "=" * 64 + RESET)
    print(BOLD + title.center(64) + RESET)
    print(BLUE + "=" * 64 + RESET)
    print()


def main():

    evidence = Path(
        "evidence/model-runs/first-verification.json"
    )

    data = json.loads(evidence.read_text())

    sql = data["generated_sql"]

    heading("CHECKEDSQL | FINANCIAL VERIFICATION")

    print("Model proposal : Recorded Claude SQL replay")
    print("Original date  :", data["verified_at"][:10])
    print("SQL execution  : Actual restricted DuckDB")
    print("Dataset        : Synthetic CF01")
    print("New model call : No")

    time.sleep(3)

    print(BLUE + "\n[01] BUSINESS QUESTION" + RESET)

    print("What is the total completed-order revenue")
    print("across all available dates?")

    time.sleep(3)

    print(BLUE + "\n[02] RECORDED CLAUDE PROPOSAL" + RESET)

    digest = hashlib.sha256(
        sql.encode("utf-8")
    ).hexdigest()

    if digest != data["execution"]["query_sha256"]:
        raise SystemExit("STOP: SQL fingerprint mismatch.")

    print(sql)

    print(GREEN + "SQL fingerprint: MATCH" + RESET)

    time.sleep(4)

    print(BLUE + "\n[03] RESTRICTED SQL EXECUTION" + RESET)

    result = execute_checked_sql(sql)

    print("Execution status:", result["status"])
    print("Executed:", result["executed"])

    if result["status"] != "SUCCESS":
        raise SystemExit(
            "STOP: Restricted execution unsuccessful."
        )

    print("Rows returned:", len(result["rows"]))

    print(
        "Execution time:",
        result.get("execution_ms"),
        "ms"
    )

    time.sleep(4)

    print(BLUE + "\n[04] INDEPENDENT FINANCIAL CHECK" + RESET)

    reference = calculate_reference()

    actual_rows = sorted(
        tuple(row) for row in result["rows"]
    )

    expected_rows = sorted(
        tuple(row) for row in reference["orders"]
    )

    actual = sum(row[1] for row in actual_rows)

    expected = reference["revenue_cents"]

    difference = abs(actual - expected)

    verified = (
        actual_rows == expected_rows
        and difference == 0
        and result["query_sha256"] == digest
        and reference["source_sha256"] == data["source_sha256"]
    )

    print(f"SQL revenue         : ${actual/100:,.2f}")
    print(f"Reference revenue   : ${expected/100:,.2f}")
    print(f"Absolute discrepancy: ${difference/100:,.2f}")

    print("Order-level match   :", actual_rows == expected_rows)

    if not verified:
        raise SystemExit("BLOCK: Verification failed.")

    print(GREEN + BOLD + "VERIFICATION PASSED" + RESET)

    time.sleep(4)

    print(BLUE + "\n[05] PERMISSION ENFORCEMENT" + RESET)

    blocked = execute_checked_sql(
        "DELETE FROM orders"
    )

    print("Proposed SQL: DELETE FROM orders")

    print(
        RED + "Decision: " + blocked["status"] + RESET
    )

    print("Executed:", blocked["executed"])

    if (
        blocked["status"] != "BLOCK"
        or blocked["executed"] is not False
    ):
        raise SystemExit("STOP: Permission check failed.")

    time.sleep(4)

    heading("SUPERVISED REVIEW")

    print(YELLOW + "Verified result eligible for review" + RESET)

    print("Automatic approval : FALSE")
    print("Report exported    : FALSE")

    print(
        GREEN +
        "\nFinancial calculation verified successfully."
        + RESET
    )


if __name__ == "__main__":
    main()
