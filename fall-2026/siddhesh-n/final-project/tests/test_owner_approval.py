from src.approval import approval_is_valid


def test_valid_approval():
    assert approval_is_valid("a"*64, "a"*64, 60, False) is True




def test_changed_report():
    assert approval_is_valid("a"*64, "b"*64, 60, False) is False


def test_expired_approval():
    assert approval_is_valid("a"*64, "a"*64, 900, False) is False


def test_reused_approval():
    assert approval_is_valid("a"*64, "a"*64, 60, True) is False


def test_future_approval_rejected():
    assert approval_is_valid(
        approved_fingerprint="a"*64,
        current_fingerprint="a"*64,
        age_seconds=-10,
        consumed=False
    ) is False
