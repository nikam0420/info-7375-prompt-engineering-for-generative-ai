"""Interactive human review of a verified live agent run."""

import json
import sys

from src.live_proposal import build_live_review
from src.approval import proposal_fingerprint
from src.approval_workflow import record_decision


def main():

    if len(sys.argv) != 2:
        raise SystemExit(
            "Usage: python3 -m scripts.review_live_agent RUN_ID"
        )

    run_id = sys.argv[1]

    proposal = build_live_review(run_id)

    fingerprint = proposal_fingerprint(proposal)

    print("=" * 60)
    print("CHECKEDSQL — LIVE HUMAN APPROVAL")
    print("=" * 60)

    print("\nExact proposal presented for review:\n")

    print(json.dumps(proposal, indent=2))

    print("\n===== APPROVAL CONDITIONS =====")
    print("Approval duration: 15 minutes")
    print("Maximum authorized exports: 1")
    print("Destination:", proposal["export_destination"])
    print("No automatic export")

    print("\nReview fingerprint:")
    print(fingerprint)

    reviewer = input("\nReviewer role: ").strip()

    decision = input(
        "APPROVE / REFUSE / DEFER / STOP: "
    ).strip().upper()

    reason = input(
        "Enter your review reason: "
    ).strip()

    confirmation = ""

    if decision == "APPROVE":

        confirmation = input(
            "Enter exact review fingerprint: "
        ).strip()

    decision_id = record_decision(
        proposal,
        reviewer,
        decision,
        reason,
        confirmation
    )

    print("\n===== RECORDED DECISION =====")

    print("Run ID:", run_id)
    print("Decision:", decision)
    print("Decision ID:", decision_id)
    print("Report exported: NO")


if __name__ == "__main__":

    try:
        main()

    except (ValueError, PermissionError, OSError, KeyError) as error:

        print("BLOCKED:", error)
        raise SystemExit(1)
