"""Validate saved live agent proposals before human review."""

import hashlib
import json
import uuid

from pathlib import Path

from src.approval import proposal_fingerprint
from src.permissions import check_sql_permission
from src.reference import calculate_reference
from src.reconciliation import reconcile_orders
from src.agent import SUPPORTED_QUESTION


ROOT = Path(__file__).resolve().parents[1]

RUN_DIRECTORY = ROOT / "evidence" / "agent-runs"


def load_live_proposal(run_id):

    try:
        normalized_id = str(uuid.UUID(run_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Invalid run identifier.")

    if normalized_id != run_id:
        raise ValueError("Noncanonical run identifier.")

    source = RUN_DIRECTORY / f"live-{run_id}.json"

    if not source.is_file() or source.is_symlink():
        raise ValueError("Live agent evidence unavailable.")

    record = json.loads(source.read_text())

    run = record["run"]

    if run["run_id"] != run_id:
        raise ValueError("Run identifier mismatch.")

    if run["mode"] != "live_claude":
        raise ValueError("Expected live Claude execution.")

    if run["status"] != "HUMAN_REVIEW":
        raise ValueError("Run is not eligible for approval.")

    if run["approved"] is not False:
        raise ValueError("Unexpected approval state.")

    if run["export_performed"] is not False:
        raise ValueError("Unexpected export state.")

    if not 1 <= run["attempt_count"] <= 3:
        raise ValueError("Attempt budget violated.")

    if len(run["attempts"]) != run["attempt_count"]:
        raise ValueError("Attempt history inconsistent.")

    if not 0 <= run["elapsed_seconds"] <= 60:
        raise ValueError("Runtime budget violated.")

    proposal = run["proposal"]

    if proposal["run_id"] != run_id:
        raise ValueError("Proposal run mismatch.")

    if proposal["mode"] != "live_claude":
        raise ValueError("Proposal mode mismatch.")

    if proposal["question"] != SUPPORTED_QUESTION:
        raise ValueError("Unsupported business question.")

    if proposal["policy_version"] != "1.0":
        raise ValueError("Unsupported policy version.")

    if proposal["export_destination"] != f"exports/{run_id}.json":
        raise ValueError("Unapproved export destination.")

    fingerprint = proposal_fingerprint(proposal)

    if fingerprint != run["proposal_fingerprint"]:
        raise ValueError("Proposal fingerprint mismatch.")

    if check_sql_permission(proposal["sql"]) != "ALLOW":
        raise ValueError("SQL permission rejected.")

    last_attempt = run["attempts"][-1]

    if last_attempt["verification_passed"] is not True:
        raise ValueError("Final attempt was not verified.")

    if last_attempt["permission"] != "ALLOW":
        raise ValueError("Recorded SQL permission invalid.")

    if last_attempt["sql"] != proposal["sql"]:
        raise ValueError("SQL differs from execution history.")

    execution = last_attempt["execution"]

    if execution["status"] != "SUCCESS":
        raise ValueError("SQL execution unsuccessful.")

    if execution["rows"] != proposal["rows"]:
        raise ValueError("Result differs from execution history.")

    query_hash = hashlib.sha256(
        proposal["sql"].encode("utf-8")
    ).hexdigest()

    if execution["query_sha256"] != query_hash:
        raise ValueError("SQL fingerprint mismatch.")

    reference = calculate_reference()

    if reference["source_sha256"] != proposal["source_sha256"]:
        raise ValueError("Source dataset changed.")

    if run["source_sha256"] != reference["source_sha256"]:
        raise ValueError("Run source mismatch.")

    reconciliation = reconcile_orders(
        reference["orders"],
        [tuple(row) for row in proposal["rows"]]
    )

    if reconciliation["verified"] is not True:
        raise ValueError("Independent reconciliation failed.")

    if reconciliation != proposal["reconciliation"]:
        raise ValueError("Stored reconciliation inconsistent.")

    if reference["revenue_cents"] != proposal["revenue_cents"]:
        raise ValueError("Revenue mismatch.")

    return proposal


def build_live_review(run_id):
    """Construct the exact report that a reviewer will see."""

    proposal = load_live_proposal(run_id)

    report = {
        "title": "CheckedSQL Live Agent Revenue Report",
        "run_id": run_id,
        "dataset": proposal["dataset"],
        "business_question": proposal["question"],
        "revenue_cents": proposal["revenue_cents"],
        "currency": "USD",
        "verification": "PASSED",
        "scope": "Live Claude execution on synthetic financial data"
    }

    return {
        "run_id": run_id,
        "agent_proposal": proposal,
        "metric_version": "completed-orders-v1",
        "agent_proposal_fingerprint":
            proposal_fingerprint(proposal),
        "report": report,
        "export_destination": proposal["export_destination"],
        "policy_version": proposal["policy_version"]
    }
