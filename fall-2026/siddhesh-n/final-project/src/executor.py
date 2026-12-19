"""CheckedSQL restricted analytical execution engine."""

import hashlib
import json
import subprocess
import sys
import tempfile
import time

from datetime import datetime, timezone
from pathlib import Path

import duckdb

from src.database import create_controlled_database
from src.permissions import check_sql_permission


MAX_ROWS = 1000
MAX_SECONDS = 10
ROOT = Path(__file__).resolve().parents[1]


def open_restricted_database(path):
    """Open an initialized database with analytical restrictions."""

    connection = duckdb.connect(
        str(path),
        read_only=True,
        config={
            "enable_external_access": "false",
            "autoinstall_known_extensions": "false",
            "autoload_known_extensions": "false",
            "threads": "1",
            "memory_limit": "256MB",
        },
    )

    connection.execute("SET lock_configuration = true")

    return connection


def run_worker(sql):
    """Execute a permitted query inside a temporary database."""

    if check_sql_permission(sql) != "ALLOW":
        return {
            "status": "BLOCK",
            "executed": False,
            "rows": [],
            "reason": "Permission policy rejected query",
        }

    with tempfile.TemporaryDirectory() as folder:

        database = Path(folder) / "checked.duckdb"

        initializer = create_controlled_database(database)
        initializer.close()

        connection = open_restricted_database(database)

        try:
            cursor = connection.execute(sql)
            columns = [item[0] for item in cursor.description]
            rows = cursor.fetchmany(MAX_ROWS + 1)

            if len(rows) > MAX_ROWS:
                return {
                    "status": "STOP",
                    "executed": True,
                    "rows": [],
                    "reason": "Result row budget exceeded",
                }

            return {
                "status": "SUCCESS",
                "executed": True,
                "columns": columns,
                "rows": rows,
                "row_count": len(rows),
                "reason": "Restricted execution completed",
            }

        finally:
            connection.close()


def execute_checked_sql(sql):
    """Validate and execute an analytical query with a time budget."""

    started = time.monotonic()

    metadata = {
        "query_sha256": hashlib.sha256(
            str(sql).encode("utf-8")
        ).hexdigest(),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "row_limit": MAX_ROWS,
        "timeout_seconds": MAX_SECONDS,
        "dataset": "synthetic_controlled_failure",
    }

    if check_sql_permission(sql) != "ALLOW":

        result = {
            "status": "BLOCK",
            "executed": False,
            "rows": [],
            "reason": "Permission policy rejected query",
        }

    else:

        try:
            process = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "src.executor",
                    "--worker",
                ],
                input=json.dumps({"sql": sql}),
                capture_output=True,
                text=True,
                timeout=MAX_SECONDS,
                cwd=ROOT,
            )

            if process.returncode != 0:
                result = {
                    "status": "STOP",
                    "executed": None,
                    "rows": [],
                    "reason": "Execution worker failed",
                }

            else:
                result = json.loads(process.stdout)

        except subprocess.TimeoutExpired:
            result = {
                "status": "STOP",
                "executed": None,
                "rows": [],
                "reason": "Execution timeout exceeded",
            }

        except (OSError, ValueError):
            result = {
                "status": "STOP",
                "executed": None,
                "rows": [],
                "reason": "Execution infrastructure error",
            }

    result.update(metadata)

    result["execution_ms"] = round(
        (time.monotonic() - started) * 1000, 3
    )

    return result


if __name__ == "__main__":

    if sys.argv[1:] != ["--worker"]:
        raise SystemExit("Worker invocation required")

    request = json.load(sys.stdin)

    try:
        response = run_worker(request["sql"])

    except Exception as error:
        response = {
            "status": "STOP",
            "executed": None,
            "rows": [],
            "reason": type(error).__name__,
        }

    print(json.dumps(response, default=str))
