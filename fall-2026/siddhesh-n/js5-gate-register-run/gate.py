import json
import hashlib
from datetime import datetime, timezone, timedelta

ALLOWED_BOARDS = {"stripe", "airbnb"}
MAX_REVIEW = 5
VALIDITY_HOURS = 24
PURPOSE = "personal_job_review"

def fingerprint(proposal):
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


def create_proposal(jobs, now=None):
    now = now or datetime.now(timezone.utc)

    return {
        "candidate": "Morgan",
        "purpose": PURPOSE,
        "boards": sorted({
            job["company"] for job in jobs
        }),
        "created_at": now.isoformat(),
        "expires_at": (
            now + timedelta(hours=VALIDITY_HOURS)
        ).isoformat(),
        "jobs": jobs
    }


def result(decision, reason):
    return {
        "decision": decision,
        "reason": reason
    }


def validate_proposal(proposal, now=None):
    from scope_checks import validate_batch
    return validate_batch(proposal, now, PURPOSE, VALIDITY_HOURS, MAX_REVIEW, ALLOWED_BOARDS)


def record_decision(proposal, reviewer, decision, now=None):
    now = now or datetime.now(timezone.utc)

    if reviewer != "owner":
        return result("REFUSE", "Unauthorized reviewer")

    if decision == "REFUSE":
        return result("REFUSE", "Owner rejected proposal")

    if decision == "DEFER":
        return result("DEFER", "Owner postponed review")

    if decision == "ESCALATE":
        return result("ESCALATE", "Additional review required")

    if decision != "APPROVE":
        return result("DEFER", "Explicit approval required")

    check = validate_proposal(proposal, now)

    if check["decision"] != "READY":
        return check

    return {"simulation": check["simulation"], "scope": "synthetic rehearsal only", 
        "decision": "APPROVE",
        "reviewer": reviewer,
        "fingerprint": fingerprint(proposal),
        "approved_at": now.isoformat(),
        "expires_at": proposal["expires_at"],
        "purpose": PURPOSE
    }


def verify_approval(proposal, approval, now=None):
    now = now or datetime.now(timezone.utc)

    if not isinstance(approval, dict):
        return result("DEFER", "No approval record")

    if approval.get("decision") != "APPROVE":
        return result("REFUSE", "No valid approval")

    if approval.get("reviewer") != "owner":
        return result("REFUSE", "Unauthorized reviewer")

    if approval.get("purpose") != PURPOSE:
        return result("REFUSE", "Approval scope mismatch")

    if approval.get("fingerprint") != fingerprint(proposal):
        return result(
            "REFUSE",
            "Fingerprint mismatch: proposal changed"
        )

    check = validate_proposal(proposal, now)

    if check["decision"] != "READY":
        return check

    try:
        approved = datetime.fromisoformat(
            approval["approved_at"]
        )

        created = datetime.fromisoformat(
            proposal["created_at"]
        )

        if not created <= approved <= now:
            return result("REFUSE", "Invalid approval time")

        if approval["expires_at"] != proposal["expires_at"]:
            return result("REFUSE", "Expiry mismatch")

    except (KeyError, TypeError, ValueError):
        return result("REFUSE", "Invalid approval record")

    return result(
        "APPROVE",
        "Exact proposal approved for personal review only"
    )


def human_review(proposal):
    print(json.dumps(proposal, indent=2))
    print("\nFingerprint:", fingerprint(proposal))

    check = validate_proposal(proposal)

    if check["decision"] != "READY":
        return check

    choice = input(
        "\nAPPROVE / REFUSE / DEFER / ESCALATE: "
    ).strip().upper()

    if choice == "APPROVE":
        confirmation = input(
            "Enter the displayed fingerprint: "
        ).strip()

        if confirmation != fingerprint(proposal):
            return result(
                "REFUSE",
                "Fingerprint confirmation failed"
            )

    return record_decision(proposal, "owner", choice)
