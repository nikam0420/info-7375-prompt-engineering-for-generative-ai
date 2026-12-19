"""CheckedSQL persistent human approval workflow."""

import json
import sqlite3
import uuid
import hashlib

from datetime import datetime, timezone, timedelta
from pathlib import Path

from src.approval import (
    proposal_fingerprint,
    approval_is_valid,
    APPROVAL_LIFETIME_SECONDS
)


ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "private" / "approval-history.sqlite"
EXPORT_DIR = ROOT / "exports"

AUTHORIZED_REVIEWER = "project_owner"


def utc_now():
    return datetime.now(timezone.utc)


def connect_db():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)

    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row

    db.execute("""
        CREATE TABLE IF NOT EXISTS decisions (
            decision_id TEXT PRIMARY KEY,
            run_id TEXT NOT NULL,
            fingerprint TEXT NOT NULL,
            reviewer TEXT NOT NULL,
            decision TEXT NOT NULL,
            reason TEXT NOT NULL,
            recorded_at TEXT NOT NULL,
            consumed INTEGER NOT NULL DEFAULT 0,
            revoked INTEGER NOT NULL DEFAULT 0
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS events (
            event_id TEXT PRIMARY KEY,
            decision_id TEXT NOT NULL,
            event_type TEXT NOT NULL,
            actor TEXT NOT NULL,
            reason TEXT NOT NULL,
            recorded_at TEXT NOT NULL
        )
    """)

    # Keep historical rows unchanged except for new, fail-closed defaults.
    try:
        db.execute("BEGIN IMMEDIATE")
        existing = {row[1] for row in db.execute("PRAGMA table_info(decisions)")}
        for name, declaration in (
            ("verification_status", "TEXT"),
            ("expires_at", "TEXT"),
            ("export_authorized", "INTEGER NOT NULL DEFAULT 0"),
            ("metric_version", "TEXT"),
        ):
            if name not in existing:
                db.execute(f"ALTER TABLE decisions ADD COLUMN {name} {declaration}")
        db.execute("""
            UPDATE decisions SET export_authorized = 0
            WHERE export_authorized = 1 AND
              (expires_at IS NULL OR expires_at <= ? OR consumed != 0 OR revoked != 0)
        """, (utc_now().isoformat(),))
        db.commit()
    except Exception:
        db.rollback()
        db.close()
        raise
    return db


