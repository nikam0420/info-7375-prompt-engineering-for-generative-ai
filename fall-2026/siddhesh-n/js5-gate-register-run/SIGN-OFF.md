# Sign-off — Job-Search Agent 5

Student: Siddhesh Nikam
Course: INFO 7375
Date: December 13, 2026

## 1. Checked properties

| Property | Verification method |
|---|---|
| Valid approval | test_01_valid_approval |
| Fingerprint modification | test_02_fingerprint_change |
| Stale approval rejection | test_03_stale_approval_refused |
| Expired approval | test_04_expired_approval |
| Exact expiry boundary | test_05_exact_expiry_boundary |
| Unauthorized reviewer | test_06_unauthorized_reviewer |
| Explicit refusal | test_07_refusal |
| Deferral | test_08_deferral |
| Escalation | test_09_escalation |
| Attention budget | test_10_attention_budget |
| Closed posting | test_11_closed_posting |
| Missing evidence | test_12_missing_evidence |
| Unauthorized board | test_13_unauthorized_board |
| Duplicate posting | test_14_duplicate_posting |
| Eligibility conflict | test_15_eligibility_conflict |

Recorded result: 15 tests passed.

## 2. How verification was performed

The automated tests were drafted with ChatGPT assistance
and executed locally by the student.

The student interacted with the approval gate and
confirmed the original synthetic proposal fingerprint.

The experience modification was triggered through
an AI-assisted terminal command.

The original and modified JSON records were compared
using the terminal diff command.

A separate Python checker compared the changed fields
without importing the approval gate.

Claude Code conducted a static review of supplied
source code and selected evidence.

The worksheet judgments and supervised screening
explanations received ChatGPT assistance.

No claim is made that the automated tests were
independently authored by the student.

## 3. Clearance responsibilities

| Gate | Responsible party | Recorded outcome |
|---|---|---|
| Original synthetic proposal | Student operator | Approved |
| Modified proposal integrity | Approval gate | Refused |
| Independent field comparison | Separate checker | Change detected |
| Recovery | Student operator | Refused |
| Real posting screening | Student operator with AI assistance | Two refusals and one deferral |
| External communication | No clearance granted | No external action |

## 4. Not checked

1. Whether every collected job remains available
   after the recorded collection date.

2. Whether the same filtering rules perform accurately
   on unseen companies and future job postings.

3. Whether employer sponsorship requirements are
   compatible with an individual applicant.

4. Whether the local reviewer identity is authenticated
   against unauthorized users.

5. Whether the system detects every possible modification
   made by an employer between collection runs.

6. Whether approval records remain trustworthy against
   deliberate modification by someone with file access.

7. Whether the worksheet agreement generalizes to an
   independently labeled population.

## 5. Not claiming

This project does not demonstrate guaranteed job
eligibility, employment suitability, interview success,
complete classification accuracy or production readiness.

The synthetic experiment does not establish that every
real employer modification will be detected.

The recorded workload reduction does not demonstrate
an equivalent improvement in recommendation accuracy.

## 6. Supporting records

- [Automated tests](tests/test_gate.py)
- [Execution results](evidence/gate-tests.txt)
- [Controlled failure](evidence/controlled-failure/failure-result.json)
- [Independent check](evidence/controlled-failure/independent-check.json)
- [Recovery](evidence/controlled-failure/recovery.json)
- [Supervised review](evidence/supervised-review.json)
- [Evidence graph](packet/evidence.md)
- [Audit note](packet/audit-note.md)

## 7. Student disposition

## Final disposition

WITHHELD — unrestricted deployment.

I am comfortable using this agent for preliminary
job discovery and supervised investigation.

I am withholding approval for unrestricted deployment
because employer eligibility remains unverified,
the evaluation involved AI-assisted judgments,
and the approval mechanism assumes a trusted operator.

The controlled failure and automated tests provide
evidence for specific tested behaviors. They do not
establish complete real-world reliability.

I retain responsibility for reviewing individual
opportunities and making employment decisions.

This disposition was drafted with ChatGPT assistance.
Decision recorded: 2026-12-13 15:07:44 EST

Withheld by: Siddhesh Nikam
