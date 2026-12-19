"""CheckedSQL bounded financial verification agent."""

import hashlib
import json
import subprocess
import time
import uuid

from datetime import datetime, timezone
from pathlib import Path

from src.permissions import check_sql_permission
from src.executor import execute_checked_sql
from src.reference import calculate_reference
from src.reconciliation import reconcile_orders
from src.approval import proposal_fingerprint


ROOT = Path(__file__).resolve().parents[1]

MAX_ATTEMPTS = 3
MAX_RUNTIME = 60

SUPPORTED_QUESTION = (
    "What is the total completed-order revenue "
    "across all available dates?"
)


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def sha256_text(text):
    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


class ClaudeAccessError(RuntimeError):
    pass


def call_claude(prompt, timeout):

    process = subprocess.run(
        ["claude", "-p", "--tools", ""],
        input=prompt,
        capture_output=True,
        text=True,
        timeout=timeout,
        cwd=ROOT
    )

    if process.returncode != 0:
        diagnostic = (process.stderr + process.stdout).lower()
        if "failed to authenticate" in diagnostic or "api error: 403" in diagnostic:
            raise ClaudeAccessError()
        raise RuntimeError("Claude execution failed.")

    return process.stdout


def build_prompt(question, feedback):

    template = (
        ROOT / "prompts" / "sql-generation-v1.md"
    ).read_text()

    instructions = template.split(
        "Business question:"
    )[0]

    prompt = (
        instructions
        + "\nBusiness question:\n"
        + question
        + "\n"
    )

    if feedback:
        prompt += (
            "\nPrevious attempt feedback:\n"
            + feedback
            + "\nCorrect the query. Return JSON only."
        )

    return prompt


from src.question_policy import resolve_question


