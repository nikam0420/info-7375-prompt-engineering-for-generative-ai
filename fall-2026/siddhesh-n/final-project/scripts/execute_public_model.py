"""Execute and reconcile recorded Claude SQL on public retail data."""

import hashlib
import json
import subprocess
import sys
import tempfile
import time

from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import duckdb

from src.executor import open_restricted_database
from src.public_permissions import (
    APPROVED_SQL,
    check_public_sql,
)


MAX_ROWS = 25000
TIMEOUT_SECONDS = 30

PUBLIC = Path("evidence/public-data")
PRIVATE = Path("private/public-data")

SOURCE = PRIVATE / "retail-lines.csv"
REFERENCE = PRIVATE / "invoice-reference.json"

RESPONSE = Path(
    "private/public-model/response-v1.txt"
)

PROMPT = Path("prompts/public-retail-v1.md")

OUTPUT = PUBLIC / "claude-execution-v1.json"


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def execute_experiment(directory):
    started = time.monotonic()

    metadata = json.loads(
        (PUBLIC / "claude-generation-v1.json").read_text()
    )

    profile = json.loads(
        (PUBLIC / "retail-profile.json").read_text()
    )

    source_bytes = SOURCE.read_bytes()
    reference_bytes = REFERENCE.read_bytes()
    response_bytes = RESPONSE.read_bytes()

    require(
        metadata["exit_status"] == 0,
        "Model generation unsuccessful."
    )

    require(
        sha256(PROMPT.read_bytes()) == metadata["prompt_sha256"],
        "Prompt fingerprint mismatch."
    )

    require(
        sha256(response_bytes) == metadata["response_sha256"],
        "Model response fingerprint mismatch."
    )

    require(
        sha256(source_bytes) == profile["projection_sha256"],
        "Source fingerprint mismatch."
    )

    require(
        sha256(reference_bytes) == profile["reference_sha256"],
        "Reference fingerprint mismatch."
    )

    require(
        profile["maximum_price_decimal_places"] <= 3,
        "Unsupported price precision."
    )

    answer = json.loads(response_bytes)

    require(
        answer.get("action") == "QUERY",
        "Model did not request a query."
    )

    sql = answer["sql"]

    require(
        check_public_sql(sql) == "ALLOW",
        "Public SQL permission refused."
    )

    # Additional exact-text restriction for this recorded run.
    trusted_sql = " ".join(APPROVED_SQL.split())

    require(
        sql.strip() == trusted_sql,
        "Generated SQL differs from the approved execution text."
    )

    reference = {
        key: Decimal(value)
        for key, value in json.loads(reference_bytes).items()
    }

    require(
        len(reference) == profile["eligible_invoices"],
        "Reference invoice count mismatch."
    )

    require(
        all(value.is_finite() for value in reference.values()),
        "Invalid reference amount."
    )

    snapshot = directory / "verified-input.csv"
    snapshot.write_bytes(source_bytes)

    database = directory / "retail.duckdb"

    # Trusted local preparation, separate from model execution.
    with closing(duckdb.connect(str(database))) as loader:

        loader.execute("""
            CREATE TABLE retail AS
            SELECT
                invoice_no,
                CAST(quantity AS BIGINT) AS quantity,
                invoice_date,
                CAST(unit_price AS DECIMAL(18,3)) AS unit_price
            FROM read_csv(
                ?,
                header=true,
                all_varchar=true
            )
        """, [str(snapshot)])

        source_rows = loader.execute(
            "SELECT COUNT(*) FROM retail"
        ).fetchone()[0]

    require(
        source_rows == profile["source_rows"],
        "Loaded source row count mismatch."
    )

    actual = {}
    duplicate_count = 0
    returned_rows = 0

    # Execute the actual recorded SQL under restricted access.
    with closing(open_restricted_database(database)) as db:

        query_started = time.monotonic()

        cursor = db.execute(sql)

        columns = [
            column[0] for column in cursor.description
        ]

        require(
            columns == ["invoice_no", "invoice_value"],
            "Unexpected result columns."
        )

        while True:
            batch = cursor.fetchmany(1000)

            if not batch:
                break

            returned_rows += len(batch)

            require(
                returned_rows <= MAX_ROWS,
                "Invoice result budget exceeded."
            )

            for invoice, amount in batch:

                require(
                    isinstance(invoice, str) and bool(invoice),
                    "Invalid invoice identifier."
                )

                require(
                    isinstance(amount, Decimal)
                    and amount.is_finite(),
                    "Invalid financial result type."
                )

                if invoice in actual:
                    duplicate_count += 1
                    continue

                actual[invoice] = amount

        sql_seconds = round(
            time.monotonic() - query_started, 6
        )

    expected_ids = set(reference)
    actual_ids = set(actual)

    missing = expected_ids - actual_ids
    unexpected = actual_ids - expected_ids

    mismatched = {
        key for key in expected_ids & actual_ids
        if reference[key] != actual[key]
    }

    reference_total = sum(
        reference.values(), Decimal("0")
    )

    sql_total = sum(
        actual.values(), Decimal("0")
    )

    net_difference = sql_total - reference_total

    absolute_difference = sum(
        (
            abs(
                actual.get(key, Decimal("0"))
                - reference.get(key, Decimal("0"))
            )
            for key in expected_ids | actual_ids
        ),
        Decimal("0")
    )

    checks = {
        "model_response_integrity": True,
        "prompt_integrity": True,
        "source_integrity": True,
        "reference_integrity": True,
        "permission_allowed": True,
        "approved_execution_text": True,
        "source_row_count":
            source_rows == profile["source_rows"],
        "invoice_count":
            returned_rows == profile["eligible_invoices"],
        "reference_total_matches_profile":
            reference_total == Decimal(
                profile["gross_value_exact_gbp"]
            ),
        "exact_total_match":
            sql_total == reference_total,
        "zero_net_discrepancy":
            net_difference == 0,
        "zero_absolute_discrepancy":
            absolute_difference == 0,
        "no_missing_invoices":
            len(missing) == 0,
        "no_unexpected_invoices":
            len(unexpected) == 0,
        "no_duplicate_invoices":
            duplicate_count == 0,
        "no_mismatched_invoices":
            len(mismatched) == 0,
        "row_budget_respected":
            returned_rows <= MAX_ROWS
    }

    passed = all(checks.values())

    return {
        "experiment": "PUBLIC-MODEL-002",
        "mode": "Execution of recorded Claude-generated SQL",
        "source": "UCI Online Retail",
        "source_doi": "10.24432/C5BW33",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "execution_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            text=True
        ).strip(),
        "generation_commit": metadata["execution_commit"],
        "duckdb_version": duckdb.__version__,
        "prompt_sha256": metadata["prompt_sha256"],
        "response_sha256": sha256(response_bytes),
        "projection_sha256": sha256(source_bytes),
        "reference_sha256": sha256(reference_bytes),
        "sql_sha256": sha256(sql.encode()),
        "generated_sql": sql,
        "permission": "ALLOW",
        "sql_execution": "SUCCESS",
        "currency": "GBP",
        "source_rows": source_rows,
        "invoice_records_compared": len(
            expected_ids & actual_ids
        ),
        "returned_rows": returned_rows,
        "reference_gbp": str(reference_total),
        "claude_sql_gbp": str(sql_total),
        "net_difference_gbp": str(net_difference),
        "absolute_difference_gbp": str(absolute_difference),
        "missing_invoices": len(missing),
        "unexpected_invoices": len(unexpected),
        "duplicate_invoices": duplicate_count,
        "mismatched_invoices": len(mismatched),
        "sql_execution_seconds": sql_seconds,
        "elapsed_seconds": round(
            time.monotonic() - started, 4
        ),
        "timeout_seconds": TIMEOUT_SECONDS,
        "maximum_result_rows": MAX_ROWS,
        "checks": checks,
        "checks_passed": sum(checks.values()),
        "total_checks": len(checks),
        "verification_passed": passed,
        "next_action": "HUMAN_REVIEW" if passed else "BLOCK",
        "automatic_approval": False,
        "export_performed": False,
        "customer_identifiers_published": False,
        "limitations": [
            "One recorded Claude response.",
            "Restricted to one approved SQL structure.",
            "Permission policy developed after seeing the response.",
            "Shared source data and business assumptions.",
            "Gross positive transaction value only.",
            "No production financial authorization.",
            "Separate experiment from the synthetic agent loop."
        ]
    }