def record_event(db, decision_id, event_type, actor, reason):

    db.execute(
        """
        INSERT INTO events VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            str(uuid.uuid4()),
            decision_id,
            event_type,
            actor,
            reason,
            utc_now().isoformat()
        )
    )


def build_proposal():
    """Build a proposal from the verified CF01 recovery."""

    folder = ROOT / "evidence" / "failures"

    recovery_file = folder / "recovery-verification.json"
    original_file = folder / "join-failure.json"
    check_file = folder / "independent-check.json"

    recovery = json.loads(recovery_file.read_text())
    original = json.loads(original_file.read_text())
    check = json.loads(check_file.read_text())

    original_hash = hashlib.sha256(
        original_file.read_bytes()
    ).hexdigest()

    check_hash = hashlib.sha256(
        check_file.read_bytes()
    ).hexdigest()

    if recovery["original_failure_sha256"] != original_hash:
        raise ValueError("Original evidence changed.")

    if recovery["independent_check_sha256"] != check_hash:
        raise ValueError("Independent evidence changed.")

    if check["failure_record_sha256"] != original_hash:
        raise ValueError("Evidence chain mismatch.")

    data_folder = (
        ROOT / "data" / "synthetic" / "controlled_failure"
    )

    data_hashes = {
        file.name: hashlib.sha256(
            file.read_bytes()
        ).hexdigest()
        for file in sorted(data_folder.glob("*.csv"))
    }

    if data_hashes != original["source_sha256"]:
        raise ValueError("Source dataset changed.")

    reconciliation = recovery["reconciliation"]

    if recovery["verification_passed"] is not True:
        raise ValueError("Verification failed.")

    if reconciliation["verified"] is not True:
        raise ValueError("Reconciliation failed.")

    if reconciliation["absolute_difference_cents"] != 0:
        raise ValueError("Financial discrepancy detected.")

    for field in (
        "missing_ids",
        "unexpected_ids",
        "duplicate_ids",
        "mismatched_ids"
    ):
        if reconciliation[field]:
            raise ValueError("Order integrity failure.")

    amount = recovery["corrected_revenue_cents"]

    if type(amount) is not int:
        raise ValueError("Invalid financial amount.")

    if amount != recovery["reference_revenue_cents"]:
        raise ValueError("Reference mismatch.")

    if amount != check["reference_revenue_cents"]:
        raise ValueError("Independent amount mismatch.")

    # Rebuild the calculation every time CF01 is resolved, including export.
    from src.executor import execute_checked_sql
    from src.reference import calculate_reference
    from src.reconciliation import reconcile_orders

    approved_sql = (
        "SELECT order_id, order_total_cents FROM orders "
        "WHERE status = 'completed' ORDER BY order_id"
    )
    sql = recovery["corrected_sql"]
    if not isinstance(sql, str) or " ".join(sql.split()) != approved_sql:
        raise ValueError("CF01 query differs from the approved calculation.")
    reference = calculate_reference()
    if (reference["source_sha256"] != data_hashes["orders.csv"]
            or reference["revenue_cents"] != amount):
        raise ValueError("Independent CSV reference mismatch.")
    result = execute_checked_sql(sql)
    if (result.get("status") != "SUCCESS" or result.get("executed") is not True
            or result.get("columns") != ["order_id", "order_total_cents"]):
        raise ValueError("Restricted CF01 execution failed.")
    rows = result["rows"]
    fresh = reconcile_orders(reference["orders"], rows)
    if (not fresh["verified"] or fresh["actual_total_cents"] != amount
            or json.dumps(rows) != json.dumps(recovery["corrected_orders"])
            or json.dumps(fresh, sort_keys=True) != json.dumps(reconciliation, sort_keys=True)):
        raise ValueError("CF01 recovery does not match fresh results.")
    if any(hashlib.sha256((data_folder / name).read_bytes()).hexdigest() != digest
           for name, digest in data_hashes.items()):
        raise ValueError("Source changed during verification.")

    report = {
        "title": "CheckedSQL Verified Revenue Report",
        "dataset": "CF01 synthetic transactions",
        "revenue_cents": amount,
        "currency": "USD",
        "verification": "PASSED",
        "scope": "Educational synthetic demonstration"
    }

    return {
        "run_id": "CF01",
        "policy_version": "1.0",
        "metric_version": "completed-orders-v1",
        "business_question": (
            "What is total completed-order revenue?"
        ),
        "metric_definition": (
            "Count each completed order once in integer cents."
        ),
        "dataset_fingerprints": data_hashes,
        "sql": recovery["corrected_sql"],
        "query_result": recovery["corrected_orders"],
        "reference_cents": recovery["reference_revenue_cents"],
        "reconciliation": reconciliation,
        "report": report,
        "export_destination": "exports/CF01-revenue.json",
        "recovery_sha256": hashlib.sha256(
            recovery_file.read_bytes()
        ).hexdigest()
    }



def resolve_proposal(run_id):
    """Rebuild the current proposal for the requested run."""

    if run_id == "CF01":
        return build_proposal()

    from src.live_proposal import build_live_review

    return build_live_review(run_id)


def decision_run_id(decision_id):
    """Resolve a decision using persistent approval records."""

    db = connect_db()

    try:
        row = db.execute(
            "SELECT run_id FROM decisions WHERE decision_id = ?",
            (decision_id,)
        ).fetchone()

        if row is None:
            raise PermissionError("Approval record missing.")

        return row["run_id"]

    finally:
        db.close()


def record_decision(proposal, reviewer, decision, reason,
                    confirmation=""):

    if reviewer != AUTHORIZED_REVIEWER:
        raise PermissionError("Unauthorized reviewer.")

    decision = decision.strip().upper()
    reason = reason.strip()

    if decision not in {"APPROVE", "REFUSE", "DEFER", "STOP"}:
        raise ValueError("Invalid decision.")

    if not reason:
        raise ValueError("Decision reason is required.")

    fingerprint = proposal_fingerprint(proposal)

    current = resolve_proposal(proposal["run_id"])

    if proposal_fingerprint(current) != fingerprint:
        raise ValueError("Proposal changed during review.")

    if decision == "APPROVE" and confirmation != fingerprint:
        raise ValueError("Fingerprint confirmation failed.")

    if current["report"].get("verification") != "PASSED":
        raise ValueError("Verification required.")
    authorized = decision == "APPROVE"
    decision_id = str(uuid.uuid4())

    db = connect_db()

    try:
        with db:
            db.execute("BEGIN IMMEDIATE")
            now = utc_now()
            expiry = now + timedelta(seconds=APPROVAL_LIFETIME_SECONDS)
            db.execute("UPDATE decisions SET export_authorized=0 WHERE run_id=?",
                       (current["run_id"],))
            db.execute(
                """
                INSERT INTO decisions
                (decision_id, run_id, fingerprint, reviewer,
                 decision, reason, recorded_at, verification_status,
                 expires_at, export_authorized, metric_version)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    decision_id,
                    proposal["run_id"],
                    fingerprint,
                    reviewer,
                    decision,
                    reason,
                    now.isoformat(),
                    current["report"]["verification"],
                    expiry.isoformat() if authorized else None,
                    int(authorized),
                    current["metric_version"]
                )
            )

            record_event(
                db, decision_id, decision, reviewer, reason
            )
    finally:
        db.close()

    return decision_id


