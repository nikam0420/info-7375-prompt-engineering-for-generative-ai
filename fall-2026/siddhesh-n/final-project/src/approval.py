"""CheckedSQL approval fingerprint and validity rules."""

import hashlib
import hmac
import json
import math
import re


APPROVAL_LIFETIME_SECONDS = 900


def proposal_fingerprint(proposal):
    """Generate a deterministic SHA-256 proposal fingerprint."""

    if not isinstance(proposal, dict) or not proposal:
        raise ValueError("A nonempty proposal is required.")

    canonical = json.dumps(
        proposal,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False
    )

    return hashlib.sha256(
        canonical.encode("utf-8")
    ).hexdigest()


def valid_fingerprint(value):
    """Require a lowercase SHA-256 hexadecimal representation."""

    return (
        isinstance(value, str)
        and re.fullmatch(r"[0-9a-f]{64}", value) is not None
    )


def approval_is_valid(
    approved_fingerprint,
    current_fingerprint,
    age_seconds,
    consumed,
    revoked=False
):
    """Check approval validity before authorizing further processing."""

    if not valid_fingerprint(approved_fingerprint):
        return False

    if not valid_fingerprint(current_fingerprint):
        return False

    if not hmac.compare_digest(
        approved_fingerprint,
        current_fingerprint
    ):
        return False

    if type(age_seconds) not in (int, float):
        return False

    if isinstance(age_seconds, float) and not math.isfinite(age_seconds):
        return False

    if age_seconds < 0:
        return False

    if age_seconds >= APPROVAL_LIFETIME_SECONDS:
        return False

    if consumed is not False:
        return False

    if revoked is not False:
        return False

    return True
