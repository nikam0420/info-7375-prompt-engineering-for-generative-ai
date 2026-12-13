# AI-Use Register — Job-Search Agent 5

Date: December 13, 2026
System: Supervised Job-Search Agent
Candidate: Morgan (fictional)
Owner: Student operator

## 1. Purpose

The agent assists with identifying potentially relevant
job opportunities. It produces recommendations for
human review. The owner remains responsible for every
decision involving an employment opportunity.

## 2. Data Register

| Data source or file | Classification | Storage | Retention | Deletion |
|---|---|---|---|---|
| Public Greenhouse postings | Public | Local data/raw directory | 30 days | Delete local snapshots |
| Collection reports | Public-derived | evidence directory | Through grading | Remove after grading |
| Baseline evaluation | Public-derived | evidence directory | Through grading | Remove after grading |
| Fictional Morgan profile | Synthetic | Project files | Through grading | Remove project files |
| Controlled failure records | Synthetic with human decisions | evidence/controlled-failure | Through grading | Delete experiment records |
| Human review explanations | Personal unless anonymized | Local review sheet | Through grading | Delete local copy |
| Real resume | Personal | Outside repository | Owner controlled | Owner controlled |
| Application tracker | Personal | Outside repository | Owner controlled | Owner controlled |
| Credentials and transcripts | Personal | Outside repository | Only as necessary | Secure local deletion |

Retention periods are proposed operating rules.
Deletion is manual and has not been automated.

Git history and repository forks may retain previously
published information. Personal information must be
excluded before committing.

## 3. Ownership and Accountability

The student operator determines the permitted sources,
eligibility criteria, review budget and approval scope.

The operator is authorized to:

- Approve or refuse proposals.
- Pause execution using Ctrl+C.
- Investigate disagreements.
- Revoke reliance on an earlier decision.
- Require a new review after a posting changes.

A reviewer can request that the operator pause the
system when evidence is disputed.

The agent has no independent authority to act on behalf
of the candidate.

## 4. Permitted Data Sources

The network allow-list is restricted to these endpoints:

https://boards-api.greenhouse.io/v1/boards/stripe/jobs?content=true

https://boards-api.greenhouse.io/v1/boards/airbnb/jobs?content=true

Only public read requests are permitted.
Redirects are refused. Collection must comply with
each platform's applicable terms.

## 5. Prohibited Actions

The agent must never:

- Submit a job application.
- Send emails or LinkedIn messages.
- Log into an employer or recruitment platform.
- Access endpoints outside the allow-list.
- Store another person's personal information.
- Publish private resumes or application trackers.
- Infer protected characteristics from personal details.
- Treat missing information as confirmed eligibility.
- Automatically approve a modified proposal.

## 6. People and Consent

Morgan is a fictional candidate and cannot provide consent.

The operator controls the use of their own information.
No real applicant profile is required for this experiment.

Public availability of a job posting does not establish
consent to collect unrelated personal information.

Recruiter names, personal email addresses and phone
numbers must be excluded from published evidence.

Human reviewer feedback must be shared only with
appropriate permission.

## 7. Contestability

If someone disputes a recommendation, the operator
should identify the posting ID and disputed field.

The operator will pause the affected recommendation,
compare it with the original source, document the
disagreement and correct or remove unsupported data.

Any affected approval must be reconsidered before reuse.

## 8. Responsible Deferral

Consider a posting that states candidates must already
have work authorization but provides no clear information
about future sponsorship.

The agent should defer the eligibility decision because
the available evidence is insufficient.

The operator must examine the original requirements
and obtain appropriate clarification independently.

The agent must never contact an employer automatically.

## 9. Security and Limitations

SHA-256 fingerprints help detect proposal changes.

The current implementation assumes a trusted local
operator. It does not provide authenticated user identity,
cryptographically signed approvals or centralized access
control.

A fingerprint cannot establish that a job posting is
accurate, current or suitable for the candidate.

## 10. Incident Response

If unexpected personal information, incorrect evidence
or a changed proposal is discovered:

1. Pause the affected operation.
2. Prevent further reliance on the recommendation.
3. Isolate the affected record.
4. Compare the record against its source.
5. Correct or remove unsupported information.
6. Require a fresh human review.
7. Record the outcome without exposing private data.
