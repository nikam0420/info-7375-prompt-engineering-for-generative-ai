import unittest
import hashlib
from copy import deepcopy
from datetime import datetime, timezone, timedelta

from gate import (
    create_proposal,
    fingerprint,
    record_decision,
    verify_approval,
    validate_proposal
)


class TestApprovalGate(unittest.TestCase):

    def setUp(self):

        self.now = datetime(
            2026, 12, 13, 12, 0,
            tzinfo=timezone.utc
        )

        self.job = {
            "id": "TEST-101",
            "company": "stripe",
            "title": "Data Engineer",
            "location": "Boston, United States",
            "url": "https://example.org/jobs/101",
            "experience": "2 years",
            "simulation": True,
            "evidence": "SQL and ETL experience required: 2 years",
            "collected_at": self.now.isoformat(),
            "description_sha256": hashlib.sha256(
                b"SQL and ETL experience required: 2 years"
            ).hexdigest(),
            "status": "open",
            "eligibility": "compatible"
        }

        self.proposal = create_proposal(
            [deepcopy(self.job)], self.now
        )

        self.approval = record_decision(
            self.proposal,
            "owner",
            "APPROVE",
            self.now
        )

    def test_01_valid_approval(self):
        result = verify_approval(
            self.proposal, self.approval, self.now
        )
        self.assertEqual(result["decision"], "APPROVE")

    def test_02_fingerprint_change(self):
        changed = deepcopy(self.proposal)
        changed["jobs"][0]["experience"] = "7 years"

        self.assertNotEqual(
            fingerprint(self.proposal),
            fingerprint(changed)
        )

    def test_03_stale_approval_refused(self):
        changed = deepcopy(self.proposal)
        changed["jobs"][0]["experience"] = "7 years"

        result = verify_approval(
            changed, self.approval, self.now
        )
        self.assertEqual(result["decision"], "REFUSE")
        self.assertIn("Fingerprint", result["reason"])

    def test_04_expired_approval(self):
        later = self.now + timedelta(hours=25)

        result = verify_approval(
            self.proposal, self.approval, later
        )
        self.assertEqual(result["decision"], "REFUSE")

    def test_05_exact_expiry_boundary(self):
        boundary = self.now + timedelta(hours=24)

        result = verify_approval(
            self.proposal, self.approval, boundary
        )
        self.assertEqual(result["decision"], "REFUSE")

    def test_06_unauthorized_reviewer(self):
        result = record_decision(
            self.proposal, "guest", "APPROVE", self.now
        )
        self.assertEqual(result["decision"], "REFUSE")

    def test_07_refusal(self):
        result = record_decision(
            self.proposal, "owner", "REFUSE", self.now
        )
        self.assertEqual(result["decision"], "REFUSE")

    def test_08_deferral(self):
        result = record_decision(
            self.proposal, "owner", "DEFER", self.now
        )
        self.assertEqual(result["decision"], "DEFER")

    def test_09_escalation(self):
        result = record_decision(
            self.proposal, "owner", "ESCALATE", self.now
        )
        self.assertEqual(result["decision"], "ESCALATE")

    def test_10_attention_budget(self):
        jobs = []

        for i in range(6):
            job = deepcopy(self.job)
            job["id"] = f"TEST-{i}"
            jobs.append(job)

        proposal = create_proposal(jobs, self.now)
        result = validate_proposal(proposal, self.now)

        self.assertEqual(result["decision"], "DEFER")
        self.assertIn("budget", result["reason"])

    def test_11_closed_posting(self):
        self.proposal["jobs"][0]["status"] = "closed"

        result = validate_proposal(
            self.proposal, self.now
        )
        self.assertEqual(result["decision"], "REFUSE")

    def test_12_missing_evidence(self):
        self.proposal["jobs"][0]["evidence"] = ""

        result = validate_proposal(
            self.proposal, self.now
        )
        self.assertEqual(result["decision"], "DEFER")

    def test_13_unauthorized_board(self):
        self.proposal["jobs"][0]["company"] = "unknown"

        result = validate_proposal(
            self.proposal, self.now
        )
        self.assertEqual(result["decision"], "REFUSE")

    def test_14_duplicate_posting(self):
        proposal = create_proposal(
            [deepcopy(self.job), deepcopy(self.job)],
            self.now
        )

        result = validate_proposal(proposal, self.now)
        self.assertEqual(result["decision"], "REFUSE")

    def test_15_eligibility_conflict(self):
        self.proposal["jobs"][0]["eligibility"] = "conflict"

        result = validate_proposal(
            self.proposal, self.now
        )
        self.assertEqual(result["decision"], "ESCALATE")


if __name__ == "__main__":
    unittest.main()
