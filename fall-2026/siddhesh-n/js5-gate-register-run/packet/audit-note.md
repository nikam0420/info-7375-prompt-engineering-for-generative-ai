# 09 — Independent Audit and Gap Account

## Review scope

The review covers the approval gate, data boundaries,
controlled failure, real-posting evaluation, evidence
graph and limitations of the supervised workflow.

## Reviewer prediction
Prediction recorded: 2026-12-13 13:57:57 EST

Prediction 1: printf '\nPrediction 2: ' >> packet/audit-note.md

### Prediction 1 — Excessive filtering

I expect the reviewer to question whether rejecting
895 out of 910 postings is too aggressive. Although
the agent achieved a 98.35% skip rate, it may have
eliminated relevant opportunities. The review sample
also contained two postings that the worksheet marked
KEEP but the agent rejected. I expect the reviewer
to examine whether the filtering rules are too restrictive.

### Prediction 2 — Technical relevance versus suitability

I expect the reviewer to identify a weakness in how
the agent evaluates experience requirements. The refined
shortlist contained three technically relevant positions,
but two required at least five years of experience.
The agent recognized relevant technical skills without
establishing whether the candidate met the experience
requirements. I expect the reviewer to question whether
experience should be evaluated earlier in the pipeline.

### Prediction provenance

These predictions were drafted with ChatGPT assistance
using the observed evaluation and supervised review results.
Predictions completed: 2026-12-13 13:59:55 EST

## Reviewer identity and method

Reviewer: Claude Code
Review date: December 13, 2026
Review method: Static inspection of supplied code and evidence

The reviewer received a prepared collection of project
files and evidence records. The reviewer did not execute
the programs or independently access the repository.

The predictions were recorded before the review in
commit 2f8eebb7.

## Confirmed reviewer observations

The reviewer independently recomputed the following
arithmetic from the supplied records:

- 895 rejected postings out of 910 equals 98.35%.
- 895 rejected plus 15 retained equals 910.
- The Wilson interval for 14 agreements out of 20
  is approximately 48.10% to 85.45%.

The reviewer also identified the fingerprint design,
expiry boundary and redirect restrictions as strengths
based on static code inspection.

## Gap Account

### 1. Execution gap

The reviewer could inspect the Python implementation,
but could not establish whether the programs actually
executed successfully on the operator's computer.

Reviewing a test function does not establish that the
test passed. Execution records provide separate evidence.

### 2. Real-world availability gap

The reviewer could inspect previously collected posting
records but could not establish whether those positions
remain available at the time of a future application.

A previously successful collection cannot guarantee
continued employer availability.

### 3. Human judgment gap

The reviewer could examine recorded screening decisions
but could not establish whether the operator carefully
read each posting or independently reached each verdict.

ChatGPT assisted with screening judgments and drafting
explanations. The worksheet therefore cannot serve as
fully independent human ground truth.

### 4. Authentication gap

The reviewer could examine the approval predicate but
could not verify the identity of the individual operating
the local terminal.

The current implementation assumes a trusted local
operator.

### 5. Personal suitability gap

The reviewer could compare stated requirements against
the fictional candidate's criteria. It could not determine
the actual operator's willingness to relocate, employment
preferences or individual work authorization circumstances.

These decisions remain with the human operator.

### 6. Review coverage gap

The supplied audit input excluded several report-generation
scripts, raw private snapshots and some intermediate
execution details.

Consequently, the reviewer could not independently verify
the complete transformation from collected data to every
final report claim.

## Evidence boundary

The original Claude response is retained locally.
The reviewer prompt and audit metadata provide supporting
records without publishing private conversation transcripts.

The review is evidence of static inspection. It does not
establish independent runtime verification.

## Reviewer findings and adjudication

## Post-audit corrective actions

The external review identified 23 findings across scope
enforcement, evidence integrity, evaluation methodology,
reproducibility and governance.

The following records document changes made after review.

### Scope and validation — F01, F02, F03, F07

The approval gate was revised to evaluate configured
location, role and experience boundaries.

Synthetic evidence hashes are recomputed. Real posting
approval is deferred when additional verification is
required.

Batch validation now evaluates individual postings using
a fixed decision precedence.

Five additional tests were introduced. The revised
suite passed 20 tests.

Corrective commit: 42cdd81e.

[Validation evidence](../evidence/audit/scope-validation.txt)

[Scope implementation](../scope_checks.py)

[Additional tests](../tests/test_scope_audit.py)

### Test provenance — F08

The revised execution record includes the environment,
timestamp, command, source fingerprints and Git revision.

[Verified test log](../evidence/gate-tests-verified.txt)

### Premortem recovery — F09

The original Git commit contained an incomplete document.

A separate file survived an editor and filename error.
Its recorded modification time was December 13, 2026,
at 12:35:31 EST.

The recovered document was restored at approximately
3:00 PM EST. Both file versions and their fingerprints
were preserved.

The filesystem timestamp supports the recovery account
but cannot independently establish the complete chronology.

Corrective commit: 0b9304f1.

[Original incomplete version](../evidence/premortem-recovery/original-incomplete.md)

[Recovered document](../evidence/premortem-recovery/recovered-original.md)

[Recovery metadata](../evidence/premortem-recovery/recovery-metadata.json)

### Independent verification and replay — F10, F11

A recursive structural comparison was introduced after
the review.

It detected changes to experience, supporting evidence,
description hash, location, expiry and removed fields.

An unchanged negative control also passed.

A retrospective replay reproduced the controlled
modification against the previously recorded approval.

The replay establishes reproducibility of the observed
behavior. It does not establish that the original trigger
was preserved as source code before the experiment.

Corrective commit: 337136f4.

[Independent audit](../evidence/independent-audit.json)

[Failure replay](../evidence/failure-replay.json)

### Evidence consistency — F12

The reviewer received reduced versions of selected
evidence files.

The audit preparation process removed human_reason
fields and supplied only the comparison summary.

Subsequent verification confirmed the presence of the
recovery reason, all three supervised review reasons,
the comparison summary and 20 comparison records in
the current original files.

All six consistency checks passed.

This explains the differences in the supplied audit
copies. It does not independently establish the entire
historical chain of custody.

[Consistency verification](../evidence/audit/f12-verification.json)

### Evaluation limitations — F13 through F18

The sampled evaluation contained only baseline rejections.

The recorded 70% agreement cannot establish the quality
of the retained postings.

AI-assisted judgments further limit independence.

The refinement rules were developed after examining
the original results. The 80% reduction in immediate
review workload cannot establish improved accuracy
on unseen postings.

The real supervised review resulted in two refusals
and one deferral. No positive approval occurred.

### Remaining operational boundaries

The system does not establish authenticated reviewer
identity, comprehensive approval revocation, centralized
governance enforcement or independent employer eligibility
verification.

The real screening workflow remains separate from the
synthetic positive approval experiment.

These limitations support restricting the system to
supervised investigation.

## Revision provenance

ChatGPT assisted with interpreting reviewer findings,
implementing corrections and drafting this corrective
action record.

The original Claude response remains preserved locally.
