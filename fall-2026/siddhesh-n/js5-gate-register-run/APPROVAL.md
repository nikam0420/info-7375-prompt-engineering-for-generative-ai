# Approval Policy — Job-Search Agent 5

## 1. Purpose

The agent produces a shortlist for human review.
Approval permits further personal investigation of a job
posting only. The agent cannot apply or communicate
with employers.

## 2. Proposal Scope

- Fictional candidate: Morgan
- Target roles: Data Analyst, Data Engineer,
  Analytics Engineer and Business Intelligence Analyst
- Location: United States
- Experience: Entry-level and early-career positions
- Sources: Public Greenhouse job boards for Stripe
  and Airbnb
- Approval validity: 24 hours
- Maximum review batch: 5 postings

Each proposal must include the posting ID, employer,
title, location, source URL, experience requirements,
supporting evidence and collection timestamp.

## 3. Approval Predicate

Approval is valid only when:

1. The reviewer explicitly approves the proposal.
2. The reviewer is the authorized local operator.
3. The proposal fingerprint matches the reviewed version.
4. The approval has not expired.
5. The posting has sufficient supporting evidence.
6. The proposal remains within the permitted scope.

Any change in proposal content invalidates the approval.
A new review is required.

## 4. Proposal Fingerprint

The proposal will be serialized into canonical JSON
with sorted keys and consistent separators.

A SHA-256 fingerprint will bind approval to the exact
proposal, including its content, scope and expiry.

A posting with a changed title, location, experience
requirement or description must receive a new review,
even when its posting ID remains unchanged.

## 5. Decision Outcomes

- APPROVE: All checks pass and the owner gives consent.
- REFUSE: A posting violates an explicit requirement.
- DEFER: Evidence is incomplete or uncertain.
- ESCALATE: Conflicting information requires another
  person's judgment.

An escalation never automatically contacts anyone.

## 6. Attention Budget

The proposed maximum is five postings per review.
Any additional postings remain pending for a separate
review. Each batch requires its own fingerprint and
approval.

## 7. Evaluation Plan

The evaluation will include public postings and
separately labeled synthetic adversarial cases.

The adversarial cases will include:

- Closed postings
- Location mismatches
- Explicit authorization mismatches
- Keyword-only matches
- Changed postings after approval
- Missing experience information

The target skip rate is at least 50 percent.
The actual skip rate will be reported without altering
the rules to manufacture a passing result.

## 8. Privacy and Restrictions

The agent must never:

- Apply for jobs.
- Send emails or messages.
- Log into any service.
- Access endpoints outside the allow-list.
- Store personal information belonging to others.
- Publish a real resume or private job tracker.

## 9. Post-audit implementation amendment

Date: December 13, 2026

Following the external static review, the approval gate
was revised to strengthen scope enforcement and batch
decision consistency.

### Experience boundary

The revised synthetic pilot uses a maximum minimum
experience requirement of two years.

Straightforward requirements exceeding this threshold
are refused. Ambiguous experience expressions are deferred
for manual investigation.

This threshold is a post-audit design decision and has
not been validated against an independent held-out set.

### Location and role enforcement

The gate checks configured US locations and target roles.

Known unsupported international locations are refused.
Unrecognized locations and nonstandard role descriptions
are deferred unless an explicit exclusion applies.

### Evidence integrity

Synthetic evidence is checked against its SHA-256 digest.

Real collection records contain hashes of source HTML.
A shortened excerpt cannot independently reproduce
the full source hash.

The current implementation conservatively defers real
postings until source evidence, status and eligibility
can be established separately.

### Batch decision precedence

Every posting in an eligible-sized batch is evaluated.

The fixed decision priority is:

1. REFUSE
2. ESCALATE
3. DEFER
4. READY

Individual reasons are preserved in the validation result.
Reordering postings must not change the aggregate outcome.

### Simulation boundary

Synthetic approvals are explicitly identified as rehearsal
records. They do not authorize a real employment action.

### Verification evidence

The revised gate passed 20 automated tests and reproduced
the previously recorded controlled mutation.

[Post-audit validation](evidence/audit/scope-validation.txt)

[Additional audit tests](tests/test_scope_audit.py)

[Scope validation implementation](scope_checks.py)
