"""Explicit supported question policy for CheckedSQL."""

import re


def normalize_text(text):

    if not isinstance(text, str):
        return ""

    text = text.strip().casefold()

    text = re.sub(r"\s+", " ", text)

    return text


def resolve_question(question, canonical_question):

    normalized = normalize_text(question)

    if not normalized:
        return {
            "decision": "DEFER",
            "reason_code": "EMPTY_QUESTION",
            "canonical_question": None
        }

    approved_questions = {
        normalize_text(canonical_question),

        normalize_text(
            "What is total completed-order revenue "
            "across all available dates?"
        ),

        normalize_text(
            "What is the total completed order revenue "
            "across all available dates?"
        ),

        normalize_text(
            "Calculate total completed-order revenue "
            "across all available dates."
        )
    }

    if normalized in approved_questions:

        return {
            "decision": "ALLOW",
            "reason_code": "SUPPORTED_REVENUE_QUESTION",
            "canonical_question": canonical_question
        }

    return {
        "decision": "DEFER",
        "reason_code": "OUTSIDE_SUPPORTED_QUESTION_SET",
        "canonical_question": None
    }
