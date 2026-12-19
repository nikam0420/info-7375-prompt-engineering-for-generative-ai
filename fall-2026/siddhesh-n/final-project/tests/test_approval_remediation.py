"""Post-audit approval integrity and accountability tests."""

import json
import shutil

import pytest

import src.approval_workflow as gate

from src.approval import proposal_fingerprint


@pytest.fixture
def isolated_gate(tmp_path, monkeypatch):

    monkeypatch.setattr(
        gate,
        "DATABASE",
        tmp_path / "approvals.sqlite"
    )

    monkeypatch.setattr(
        gate,
        "EXPORT_DIR",
        tmp_path / "exports"
    )

    return gate


def make_decision(gate, decision="APPROVE"):

    proposal = gate.build_proposal()

    return gate.record_decision(
        proposal,
        "project_owner",
        decision,
        "Synthetic post-audit regression decision",
        proposal_fingerprint(proposal)
    )


def get_events(gate, decision_id):

    db = gate.connect_db()

    try:

        return [
            dict(row)
            for row in db.execute(
                """
                SELECT * FROM events
                WHERE decision_id = ?
                ORDER BY recorded_at
                """,
                (decision_id,)
            ).fetchall()
        ]

    finally:
        db.close()


def get_decision(gate, decision_id):

    db = gate.connect_db()

    try:

        row = db.execute(
            """
            SELECT * FROM decisions
            WHERE decision_id = ?
            """,
            (decision_id,)
        ).fetchone()

        return dict(row)

    finally:
        db.close()


def test_metric_version_present(isolated_gate):

    proposal = isolated_gate.build_proposal()

    assert "metric_version" in proposal
    assert proposal["metric_version"]


def test_verification_status_recorded(isolated_gate):

    decision_id = make_decision(isolated_gate)

    record = get_decision(isolated_gate, decision_id)

    assert record["verification_status"] == "PASSED"


def test_approval_expiration_recorded(isolated_gate):

    from datetime import datetime

    decision_id = make_decision(isolated_gate)

    record = get_decision(isolated_gate, decision_id)

    created = datetime.fromisoformat(
        record["recorded_at"]
    )

    expires = datetime.fromisoformat(
        record["expires_at"]
    )

    assert (expires - created).total_seconds() == 900


def test_approval_authorization_recorded(isolated_gate):

    decision_id = make_decision(isolated_gate)

    record = get_decision(isolated_gate, decision_id)

    assert record["export_authorized"] == 1


@pytest.mark.parametrize(
    "decision",
    ["REFUSE", "DEFER", "STOP"]
)
def test_nonapproval_never_authorized(
    isolated_gate, decision
):

    decision_id = make_decision(
        isolated_gate, decision
    )

    record = get_decision(isolated_gate, decision_id)

    assert record["export_authorized"] == 0
    assert record["expires_at"] is None


def test_consumption_removes_authorization(isolated_gate):

    decision_id = make_decision(isolated_gate)

    isolated_gate.export_report(decision_id)

    record = get_decision(isolated_gate, decision_id)

    assert record["consumed"] == 1
    assert record["export_authorized"] == 0


def test_revocation_removes_authorization(isolated_gate):

    decision_id = make_decision(isolated_gate)

    isolated_gate.revoke_approval(
        decision_id,
        "project_owner",
        "Synthetic revocation test"
    )

    record = get_decision(isolated_gate, decision_id)

    assert record["revoked"] == 1
    assert record["export_authorized"] == 0


def test_refused_export_audited(isolated_gate):

    decision_id = make_decision(
        isolated_gate, "REFUSE"
    )

    with pytest.raises(PermissionError):
        isolated_gate.export_report(decision_id)

    events = get_events(isolated_gate, decision_id)

    assert any(
        event["event_type"] == "EXPORT_DENIED"
        and event["reason"].strip()
        for event in events
    )


def test_existing_report_denial_audited(isolated_gate):

    decision_id = make_decision(isolated_gate)

    destination = isolated_gate.export_report(
        decision_id
    )

    original = destination.read_bytes()

    with pytest.raises(FileExistsError):
        isolated_gate.export_report(decision_id)

    events = get_events(isolated_gate, decision_id)

    assert any(
        event["event_type"] == "EXPORT_DENIED"
        for event in events
    )

    assert destination.read_bytes() == original


def test_revoked_export_audited(isolated_gate):

    decision_id = make_decision(isolated_gate)

    isolated_gate.revoke_approval(
        decision_id,
        "project_owner",
        "Synthetic revocation"
    )

    with pytest.raises(PermissionError):
        isolated_gate.export_report(decision_id)

    events = get_events(isolated_gate, decision_id)

    assert any(
        event["event_type"] == "EXPORT_DENIED"
        for event in events
    )


def test_consumed_export_audited(isolated_gate):

    decision_id = make_decision(isolated_gate)

    destination = isolated_gate.export_report(
        decision_id
    )

    destination.unlink()

    with pytest.raises(PermissionError):
        isolated_gate.export_report(decision_id)

    events = get_events(isolated_gate, decision_id)

    assert any(
        event["event_type"] == "EXPORT_DENIED"
        for event in events
    )

    assert not destination.exists()


def test_modified_recovery_rows_rejected(
    isolated_gate, tmp_path, monkeypatch
):

    original_root = isolated_gate.ROOT

    work = tmp_path / "isolated_project"

    shutil.copytree(
        original_root / "evidence/failures",
        work / "evidence/failures"
    )

    shutil.copytree(
        original_root / "data/synthetic/controlled_failure",
        work / "data/synthetic/controlled_failure"
    )

    recovery = (
        work
        / "evidence/failures/recovery-verification.json"
    )

    record = json.loads(recovery.read_text())

    record["corrected_orders"] = [[101, 99999]]

    recovery.write_text(json.dumps(record, indent=2))

    monkeypatch.setattr(
        isolated_gate, "ROOT", work
    )

    with pytest.raises(ValueError):
        isolated_gate.build_proposal()


def test_modified_recovery_sql_rejected(
    isolated_gate, tmp_path, monkeypatch
):

    original_root = isolated_gate.ROOT

    work = tmp_path / "isolated_project"

    shutil.copytree(
        original_root / "evidence/failures",
        work / "evidence/failures"
    )

    shutil.copytree(
        original_root / "data/synthetic/controlled_failure",
        work / "data/synthetic/controlled_failure"
    )

    recovery = (
        work
        / "evidence/failures/recovery-verification.json"
    )

    record = json.loads(recovery.read_text())

    record["corrected_sql"] = (
        "SELECT order_id, order_total_cents "
        "FROM orders WHERE status = 'cancelled'"
    )

    recovery.write_text(json.dumps(record, indent=2))

    monkeypatch.setattr(
        isolated_gate, "ROOT", work
    )

    with pytest.raises(ValueError):
        isolated_gate.build_proposal()
