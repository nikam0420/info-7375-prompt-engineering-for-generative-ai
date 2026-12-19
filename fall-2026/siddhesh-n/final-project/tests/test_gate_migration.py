"""Post-audit regression checks using temporary decision history."""
import sqlite3
import pytest
import src.approval_workflow as gate
from src.approval import proposal_fingerprint


def test_legacy_history_requires_new_review(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, "DATABASE", tmp_path / "old.sqlite")
    monkeypatch.setattr(gate, "EXPORT_DIR", tmp_path / "exports")
    db = sqlite3.connect(gate.DATABASE)
    db.execute("""CREATE TABLE decisions (
        decision_id TEXT PRIMARY KEY, run_id TEXT, fingerprint TEXT,
        reviewer TEXT, decision TEXT, reason TEXT, recorded_at TEXT,
        consumed INTEGER DEFAULT 0, revoked INTEGER DEFAULT 0)""")
    db.execute("""INSERT INTO decisions VALUES
        ('old','CF01','original','project_owner','APPROVE','prior review',?,0,0)""",
               (gate.utc_now().isoformat(),))
    db.commit()
    db.close()
    with pytest.raises(PermissionError):
        gate.export_report("old")
    db = gate.connect_db()
    try:
        row = db.execute("SELECT * FROM decisions WHERE decision_id='old'").fetchone()
        assert row["reason"] == "prior review"
        assert row["export_authorized"] == 0
        assert row["verification_status"] is None
        assert row["expires_at"] is None
    finally:
        db.close()
    assert gate.show_history()[-1]["event_type"] == "EXPORT_DENIED"
    assert not list(gate.EXPORT_DIR.glob("*.json"))


def test_new_decision_supersedes_old(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, "DATABASE", tmp_path / "new.sqlite")
    proposal = gate.build_proposal()
    first = gate.record_decision(proposal, "project_owner", "APPROVE",
                                 "test", proposal_fingerprint(proposal))
    gate.record_decision(proposal, "project_owner", "DEFER", "review needed")
    db = gate.connect_db()
    try:
        assert db.execute("SELECT export_authorized FROM decisions WHERE decision_id=?",
                          (first,)).fetchone()[0] == 0
    finally:
        db.close()


def test_fresh_executor_mismatch_denied(monkeypatch):
    from src import executor
    def inconsistent_result(sql):
        return dict(status="SUCCESS", executed=True,
                    columns=["order_id", "order_total_cents"], rows=[[101, 1]])
    monkeypatch.setattr(executor, "execute_checked_sql", inconsistent_result)
    with pytest.raises(ValueError, match="fresh results"):
        gate.build_proposal()
