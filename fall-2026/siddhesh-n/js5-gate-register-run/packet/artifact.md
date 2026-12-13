# 08 — Final Evaluation Report

## Executive summary

This project evaluates a supervised job-search agent
that combines public job-board collection, deterministic
relevance scoring and fingerprint-bound human approval.

The public-board evaluation and synthetic approval
experiment are reported separately.

## 1. Public-board evaluation

| Metric | Observed result |
|---|---:|
| Total postings evaluated | 910 |
| Retained by baseline | 15 |
| Skipped | 895 |
| Deferred | 0 |
| Skip rate | 98.35% |
| Meets 50% skip target | True |

The skip rate measures filtering selectivity.
It does not independently establish recommendation quality.

## 2. Review comparison

| Metric | Result |
|---|---:|
| Sample size | 20 |
| Agreements | 14 |
| Disagreements | 6 |
| Agreement rate | 70.0% |
| Wilson 95% interval | 48.1% to 85.45% |
| Agent skipped, reviewer kept | 2 |
| Agent kept, reviewer skipped | 0 |

### Evaluation limitations

The review worksheet initially concealed the agent's
decisions. ChatGPT subsequently provided screening
suggestions and example reasoning for the worksheet.

Consequently, these judgments are AI-assisted and cannot
be treated as fully independent human ground truth.

The sample contains only 20 postings. The Wilson interval
illustrates sampling uncertainty and does not account for
labeling bias or systematic review errors.

## 3. Individual disagreements

### Posting 8248096

- Role: Risk Operations Manager
- Agent decision: SKIP
- Worksheet decision: KEEP
- Recorded rationale: The responsibilities match my SQL and data engineering skills.

### Posting 8175824

- Role: Risk Operations Analyst
- Agent decision: SKIP
- Worksheet decision: KEEP
- Recorded rationale: The position aligns with my analytics career goals.

### Posting 8194283

- Role: PhD Data Scientist, Intern
- Agent decision: SKIP
- Worksheet decision: DEFER
- Recorded rationale: I need clarification regarding the experience requirements.

### Posting 8209626

- Role: EMEA Demand Generation, Platforms 
- Agent decision: SKIP
- Worksheet decision: DEFER
- Recorded rationale: Work authorization requirements are unclear.

### Posting 8144196

- Role: AI Engineer
- Agent decision: SKIP
- Worksheet decision: DEFER
- Recorded rationale: The original posting is unavailable for verification.

### Posting 7292520

- Role: Backend Engineer, Developer & End-user Experience Platform
- Agent decision: SKIP
- Worksheet decision: DEFER
- Recorded rationale: Need to verify whether backend responsibilities include relevant data engineering work.


## 4. Controlled failure

A synthetic posting was modified after approval while
retaining its original posting identifier.

| Property | Result |
|---|---|
| Original experience | 2 years |
| Modified experience | 7 years |
| Original approval | APPROVE |
| Modified approval | REFUSE |
| Gate explanation | Fingerprint mismatch: proposal changed |
| Recovery decision | REFUSE |
| Automatic reapproval | False |

The experiment demonstrates the behavior of the approval
gate for this particular controlled modification.

It does not establish that every employer update will
be discovered automatically.

## 5. Remaining limitations

- The scorer depends on predefined title and keyword patterns.
- Keyword relevance does not establish job suitability.
- Public postings may change after collection.
- Local reviewer identity is not independently authenticated.
- The controlled failure used synthetic data.
- The worksheet contains AI-assisted screening judgments.
- A final approved shortlist cannot be inferred from
  baseline retention counts alone.

## 6. Evidence references

- [Claim-to-evidence graph](evidence.md)
- [Approval policy](../APPROVAL.md)
- [Governance register](../REGISTER.md)
- [Baseline evaluation](../evidence/baseline-20261213T175200759970Z.json)
- [Review comparison](../evidence/human_comparison.json)
- [Failure report](../evidence/controlled-failure/failure-result.json)
- [Independent check](../evidence/controlled-failure/independent-check.json)
- [Recovery record](../evidence/controlled-failure/recovery.json)


## 7. Real-world refinement experiment

The baseline retained 15 postings.

A second-stage filter evaluated location, seniority,
internship status and role alignment.

| Measure | Result |
|---|---:|
| Original retained postings | 15 |
| Additional skips | 10 |
| Deferred during refinement | 2 |
| Immediate review candidates | 3 |

The immediate review workload decreased by
80.0%.

This measures workload reduction. The rules were
developed after inspecting the original results,
so improvement in predictive accuracy remains unproven.

## 8. Supervised review of real postings

| Posting ID | Role | Experience | Decision |
|---|---|---|---|
| 8354566 | AMER Data Analyst - Sales Strategy and Operations | 3–5 years of experience in B2B sales strategy, operations, business analytics or related domains. | DEFER |
| 8430938 | Analytics Engineer | 5+ years in an analytics engineering or data analyst role, preferably in a SaaS or developer tools environment. | REFUSE |
| 5601881 | Data Analyst | Master's degree plus 6 years or bachelor's degree plus 8 years of full-time experience, excluding internships. | REFUSE |

### Review outcome

- Total reviewed: 3
- Refused: 2
- Deferred: 1
- Escalated: 0
- External actions: 0

### Finding

Technical skill overlap alone was insufficient to
establish suitability for an early-career candidate.

The Analytics Engineer position required at least
five years of experience. The Data Analyst position
required six or eight years depending on education
and explicitly excluded internships.

The remaining position required three to five years
of experience and was deferred for clarification.

### Limitations

Authorization remained unverified.

The real-posting review was a supervised screening
exercise. Its implementation permitted refusal,
deferral and escalation only.

The positive approval and stale-approval rejection
were demonstrated separately using synthetic data.

ChatGPT assisted with interpreting requirements,
suggesting decisions and drafting review explanations.
These records cannot establish fully independent
human judgment.

### Supporting evidence

- [Refinement results](../evidence/refined-shortlist.json)
- [Real posting verification](../evidence/real-job-verification.json)
- [Supervised review](../evidence/supervised-review.json)
