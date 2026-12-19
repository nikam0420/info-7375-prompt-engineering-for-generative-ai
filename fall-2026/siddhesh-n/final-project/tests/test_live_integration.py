"""Integration tests using recorded live Claude evidence."""

import json
import pytest

import src.approval_workflow as gate
import src.live_proposal as live

from src.approval import proposal_fingerprint


RUN_ID = "bcda71e2-4b8f-4830-9fea-875d3da34606"


@pytest.fixture
def isolated_live(tmp_path, monkeypatch):

    monkeypatch.setattr(
        gate, "DATABASE", tmp_path / "approvals.sqlite"
    )

    monkeypatch.setattr(
        gate, "EXPORT_DIR", tmp_path / "exports"
    )

    return gate


def approve_live(gate):

    proposal = live.build_live_review(RUN_ID)

    return gate.record_decision(
        proposal,
        "project_owner",
        "APPROVE",
        "Simulated integration test decision",
        proposal_fingerprint(proposal)
    )


def test_live_proposal_validation():

    proposal = live.load_live_proposal(RUN_ID)

    assert proposal["revenue_cents"] == 10000
    assert proposal["mode"] == "live_claude"
    assert proposal["reconciliation"]["verified"] is True


def test_live_dynamic_export(isolated_live):

    decision = approve_live(isolated_live)

    destination = isolated_live.export_report(decision)

    assert destination.exists()
    assert destination.name == f"{RUN_ID}.json"

    report = json.loads(destination.read_text())

    assert report["revenue_cents"] == 10000
    assert report["run_id"] == RUN_ID


def test_live_refusal(isolated_live):

    proposal = live.build_live_review(RUN_ID)

    decision = isolated_live.record_decision(
        proposal,
        "project_owner",
        "REFUSE",
        "Simulated refusal"
    )

    with pytest.raises(PermissionError):
        isolated_live.export_report(decision)


def test_live_deferral(isolated_live):

    proposal = live.build_live_review(RUN_ID)

    decision = isolated_live.record_decision(
        proposal,
        "project_owner",
        "DEFER",
        "Additional verification required"
    )

    with pytest.raises(PermissionError):
        isolated_live.export_report(decision)


def test_live_revocation(isolated_live):

    decision = approve_live(isolated_live)

    isolated_live.revoke_approval(
        decision,
        "project_owner",
        "Simulated revocation"
    )

    with pytest.raises(PermissionError):
        isolated_live.export_report(decision)


def test_live_single_use(isolated_live):

    decision = approve_live(isolated_live)

    destination = isolated_live.export_report(decision)

    destination.unlink()

    with pytest.raises(PermissionError):
        isolated_live.export_report(decision)


def test_live_modified_report(isolated_live):

    proposal = live.build_live_review(RUN_ID)

    original_fingerprint = proposal_fingerprint(proposal)

    proposal["report"]["revenue_cents"] = 99999

    with pytest.raises(ValueError):
        isolated_live.record_decision(
            proposal,
            "project_owner",
            "APPROVE",
            "Simulated changed report",
            original_fingerprint
        )


def test_unknown_run_refused():

    with pytest.raises(ValueError):

        live.load_live_proposal(
            "00000000-0000-0000-0000-000000000000"
        )


def test_invalid_run_identifier():

    with pytest.raises(ValueError):

        live.load_live_proposal("invalid-run")


def test_live_fingerprint_consistency():

    first = live.build_live_review(RUN_ID)
    second = live.build_live_review(RUN_ID)

    assert proposal_fingerprint(first) == (
        proposal_fingerprint(second)
    )
