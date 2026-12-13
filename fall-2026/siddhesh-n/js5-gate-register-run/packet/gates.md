# 05 — Approval Gates

## Gate 1 — Source authorization

Only configured public Greenhouse endpoints are
permitted by the collection scripts.

Redirect refusal limits unintended navigation.

## Gate 2 — Evidence completeness

A proposal requires posting identifiers, title,
employer, location, source URL, experience information,
supporting evidence, collection time and description hash.

Incomplete evidence results in deferral.

The presence of a field alone does not establish that
its contents are accurate.

## Gate 3 — Attention budget

A maximum of five postings is permitted per proposal.

An oversized proposal is deferred. The operator must
prepare smaller batches for separate review.

Automatic batch splitting is not implemented.

## Gate 4 — Human approval

The owner reviews the proposal and confirms the exact
SHA-256 fingerprint.

An unrecognized response cannot produce approval.

Incorrect fingerprint confirmation results in refusal.

## Gate 5 — Proposal integrity

Canonical JSON serialization produces a consistent
representation of the proposal.

SHA-256 binds the recorded approval to that representation.

Changing a job requirement changes the fingerprint,
even when the posting identifier remains unchanged.

## Gate 6 — Expiry

The proposal remains valid for 24 hours from creation.

At the expiry boundary, the approval is refused.

A fresh proposal requires a new review.

## Gate 7 — Recovery

The stale approval is checked against the modified
proposal. A separate script compares the original
and modified fields.

The recovery script requires an explicit human
disposition and a written explanation.

## Remaining limitations

The gate relies on supplied eligibility and posting
status fields. It does not independently establish
whether an employer is currently hiring.

The local operator identity is assumed.

Fingerprint verification cannot prevent an authorized
file editor from fabricating a new approval record.

## Supporting documents

- [Gate implementation](../gate.py)
- [Automated tests](../tests/test_gate.py)
- [Test execution record](../evidence/gate-tests.txt)
- [Controlled failure prediction](premortem.md)
- [Evidence graph](evidence.md)
