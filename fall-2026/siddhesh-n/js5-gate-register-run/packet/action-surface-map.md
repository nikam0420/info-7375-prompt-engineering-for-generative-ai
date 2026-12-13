# 03 — Action Surface Map

## Permitted operations

| Action | Authority | Safeguard |
|---|---|---|
| Read public postings | Agent | Fixed allow-list |
| Store selected metadata | Agent | Local storage |
| Calculate relevance scores | Agent | Deterministic scoring |
| Generate recommendations | Agent | Human review required |
| Approve a proposal | Owner | Fingerprint confirmation |
| Refuse a proposal | Owner or gate | Recorded reason |
| Defer a proposal | Owner or gate | Missing evidence |
| Escalate uncertainty | Owner or gate | Human judgment |
| Review recovery | Owner | Explicit decision |

## Prohibited operations

- Submitting applications.
- Sending emails or messages.
- Logging into recruitment platforms.
- Collecting outside approved endpoints.
- Automatically approving modified proposals.
- Treating missing eligibility evidence as confirmation.

## Failure boundaries

A network request failure must remain visible as an
unsuccessful collection attempt.

A changed posting must invalidate its old approval.

An unrecognized approval response is deferred.
An incorrect fingerprint confirmation is refused.

## Residual risk

The operator controls the local terminal and project
files. A person with write access could alter records.
The current system does not provide tamper-proof
storage or authenticated reviewer identities.

## Supporting documents

- [Approval policy](../APPROVAL.md)
- [Gate implementation](../gate.py)
- [Governance register](../REGISTER.md)
- [Gate explanation](gates.md)