def run_agent(
    question=SUPPORTED_QUESTION,
    model_call=None,
    output_root=None
):

    started = time.monotonic()
    deadline = started + MAX_RUNTIME

    run_id = str(uuid.uuid4())

    if output_root is None:
        output_root = ROOT / "private" / "agent-runs"

    directory = Path(output_root) / run_id
    directory.mkdir(parents=True, exist_ok=False)

    mode = (
        "live_claude"
        if model_call is None
        else "synthetic_model_simulation"
    )

    if model_call is None:
        model_call = call_claude

    state = {
        "run_id": run_id,
        "mode": mode,
        "question": question,
        "started_at": utc_now(),
        "dataset": "CF01 synthetic transactions",
        "maximum_attempts": MAX_ATTEMPTS,
        "maximum_runtime_seconds": MAX_RUNTIME,
        "attempts": [],
        "status": "RUNNING",
        "approved": False,
        "export_performed": False
    }

    def save_state():

        temporary = directory / "state.tmp"

        temporary.write_text(
            json.dumps(state, indent=2, default=str)
        )

        temporary.replace(directory / "state.json")

    def finish(status, reason):

        state["status"] = status
        state["stop_reason"] = reason
        state["finished_at"] = utc_now()

        state["elapsed_seconds"] = round(
            time.monotonic() - started, 3
        )

        state["attempt_count"] = len(state["attempts"])

        save_state()

        return state

    save_state()

    routing = resolve_question(
        question,
        SUPPORTED_QUESTION
    )

    state["question_routing"] = routing
    state["original_question"] = question

    if routing["decision"] != "ALLOW":
        return finish(
            "DEFER",
            "Question outside current verified metric scope."
        )

    question = routing["canonical_question"]
    state["question"] = question
    save_state()

    try:
        reference = calculate_reference()

    except (ValueError, OSError, KeyError, TypeError):
        return finish(
            "STOP",
            "Invalid or unavailable reference dataset."
        )

    state["source_sha256"] = reference["source_sha256"]

    feedback = ""

    for attempt_number in range(1, MAX_ATTEMPTS + 1):

        remaining = deadline - time.monotonic()

        if remaining <= 11:
            return finish(
                "STOP",
                "Insufficient remaining execution budget."
            )

        attempt = {
            "attempt": attempt_number,
            "started_at": utc_now(),
            "stage": "OBSERVE",
            "feedback_received": feedback,
        }

        state["attempts"].append(attempt)

        prompt = build_prompt(question, feedback)

        attempt["prompt_sha256"] = sha256_text(prompt)

        (directory / f"prompt-{attempt_number}.txt").write_text(
            prompt
        )

        attempt["stage"] = "DECIDE"

        save_state()

        try:

            raw = model_call(
                prompt,
                max(0.1, deadline - time.monotonic() - 11)
            )

            if time.monotonic() >= deadline:
                return finish(
                    "STOP",
                    "Runtime budget exhausted."
                )

            (directory / f"response-{attempt_number}.txt").write_text(
                raw
            )

            attempt["response_sha256"] = sha256_text(raw)

            response = json.loads(raw)

            if not isinstance(response, dict):
                raise ValueError("Invalid response format.")

        except subprocess.TimeoutExpired:

            attempt["stage"] = "TIMEOUT"

            return finish(
                "STOP",
                "Model execution exceeded time budget."
            )

        except ClaudeAccessError:
            attempt["stage"] = "MODEL_ERROR"
            return finish("STOP", "Claude authentication or access denied.")
        except FileNotFoundError as exc:
            attempt["stage"] = "MODEL_ERROR"
            reason = "Claude CLI missing." if exc.filename == "claude" else "Required file missing."
            return finish("STOP", reason)
        except (ValueError, TypeError, RuntimeError, OSError):

            attempt["stage"] = "MODEL_ERROR"

            return finish(
                "STOP",
                "Model response unavailable or invalid."
            )

        action = response.get("action")

        attempt["model_action"] = action

        if action == "DEFER":

            return finish(
                "DEFER",
                "Model requested clarification."
            )

        if action != "QUERY":

            return finish(
                "STOP",
                "Unrecognized model action."
            )

        sql = response.get("sql")

        if not isinstance(sql, str) or not sql.strip():

            return finish(
                "STOP",
                "Missing SQL proposal."
            )

        attempt["sql"] = sql
        attempt["stage"] = "VALIDATE"

        permission = check_sql_permission(sql)

        attempt["permission"] = permission

        save_state()

        if permission != "ALLOW":

            return finish(
                "BLOCK",
                "SQL permission policy rejected proposal."
            )

        if deadline - time.monotonic() <= 10:

            return finish(
                "STOP",
                "Insufficient remaining SQL execution budget."
            )

        attempt["stage"] = "ACT"

        save_state()

        execution = execute_checked_sql(sql)

        attempt["execution"] = execution

        if time.monotonic() >= deadline:

            return finish(
                "STOP",
                "Overall runtime budget exhausted."
            )

        if execution["status"] != "SUCCESS":

            return finish(
                execution["status"],
                execution.get("reason", "SQL execution failed.")
            )

        attempt["stage"] = "VERIFY"

        save_state()

        if execution["columns"] != [
            "order_id",
            "order_total_cents"
        ]:

            feedback = (
                "Incorrect result columns. Return order_id "
                "and order_total_cents for each completed order."
            )

            attempt["verification_passed"] = False
            attempt["recovery_feedback"] = feedback

            save_state()

            continue

        try:

            fresh_reference = calculate_reference()

            if (
                fresh_reference["source_sha256"]
                != reference["source_sha256"]
            ):

                return finish(
                    "STOP",
                    "Source dataset changed during execution."
                )

            actual_orders = [
                tuple(row)
                for row in execution["rows"]
            ]

            reconciliation = reconcile_orders(
                reference["orders"],
                actual_orders
            )

        except (ValueError, TypeError, OSError, KeyError):

            return finish(
                "STOP",
                "Financial verification could not be completed."
            )

        attempt["reconciliation"] = reconciliation

        attempt["verification_passed"] = (
            reconciliation["verified"]
        )

        if reconciliation["verified"]:

            if time.monotonic() >= deadline:

                return finish(
                    "STOP",
                    "Runtime budget exhausted before review."
                )

            proposal = {
                "run_id": run_id,
                "question": question,
                "dataset": state["dataset"],
                "source_sha256": reference["source_sha256"],
                "metric_definition":
                    "Completed orders counted once in cents",
                "sql": sql,
                "rows": execution["rows"],
                "revenue_cents":
                    reconciliation["actual_total_cents"],
                "reconciliation": reconciliation,
                "policy_version": "1.0",
                "mode": mode,
                "export_destination":
                    f"exports/{run_id}.json"
            }

            state["proposal"] = proposal

            state["proposal_fingerprint"] = (
                proposal_fingerprint(proposal)
            )

            attempt["stage"] = "VERIFIED"

            return finish(
                "HUMAN_REVIEW",
                "Independent reconciliation passed."
            )

        feedback = (
            "Financial reconciliation failed. Check for "
            "duplicate order IDs, missing orders, incorrect "
            "JOINs and incorrect financial aggregation. "
            "Return one row per eligible completed order."
        )

        attempt["stage"] = "RECOVER"
        attempt["recovery_feedback"] = feedback

        save_state()

    return finish(
        "STOP",
        "Maximum attempt budget exhausted."
    )
