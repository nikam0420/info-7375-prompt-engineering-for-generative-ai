# 02 — Data Boundary

## Public data

Public job titles, posting identifiers, employer names,
locations, job descriptions and source URLs are used
for evaluating employment opportunities.

The collector processes description content in memory
and stores selected metadata and description hashes.

Public availability does not authorize unrestricted
collection or publication of personal information.

## Synthetic data

Morgan is fictional.

The controlled failure uses TEST-101, a fictional Data
Engineer posting whose experience requirement changes
from two years to seven years.

Synthetic records are separated from public-board
evaluation results.

## Personal data

Real resumes, private application trackers, credentials,
contacts and conversation transcripts are excluded from
the public submission.

Human review explanations require a privacy check before
publication.

## Storage and retention

Local collection snapshots are excluded from Git through
the data/raw ignore rule.

Published evidence should contain only reviewed,
necessary information.

The retention schedule is defined in the governance
register. Deletion remains a manual responsibility.

## Limitation

The implementation does not provide automated detection
of every possible personal identifier in public metadata.
Manual inspection is required before publication.

## Supporting documents

- [Governance register](../REGISTER.md)
- [Collection implementation](../collect.py)
- [Project brief](brief.md)
- [Action surface](action-surface-map.md)