def revoke_approval(decision_id, reviewer, reason):

    if reviewer != AUTHORIZED_REVIEWER:
        raise PermissionError("Unauthorized reviewer.")

    if not reason.strip():
        raise ValueError("Revocation reason required.")

    db = connect_db()

    try:
        with db:
            updated = db.execute(
                """
                UPDATE decisions
                SET revoked = 1, export_authorized = 0
                WHERE decision_id = ?
                AND decision = 'APPROVE'
                AND consumed = 0
                AND revoked = 0
                """,
                (decision_id,)
            )

            if updated.rowcount != 1:
                raise ValueError("No active approval found.")

            record_event(
                db, decision_id, "REVOKED",
                reviewer, reason
            )
    finally:
        db.close()


def export_report(decision_id):
    """Log denials after the original transaction has rolled back."""
    progress = []
    try:
        return _export_report(decision_id, progress)
    except (FileExistsError, PermissionError, ValueError, KeyError, FileNotFoundError) as exc:
        if progress:
            raise
        db = connect_db()
        try:
            with db:
                # Only retain decision IDs already present in the local ledger.
                known = db.execute("SELECT 1 FROM decisions WHERE decision_id=?",
                                   (decision_id,)).fetchone()
                reason = {
                    FileExistsError: "Destination already exists.",
                    FileNotFoundError: "Required evidence unavailable.",
                    KeyError: "Required evidence field missing.",
                    ValueError: "Evidence or decision validation failed.",
                }.get(type(exc), "Authorization or destination check failed.")
                record_event(db, decision_id if known else "UNKNOWN",
                             "EXPORT_DENIED", "system", reason)
        finally:
            db.close()
        raise


def _export_report(decision_id, progress):

    run_id = decision_run_id(decision_id)
    proposal = resolve_proposal(run_id)
    fingerprint = proposal_fingerprint(proposal)

    filename = (
        "CF01-revenue.json"
        if run_id == "CF01"
        else f"{run_id}.json"
    )

    if proposal["export_destination"] != f"exports/{filename}":
        raise PermissionError("Export destination mismatch.")

    destination = EXPORT_DIR / filename

    if EXPORT_DIR.is_symlink():
        raise PermissionError("Invalid export directory.")

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Existing report cannot be overwritten.")

    db = connect_db()

    try:
        db.execute("BEGIN IMMEDIATE")

        approval = db.execute(
            "SELECT * FROM decisions WHERE decision_id = ?",
            (decision_id,)
        ).fetchone()

        if approval is None:
            raise PermissionError("Approval record missing.")

        if approval["decision"] != "APPROVE":
            raise PermissionError("Report was not approved.")

        if approval["reviewer"] != AUTHORIZED_REVIEWER:
            raise PermissionError("Unauthorized approval.")

        if not approval["reason"].strip():
            raise PermissionError("Approval reason missing.")

        latest = db.execute(
            """
            SELECT decision_id FROM decisions
            WHERE run_id = ?
            ORDER BY rowid DESC LIMIT 1
            """,
            (proposal["run_id"],)
        ).fetchone()

        if latest["decision_id"] != decision_id:
            raise PermissionError("Decision has been superseded.")

        recorded = datetime.fromisoformat(
            approval["recorded_at"]
        )

        age = (utc_now() - recorded).total_seconds()

        valid = approval_is_valid(
            approval["fingerprint"],
            fingerprint,
            age,
            bool(approval["consumed"]),
            bool(approval["revoked"])
        )

        expected_expiry = recorded + timedelta(seconds=APPROVAL_LIFETIME_SECONDS)
        if (approval["export_authorized"] != 1
                or approval["verification_status"] != "PASSED"
                or approval["metric_version"] != proposal["metric_version"]
                or approval["expires_at"] != expected_expiry.isoformat()):
            raise PermissionError("Invalid or inactive authorization record.")

        if not valid:
            raise PermissionError("Approval is no longer valid.")

        updated = db.execute(
            """
            UPDATE decisions
            SET consumed = 1, export_authorized = 0
            WHERE decision_id = ?
            AND consumed = 0
            AND revoked = 0
            """,
            (decision_id,)
        )

        if updated.rowcount != 1:
            raise PermissionError("Approval already consumed.")

        record_event(
            db,
            decision_id,
            "EXPORT_AUTHORIZED",
            "system",
            "Single-use authorization consumed."
        )

        db.commit()

        progress.append("consumed")
        try:
            with destination.open("x", encoding="utf-8") as file:
                json.dump(proposal["report"], file, indent=2)
                file.write("\n")

            with db:
                record_event(
                    db,
                    decision_id,
                    "EXPORTED",
                    "system",
                    "Approved local report written."
                )

        except OSError:
            with db:
                record_event(
                    db,
                    decision_id,
                    "EXPORT_FAILED",
                    "system",
                    "File write failed. Fresh approval required."
                )
            raise

        return destination

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def show_history():

    db = connect_db()

    try:
        rows = db.execute(
            "SELECT * FROM events ORDER BY rowid"
        ).fetchall()

        return [dict(row) for row in rows]

    finally:
        db.close()
