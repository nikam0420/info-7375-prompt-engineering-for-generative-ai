# 01 — Project Brief

## Problem

Job-search automation can reduce repetitive work,
but a recommendation can become outdated when an
employer changes a posting after it has been reviewed.

A posting may retain its identifier even when its
experience requirements or responsibilities change.

## Objective

Build a supervised job-search agent that produces
reviewable recommendations, detects changed proposals
and preserves evidence supporting its decisions.

## Intended user

Morgan is a fictional early-career candidate interested
in data engineering and analytics opportunities.

## Scope

The system is designed to collect public postings from
Stripe and Airbnb through allow-listed Greenhouse
endpoints.

The agent may collect, evaluate and propose opportunities
for human investigation. Employment decisions remain
with the operator.

## Success criteria

- Bind approval to an exact proposal fingerprint.
- Reject attempted reuse of changed proposals.
- Enforce a maximum review batch of five postings.
- Require renewed approval after expiry.
- Report whether at least half of evaluated jobs were skipped.
- Distinguish observed results from synthetic experiments.
- Preserve unresolved limitations.

## Supporting documents

- [Data boundary](data-boundary.md)
- [Action surface](action-surface-map.md)
- [Execution plan](plan.md)
- [Evidence graph](evidence.md)