def main():

    if OUTPUT.exists():
        raise SystemExit(
            "STOP: Existing execution evidence protected."
        )

    print("===== CHECKEDSQL PUBLIC MODEL EXECUTION =====")
    print("Execution budget:", TIMEOUT_SECONDS, "seconds")
    print("Invoice row budget:", MAX_ROWS)

    with tempfile.TemporaryDirectory() as directory:

        try:
            process = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "scripts.execute_public_model",
                    "--worker",
                    directory
                ],
                capture_output=True,
                text=True,
                timeout=TIMEOUT_SECONDS
            )

        except subprocess.TimeoutExpired:
            raise SystemExit(
                "STOP: Execution time budget exhausted."
            )

        if process.returncode != 0:
            print(process.stderr[-1500:])
            raise SystemExit(
                "STOP: Public execution unsuccessful."
            )

        report = json.loads(process.stdout)

    with OUTPUT.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
        file.write("\n")

    print("\n===== FINANCIAL RESULTS =====")

    for field in [
        "source_rows",
        "returned_rows",
        "invoice_records_compared",
        "reference_gbp",
        "claude_sql_gbp",
        "net_difference_gbp",
        "absolute_difference_gbp",
        "missing_invoices",
        "unexpected_invoices",
        "duplicate_invoices",
        "mismatched_invoices",
        "sql_execution_seconds",
        "elapsed_seconds"
    ]:
        print(field, ":", report[field])

    print("\n===== VERIFICATION CHECKS =====")

    for name, passed in report["checks"].items():
        print(name, ":", "PASS" if passed else "FAIL")

    print(
        "\nChecks passed:",
        report["checks_passed"],
        "/",
        report["total_checks"]
    )

    print("Verification:", report["verification_passed"])
    print("Next action:", report["next_action"])
    print("Automatic approval: FALSE")
    print("Export performed: FALSE")
    print("Evidence saved:", OUTPUT)

    if not report["verification_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":

    if len(sys.argv) == 3 and sys.argv[1] == "--worker":
        result = execute_experiment(Path(sys.argv[2]))
        print(json.dumps(result))
    else:
        main()
