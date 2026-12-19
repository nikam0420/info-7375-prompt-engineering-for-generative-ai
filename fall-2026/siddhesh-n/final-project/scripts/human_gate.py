"""Interactive CheckedSQL human approval gate."""

import json

from src.approval import proposal_fingerprint

from src.approval_workflow import (
    build_proposal,
    record_decision,
    revoke_approval,
    export_report,
    show_history
)


def main():

    print("\n===== CHECKEDSQL HUMAN APPROVAL GATE =====")
    print("1. Review proposal")
    print("2. Export approved report")
    print("3. Revoke approval")
    print("4. View decision history")
    print("5. Exit")

    choice = input("\nSelect option: ").strip()

    if choice == "1":

        proposal = build_proposal()
        fingerprint = proposal_fingerprint(proposal)

        print("\n===== EXACT PROPOSAL =====")
        print(json.dumps(proposal, indent=2))

        print("\nProposal fingerprint:")
        print(fingerprint)

        print("\nApproval validity: 15 minutes")
        print("Export: One local report only")

        reviewer = input("\nReviewer role: ").strip()

        decision = input(
            "APPROVE / REFUSE / DEFER / STOP: "
        ).strip().upper()

        reason = input("Your decision reason: ").strip()

        confirmation = ""

        if decision == "APPROVE":
            confirmation = input(
                "Enter exact fingerprint: "
            ).strip()

        decision_id = record_decision(
            proposal,
            reviewer,
            decision,
            reason,
            confirmation
        )

        print("\nDecision recorded:", decision)
        print("Decision ID:", decision_id)
        print("Report exported: NO")

    elif choice == "2":

        decision_id = input("Decision ID: ").strip()

        destination = export_report(decision_id)

        print("Approved report exported:", destination.name)

    elif choice == "3":

        decision_id = input("Decision ID: ").strip()
        reviewer = input("Reviewer role: ").strip()
        reason = input("Revocation reason: ").strip()

        revoke_approval(decision_id, reviewer, reason)

        print("Approval revoked successfully.")

    elif choice == "4":

        print(json.dumps(show_history(), indent=2))

    elif choice == "5":

        print("Exiting without action.")

    else:
        raise ValueError("Invalid menu selection.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, PermissionError, OSError) as error:
        print("BLOCKED:", error)
        raise SystemExit(1)
