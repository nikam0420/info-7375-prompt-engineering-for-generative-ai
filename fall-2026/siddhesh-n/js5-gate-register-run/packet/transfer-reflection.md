# 10 — Decision and Transfer Reflection

## Recommended decision: NARROW

The agent demonstrated useful capabilities in collecting
public job postings, identifying technical relevance and
detecting changes to previously approved proposals.

The recommended scope for future use is limited to job
discovery, preliminary filtering and supervised review.

## Evidence supporting the decision

The evaluation processed 910 public job postings from
Stripe and Airbnb.

The baseline retained 15 postings and skipped 895,
producing a 98.35% skip rate.

Additional filtering reduced the immediate review queue
from 15 postings to three, an 80% workload reduction.

The supervised review resulted in two refusals and
one deferral. No opportunity received final approval.

## Why unrestricted deployment is premature

The baseline retained jobs outside the intended
geographical and experience requirements.

Two technically relevant positions required at least
five years of experience. Technical keyword overlap
therefore proved insufficient to establish suitability.

The 20-posting review comparison produced 70% agreement.
However, the worksheet received AI assistance, and all
20 sampled postings had been rejected by the agent.

These limitations prevent strong conclusions about
overall accuracy or the quality of retained postings.

## Task suitable for greater delegation

Collecting public postings, identifying changes and
organizing technical requirements are appropriate
candidates for increased delegation.

These activities can be checked against source records,
timestamps and deterministic comparisons.

## Task requiring continued personal practice

Evaluating job responsibilities, experience requirements
and personal career fit should remain a human responsibility.

The operator should continue practicing how to distinguish
a technical keyword match from a genuinely suitable
employment opportunity.

## Conditions for expanding the system

Before expanding its responsibilities, the system
should undergo additional evaluation using:

- Independently labeled job postings.
- A separate held-out evaluation dataset.
- Real observations collected on different dates.
- Better experience requirement extraction.
- Stronger reviewer authentication.
- Verification of retained and rejected postings.
- A complete real-posting approval workflow.

## Resume and outreach boundaries

The agent must never submit applications, contact
employers or communicate on behalf of the candidate.

Every employment decision remains under human control.

## Supporting evidence

- [Final evaluation report](artifact.md)
- [Claim-to-evidence graph](evidence.md)
- [Audit note and Gap Account](audit-note.md)
- [Approval policy](../APPROVAL.md)
- [Supervised review](../evidence/supervised-review.json)
- [Refinement experiment](../evidence/refined-shortlist.json)
