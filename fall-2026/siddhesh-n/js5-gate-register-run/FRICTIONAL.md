# Frictional Log — Job-Search Agent 5

Development date: December 13, 2026
Branch: siddhesh-n-js5
Language: Python 3.12.2
Git version: 2.46.0
Claude Code version: 2.1.308

## Authorship and assistance

ChatGPT assisted with implementation, debugging,
documentation, screening suggestions and organizing
this factual development record.

Claude Code provided a separate static review.

The incidents below are based on observed development
events and execution records. Personal reflections
are distinguished from AI-assisted documentation.

## Incident 1 — Premortem file recovery

During editing, nano terminated unexpectedly with
a trace trap. A subsequent attempt to append the
timestamp failed because the terminal was in the
home directory.

An additional file with an incorrect filename also
appeared in the packet directory.

The working directory and saved files had to be
inspected before continuing development.

Evidence: Git commit ad70271c records the approval
policy and prediction before gate implementation.

## Incident 2 — Invalid approval input

During the controlled experiment, the complete menu
of available choices was entered instead of one decision.

The gate returned DEFER because the response was
not recognized as explicit approval.

This demonstrated the behavior of the default
decision path under invalid input.

Evidence:
[Gate implementation](gate.py)

## Incident 3 — Fingerprint confirmation failure

Multiple approval attempts failed because the entered
confirmation did not match the generated fingerprint.

One attempt used APPROVE as the fingerprint.
Another attempt included an abbreviated example.

The gate refused these attempts. A subsequent attempt
using the complete current fingerprint succeeded.

This exposed a usability cost associated with manual
fingerprint confirmation.

Evidence:
[Controlled failure records](evidence/controlled-failure/failure-result.json)

## Incident 4 — Deliberately changed posting

A synthetic posting originally requiring two years
of experience was modified to require seven years.

The posting identifier remained unchanged.

The previous approval was rejected because the
proposal fingerprint changed. A separate field
comparison identified the modified experience,
description and description hash.

The recovery decision was REFUSE.

Evidence:
- [Independent check](evidence/controlled-failure/independent-check.json)
- [Failure result](evidence/controlled-failure/failure-result.json)
- [Recovery](evidence/controlled-failure/recovery.json)

Development commit: 4399290b.

## Incident 5 — Spreadsheet export problem

The edited review worksheet was saved as an Apple
Numbers spreadsheet while the comparison program
continued reading the original CSV.

The initial verification reported zero completed
reviews out of 20.

The Numbers file was subsequently converted to CSV
with ChatGPT assistance. The comparison then recorded
20 completed review entries.

The screening judgments received AI assistance and
cannot establish independent human ground truth.

Evidence:
[Review comparison](evidence/human_comparison.json)

## Incident 6 — Excessive baseline filtering

The original scoring implementation retained only
15 out of 910 postings.

A 98.35 percent skip rate satisfied the numerical
threshold but raised concerns about missed opportunities.

The review comparison recorded 14 agreements and
six disagreements. Two agent rejections were marked
KEEP in the AI-assisted worksheet.

No independent conclusion about recall was established.

Evidence:
[Evaluation report](packet/artifact.md)

## Incident 7 — Refinement and real suitability

The second-stage rules reduced the immediate queue
from 15 postings to three.

The remaining positions still required substantial
professional experience.

The supervised screening recorded two refusals
and one deferral.

The rules were developed after inspecting baseline
results. Their performance on unseen postings
remains unverified.

Evidence:
- [Refinement](evidence/refined-shortlist.json)
- [Supervised review](evidence/supervised-review.json)

## Incident 8 — Claude authentication failure

The first reviewer invocation failed because the
OAuth session had expired.

The operator authenticated again and restarted the
review. The subsequent response explicitly stated
that the reviewer inspected the supplied material
without executing the implementation.

The original response was retained locally.

Evidence:
[Reviewer prompt](evidence/audit/reviewer-prompt.md)

## Development checkpoints

| Commit | Contribution |
|---|---|
| ad70271c | Approval policy and failure prediction |
| e10fa230 | Gate implementation and synthetic tests |
| 4399290b | Controlled failure and recovery |
| 0fa9ac90 | Governance register |
| 2f8eebb7 | Predictions before Claude review |

## Remaining uncertainties

- Accuracy on unseen job boards.
- False rejection rates across the complete intake.
- Independent human evaluation without AI assistance.
- Authenticated reviewer identity.
- Longitudinal changes across multiple real collection days.
- Reliable interpretation of employer authorization policies.
