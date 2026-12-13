# Sources and Attribution — Job-Search Agent 5

Course: INFO 7375 — Prompt Engineering for Generative AI
Institution: Northeastern University
Author: Siddhesh Nikam
Date: December 13, 2026

## 1. Course materials

The assignment requirements were based on Job-Search
Agent 5, covering Chapters 13–15.

- Chapter 13: Evaluation and human approval gates.
- Chapter 14: Governance and ethics.
- Chapter 15: Supervised capstone and evidence packet.

Course repository:
https://github.com/nikbearbrown/info-7375-prompt-engineering-for-generative-ai

AI policy:
https://github.com/nikbearbrown/info-7375-prompt-engineering-for-generative-ai/blob/main/prerequisites/ai-policy.md

Frictional requirements:
https://github.com/nikbearbrown/info-7375-prompt-engineering-for-generative-ai/blob/main/prerequisites/frictional.md

GitHub submission requirements:
https://github.com/nikbearbrown/info-7375-prompt-engineering-for-generative-ai/blob/main/prerequisites/github-submission.md

## 2. Previous assignments

### Job-Search Agent 1

Provided the original design principles for public
job-board collection, restricted data access,
sampling and reproducible evaluation.

### Job-Search Agent 2

Provided the design background for bounded collection,
tool interaction and detection of changing job postings.

### Job-Search Agent 3

Provided the previous relevance scoring methodology,
keyword evidence and evaluation approach.

### Job-Search Agent 4

The existing Python scoring implementation was reused
as the JS5 baseline.

Previous JS4 commit:
3a9e4644905de99178288da51554aa48bca38966

JS5 extends the earlier scoring workflow with approval
fingerprints, expiry checks, governance documentation,
supervised screening and controlled failure recovery.

[Reused scoring implementation](score.py)

## 3. Public data sources

### Stripe

https://boards-api.greenhouse.io/v1/boards/stripe/jobs?content=true

Observed collection: 731 postings.

### Airbnb

https://boards-api.greenhouse.io/v1/boards/airbnb/jobs?content=true

Observed collection: 179 postings.

Collection date: December 13, 2026.

The evaluation used 910 collected job postings.

The recorded counts apply to the collection snapshot
and do not establish current availability.

[Collection record](evidence/collection-20261213T174910010399Z.json)

## 4. OpenAI ChatGPT assistance

ChatGPT contributed to:

- Assignment interpretation and planning.
- Drafting the approval policy and premortem.
- Python implementation and debugging.
- Approval gate design and automated test cases.
- Collection and evaluation scripts.
- Controlled failure implementation.
- Statistical comparison and Wilson interval calculation.
- Spreadsheet conversion.
- Suggested screening judgments and explanations.
- Refinement rules and supervised review guidance.
- Documentation and evidence graph generation.
- Suggested reviewer predictions and reflection drafts.
- Organization of the Frictional development record.

ChatGPT-assisted screening decisions are not represented
as independently established human ground truth.

The student executed the local commands, interacted
with the approval gate, inspected terminal outputs
and operated the supervised review workflow.

## 5. Claude Code assistance

Tool: Claude Code
Version: 2.1.308
Review date: December 13, 2026

Claude Code was used as a separate static reviewer.

The reviewer examined supplied implementation files,
documentation and selected evidence records.

Claude explicitly stated that it did not execute the
programs or independently open the repository files.

The original response was retained locally in accordance
with the privacy boundary.

[Review prompt](evidence/audit/reviewer-prompt.md)

[Audit note](packet/audit-note.md)

## 6. Software and toolchain

- Python 3.12.2
- Git 2.46.0
- Claude Code 2.1.308
- macOS Terminal
- Apple Numbers
- Python standard library

Relevant Python modules include hashlib, json, pathlib,
datetime, urllib, unittest, csv, random, re and math.

## 7. Synthetic data

Morgan is a fictional candidate.

The controlled failure uses fictional posting TEST-101.
Its experience requirement was deliberately changed
from two years to seven years.

Synthetic tests are reported separately from public
job-board evaluation results.

## 8. Excluded materials

The implementation does not require Madison or the
Reallocation Engine at runtime.

Real resumes, application trackers, credentials,
private transcripts and unrelated personal records
are outside the intended submission boundary.
