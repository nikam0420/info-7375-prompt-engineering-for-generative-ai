"""
CheckedSQL monetary verification.

All monetary values must use integer cents.
Floating-point values and invalid inputs are rejected.
"""


def verify_revenue(expected_cents: int, actual_cents: int) -> bool:
    """Return True only when two valid monetary amounts match exactly."""

    if type(expected_cents) is not int:
        raise TypeError("Expected revenue must be integer cents.")

    if type(actual_cents) is not int:
        raise TypeError("Actual revenue must be integer cents.")

    return expected_cents == actual_cents
