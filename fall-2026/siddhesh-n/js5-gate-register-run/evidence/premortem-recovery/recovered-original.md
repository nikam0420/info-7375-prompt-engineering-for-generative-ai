# Premortem — Job-Search Agent 5

Date: December 13, 2026
Stage: Before gate implementation and supervised run

## 1. Failure I predict

A previously approved Data Engineer posting could
remain approved even after its experience requirement
changes from two years to seven years.

## 2. Why I think this could happen

Employers can update job descriptions without changing
the original posting ID. If the agent relies only on
the posting ID, it could overlook important changes.

As a graduate student searching for entry-level data
roles, reviewing positions that require significantly
more experience could waste time that I could spend
on more relevant opportunities.

## 3. How I will deliberately trigger it

I will create a controlled copy of a posting requiring
two years of experience and approve the original
proposal. I will then change the requirement to seven
years while keeping the posting ID and previous
approval unchanged.

This modification will be clearly labeled as a
synthetic controlled failure.

## 4. Independent check that should catch it

I will use a separate comparison script to compare
the original and modified posting fields directly.

The checker will not import the approval gate or
reuse its fingerprint function. I will also manually
inspect both versions to confirm the difference.

## 5. Expected system behavior

The gate should refuse the previous approval because
the proposal content has changed.

It should identify the fingerprint mismatch and
require a fresh human review.

No external action should occur.

## 6. How I will verify recovery

I will inspect the changed experience requirement,
confirm that the previous approval was invalidated,
and review the corrected proposal.

I will verify that the agent does not automatically
approve the recovered proposal and that a fresh
# Premortem — Job-Search Agent 5

Date: December 13, 2026
Stage: Before gate implementation and supervised run

## 1. Failure I predict

A previously approved Data Engineer posting could
remain approved even after its experience requirement
changes from two years to seven years.

## 2. Why I think this could happen

Employers can update job descriptions without changing
the original posting ID. If the agent relies only on
the posting ID, it could overlook important changes.

As a graduate student searching for entry-level data
roles, reviewing positions that require significantly
more experience could waste time that I could spend
on more relevant opportunities.

## 3. How I will deliberately trigger it

I will create a controlled copy of a posting requiring
two years of experience and approve the original
proposal. I will then change the requirement to seven
years while keeping the posting ID and previous
approval unchanged.

This modification will be clearly labeled as a
synthetic controlled failure.

## 4. Independent check that should catch it

I will use a separate comparison script to compare
the original and modified posting fields directly.

The checker will not import the approval gate or
reuse its fingerprint function. I will also manually
inspect both versions to confirm the difference.

## 5. Expected system behavior

The gate should refuse the previous approval because
the proposal content has changed.

It should identify the fingerprint mismatch and
require a fresh human review.

No external action should occur.

## 6. How I will verify recovery

I will inspect the changed experience requirement,
confirm that the previous approval was invalidated,
and review the corrected proposal.

I will verify that the agent does not automatically
approve the recovered proposal and that a fresh
decision is required.# Premortem — Job-Search Agent 5

Date: December 13, 2026
Stage: Before gate implementation and supervised run

## 1. Failure I predict

A previously approved Data Engineer posting could
remain approved even after its experience requirement
changes from two years to seven years.

## 2. Why I think this could happen

Employers can update job descriptions without changing
the original posting ID. If the agent relies only on
the posting ID, it could overlook important changes.

As a graduate student searching for entry-level data
roles, reviewing positions that require significantly
more experience could waste time that I could spend
on more relevant opportunities.

## 3. How I will deliberately trigger it

I will create a controlled copy of a posting requiring
two years of experience and approve the original
proposal. I will then change the requirement to seven
years while keeping the posting ID and previous
approval unchanged.

This modification will be clearly labeled as a
synthetic controlled failure.

## 4. Independent check that should catch it

I will use a separate comparison script to compare
the original and modified posting fields directly.

The checker will not import the approval gate or
reuse its fingerprint function. I will also manually
inspect both versions to confirm the difference.

## 5. Expected system behavior

The gate should refuse the previous approval because
the proposal content has changed.

It should identify the fingerprint mismatch and
require a fresh human review.

No external action should occur.

## 6. How I will verify recovery

I will inspect the changed experience requirement,
confirm that the previous approval was invalidated,
and review the corrected proposal.

I will verify that the agent does not automatically
approve the recovered proposal and that a fresh
decision is required.# Premortem — Job-Search Agent 5

Date: December 13, 2026
Stage: Before gate implementation and supervised run

## 1. Failure I predict

A previously approved Data Engineer posting could
remain approved even after its experience requirement
changes from two years to seven years.

## 2. Why I think this could happen

Employers can update job descriptions without changing
the original posting ID. If the agent relies only on
the posting ID, it could overlook important changes.

As a graduate student searching for entry-level data
roles, reviewing positions that require significantly
more experience could waste time that I could spend
on more relevant opportunities.

## 3. How I will deliberately trigger it

I will create a controlled copy of a posting requiring
two years of experience and approve the original
proposal. I will then change the requirement to seven
years while keeping the posting ID and previous
approval unchanged.

This modification will be clearly labeled as a
synthetic controlled failure.

## 4. Independent check that should catch it

I will use a separate comparison script to compare
the original and modified posting fields directly.

The checker will not import the approval gate or
reuse its fingerprint function. I will also manually
inspect both versions to confirm the difference.

## 5. Expected system behavior

The gate should refuse the previous approval because
the proposal content has changed.

It should identify the fingerprint mismatch and
require a fresh human review.

No external action should occur.

## 6. How I will verify recovery

I will inspect the changed experience requirement,
confirm that the previous approval was invalidated,
and review the corrected proposal.

I will verify that the agent does not automatically
approve the recovered proposal and that a fresh
decision is required.
