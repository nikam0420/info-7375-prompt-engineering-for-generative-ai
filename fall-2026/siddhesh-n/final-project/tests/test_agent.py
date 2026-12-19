"""CheckedSQL agent behavior tests using simulated model responses."""

import json
import subprocess

import src.agent as agent


GOOD_SQL = (
    "SELECT order_id, order_total_cents "
    "FROM orders WHERE status = 'completed' "
    "ORDER BY order_id"
)

BAD_JOIN_SQL = (
    "SELECT o.order_id, o.order_total_cents "
    "FROM orders o JOIN order_items i "
    "ON o.order_id = i.order_id "
    "WHERE o.status = 'completed'"
)


def query_response(sql):
    return json.dumps({
        "action": "QUERY",
        "sql": sql,
        "explanation": "Synthetic model response"
    })


def good_model(prompt, timeout):
    return query_response(GOOD_SQL)


def bad_model(prompt, timeout):
    return query_response(BAD_JOIN_SQL)


def test_successful_agent_run(tmp_path):

    result = agent.run_agent(
        model_call=good_model,
        output_root=tmp_path
    )

    assert result["status"] == "HUMAN_REVIEW"
    assert result["attempt_count"] == 1
    assert result["proposal"]["revenue_cents"] == 10000
    assert result["approved"] is False
    assert result["export_performed"] is False


def test_automatic_recovery(tmp_path):

    calls = []

    def recovering_model(prompt, timeout):

        calls.append(prompt)

        if len(calls) == 1:
            return query_response(BAD_JOIN_SQL)

        assert "Financial reconciliation failed" in prompt

        return query_response(GOOD_SQL)

    result = agent.run_agent(
        model_call=recovering_model,
        output_root=tmp_path
    )

    assert result["status"] == "HUMAN_REVIEW"
    assert result["attempt_count"] == 2

    assert result["attempts"][0]["verification_passed"] is False
    assert result["attempts"][1]["verification_passed"] is True

    assert result["proposal"]["revenue_cents"] == 10000
    assert result["approved"] is False


def test_attempt_budget_exhausted(tmp_path):

    result = agent.run_agent(
        model_call=bad_model,
        output_root=tmp_path
    )

    assert result["status"] == "STOP"
    assert result["attempt_count"] == 3
    assert "Maximum attempt" in result["stop_reason"]
    assert result["export_performed"] is False


def test_prohibited_sql_blocked(tmp_path):

    def prohibited_model(prompt, timeout):
        return query_response("DELETE FROM orders")

    result = agent.run_agent(
        model_call=prohibited_model,
        output_root=tmp_path
    )

    assert result["status"] == "BLOCK"
    assert result["attempt_count"] == 1
    assert result["attempts"][0]["permission"] == "BLOCK"
    assert "execution" not in result["attempts"][0]


def test_unsupported_question_deferred(tmp_path):

    def unexpected_call(prompt, timeout):
        raise AssertionError("Model should not be called.")

    result = agent.run_agent(
        question="What is our profit?",
        model_call=unexpected_call,
        output_root=tmp_path
    )

    assert result["status"] == "DEFER"
    assert result["attempt_count"] == 0


def test_model_requests_clarification(tmp_path):

    def defer_model(prompt, timeout):

        return json.dumps({
            "action": "DEFER",
            "sql": None,
            "explanation": "Clarification required"
        })

    result = agent.run_agent(
        model_call=defer_model,
        output_root=tmp_path
    )

    assert result["status"] == "DEFER"
    assert result["attempt_count"] == 1


def test_invalid_model_response(tmp_path):

    def invalid_model(prompt, timeout):
        return "This is not valid JSON"

    result = agent.run_agent(
        model_call=invalid_model,
        output_root=tmp_path
    )

    assert result["status"] == "STOP"
    assert result["approved"] is False


def test_model_timeout(tmp_path):

    def timeout_model(prompt, timeout):
        raise subprocess.TimeoutExpired("claude", timeout)

    result = agent.run_agent(
        model_call=timeout_model,
        output_root=tmp_path
    )

    assert result["status"] == "STOP"
    assert "time budget" in result["stop_reason"]


def test_persistent_agent_memory(tmp_path):

    result = agent.run_agent(
        model_call=good_model,
        output_root=tmp_path
    )

    path = tmp_path / result["run_id"] / "state.json"

    assert path.exists()

    saved = json.loads(path.read_text())

    assert saved["run_id"] == result["run_id"]
    assert saved["status"] == "HUMAN_REVIEW"
    assert len(saved["attempts"]) == 1
    assert saved["attempts"][0]["stage"] == "VERIFIED"


def test_proposal_fingerprint(tmp_path):

    result = agent.run_agent(
        model_call=good_model,
        output_root=tmp_path
    )

    fingerprint = result["proposal_fingerprint"]

    assert len(fingerprint) == 64

    assert fingerprint == agent.proposal_fingerprint(
        result["proposal"]
    )


def test_wrong_output_shape_recovery(tmp_path):

    calls = []

    def model(prompt, timeout):

        calls.append(prompt)

        if len(calls) == 1:
            return query_response(
                "SELECT COUNT(*) FROM orders"
            )

        assert "Incorrect result columns" in prompt

        return query_response(GOOD_SQL)

    result = agent.run_agent(
        model_call=model,
        output_root=tmp_path
    )

    assert result["status"] == "HUMAN_REVIEW"
    assert result["attempt_count"] == 2


def test_no_automatic_export(tmp_path):

    result = agent.run_agent(
        model_call=good_model,
        output_root=tmp_path
    )

    assert result["approved"] is False
    assert result["export_performed"] is False
    assert result["status"] == "HUMAN_REVIEW"

    assert not (
        tmp_path / result["run_id"] / "report.json"
    ).exists()
