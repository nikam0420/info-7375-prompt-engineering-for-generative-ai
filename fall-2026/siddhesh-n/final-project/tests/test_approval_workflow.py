"""Isolated synthetic approval workflow tests."""

import json
import pytest

from datetime import timedelta

import src.approval_workflow as gate
from src.approval import proposal_fingerprint


@pytest.fixture
def isolated_gate(tmp_path, monkeypatch):

    monkeypatch.setattr(
        gate,
        "DATABASE",
        tmp_path / "test-approvals.sqlite"
    )

    monkeypatch.setattr(
        gate,
        "EXPORT_DIR",
        tmp_path / "exports"
    )

    return gate


def approve(gate):

    proposal = gate.build_proposal()

    return gate.record_decision(
        proposal,
        "project_owner",
        "APPROVE",
        "Synthetic test approval",
        proposal_fingerprint(proposal)
    )


def test_valid_approved_export(isolated_gate):

    gate = isolated_gate
    decision_id = approve(gate)

    destination = gate.export_report(decision_id)

    assert destination.exists()

    report = json.loads(destination.read_text())

    assert report == gate.build_proposal()["report"]
    assert report["revenue_cents"] == 10000


def test_refused_export(isolated_gate):

    gate = isolated_gate

    decision_id = gate.record_decision(
        gate.build_proposal(),
        "project_owner",
        "REFUSE",
        "Synthetic refusal"
    )

    with pytest.raises(PermissionError):
        gate.export_report(decision_id)


def test_deferred_export(isolated_gate):

    gate = isolated_gate

    decision_id = gate.record_decision(
        gate.build_proposal(),
        "project_owner",
        "DEFER",
        "Additional clarification required"
    )

    with pytest.raises(PermissionError):
        gate.export_report(decision_id)


def test_revoked_approval(isolated_gate):

    gate = isolated_gate
    decision_id = approve(gate)

    gate.revoke_approval(
        decision_id,
        "project_owner",
        "Synthetic revocation"
    )

    with pytest.raises(PermissionError):
        gate.export_report(decision_id)

    history = gate.show_history()

    assert any(
        event["event_type"] == "REVOKED"
        for event in history
    )


def test_consumed_approval_empty_destination(isolated_gate):

    gate = isolated_gate
    decision_id = approve(gate)

    destination = gate.export_report(decision_id)

    assert destination.exists()

    # Remove only the temporary test export.
    destination.unlink()

    assert not destination.exists()

    with pytest.raises(PermissionError):
        gate.export_report(decision_id)

    assert not destination.exists()


def test_modified_report(isolated_gate, monkeypatch):

    gate = isolated_gate
    decision_id = approve(gate)

    original_builder = gate.build_proposal

    def modified_proposal():

        proposal = original_builder()
        proposal["report"]["revenue_cents"] = 99999

        return proposal

    monkeypatch.setattr(
        gate,
        "build_proposal",
        modified_proposal
    )

    with pytest.raises(PermissionError):
        gate.export_report(decision_id)


def test_wrong_confirmation(isolated_gate):

    gate = isolated_gate

    with pytest.raises(ValueError):
        gate.record_decision(
            gate.build_proposal(),
            "project_owner",
            "APPROVE",
            "Test incorrect confirmation",
            "0" * 64
        )


def test_unauthorized_reviewer(isolated_gate):

    gate = isolated_gate
    proposal = gate.build_proposal()

    with pytest.raises(PermissionError):
        gate.record_decision(
            proposal,
            "unauthorized_operator",
            "APPROVE",
            "Unauthorized test",
            proposal_fingerprint(proposal)
        )


def test_missing_reason(isolated_gate):

    gate = isolated_gate
    proposal = gate.build_proposal()

    with pytest.raises(ValueError):
        gate.record_decision(
            proposal,
            "project_owner",
            "APPROVE",
            "   ",
            proposal_fingerprint(proposal)
        )


def test_superseded_approval(isolated_gate):

    gate = isolated_gate
    decision_id = approve(gate)

    gate.record_decision(
        gate.build_proposal(),
        "project_owner",
        "REFUSE",
        "Updated decision"
    )

    with pytest.raises(PermissionError):
        gate.export_report(decision_id)


def test_expired_approval(isolated_gate, monkeypatch):

    gate = isolated_gate

    start = gate.utc_now()

    monkeypatch.setattr(
        gate,
        "utc_now",
        lambda: start
    )

    decision_id = approve(gate)

    monkeypatch.setattr(
        gate,
        "utc_now",
        lambda: start + timedelta(seconds=900)
    )

    with pytest.raises(PermissionError):
        gate.export_report(decision_id)


def test_existing_destination(isolated_gate):

    gate = isolated_gate
    decision_id = approve(gate)

    gate.EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    destination = gate.EXPORT_DIR / "CF01-revenue.json"

    destination.write_text("Protected existing report")

    with pytest.raises(FileExistsError):
        gate.export_report(decision_id)

    assert destination.read_text() == "Protected existing report"
