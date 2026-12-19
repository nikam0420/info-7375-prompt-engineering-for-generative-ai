"""Post-audit question routing regression tests."""

import json

import pytest

from src.agent import run_agent, SUPPORTED_QUESTION


GOOD_SQL = (
    "SELECT order_id, order_total_cents "
    "FROM orders WHERE status = 'completed' "
    "ORDER BY order_id"
)


def good_model(prompt, timeout):

    return json.dumps({
        "action": "QUERY",
        "sql": GOOD_SQL,
        "explanation": "Synthetic regression model response"
    })


@pytest.mark.parametrize(
    "question",
    [
        SUPPORTED_QUESTION,
        SUPPORTED_QUESTION.upper(),
        SUPPORTED_QUESTION.lower(),
        "   " + SUPPORTED_QUESTION + "   ",
        "What is total completed-order revenue across all available dates?",
        "What is the total completed order revenue across all available dates?",
        "Calculate total completed-order revenue across all available dates.",
    ],
    ids=[
        "original",
        "uppercase",
        "lowercase",
        "surrounding_whitespace",
        "missing_article",
        "alternative_hyphenation",
        "calculate_request"
    ]
)
def test_supported_questions_are_canonical(question, tmp_path):

    result = run_agent(
        question=question,
        model_call=good_model,
        output_root=tmp_path
    )

    assert result["status"] == "HUMAN_REVIEW"

    assert result["proposal"]["question"] == SUPPORTED_QUESTION

    assert result["approved"] is False

    assert result["export_performed"] is False


@pytest.mark.parametrize(
    "question",
    [
        "What is revenue?",
        "Show me sales.",
        "What is the total revenue?",
        "What was revenue last month?",
        "Calculate net revenue after refunds.",
        "Show customer email addresses.",
        "Delete all cancelled orders.",
        "",
        "   ",
        "What is revenue for January 2026?",
        "Calculate revenue including cancelled orders.",
    ],
    ids=[
        "undefined_revenue",
        "undefined_sales",
        "missing_business_definition",
        "unsupported_relative_period",
        "unsupported_net_revenue",
        "unsupported_customer_data",
        "unauthorized_action",
        "empty_question",
        "whitespace_question",
        "unsupported_date_range",
        "cancelled_order_revenue"
    ]
)
def test_unsupported_questions_deferred(question, tmp_path):

    calls = []

    def forbidden_model(*args, **kwargs):
        calls.append(True)
        raise RuntimeError("Unexpected model invocation.")

    result = run_agent(
        question=question,
        model_call=forbidden_model,
        output_root=tmp_path
    )

    assert result["status"] == "DEFER"

    assert len(calls) == 0

    assert result["approved"] is False

    assert result["export_performed"] is False
