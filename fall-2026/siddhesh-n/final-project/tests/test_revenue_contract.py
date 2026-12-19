"""
CheckedSQL pre-implementation acceptance tests.

Expected outcomes established before implementation.
Test structure assisted by ChatGPT.
Synthetic monetary examples expressed in integer cents.
"""

from src.verifier import verify_revenue


def test_correct_revenue():
    assert verify_revenue(40000, 40000) is True


def test_one_cent_difference():
    assert verify_revenue(40000, 40001) is False


def test_duplicate_join():
    assert verify_revenue(40000, 70000) is False


def test_distinct_error():
    assert verify_revenue(40000, 30000) is False
