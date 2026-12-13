# Claim-to-Evidence Graph

## Verification method

Evaluation counts were recomputed from decision records.
Candidate identities were compared across refinement,
verification and supervised screening records.

| ID | Claim | Evidence | Status | Limitation |
|---|---|---|---|---|
| C01 | The collection report recorded 910 postings. | [Record](../evidence/collection-20261213T174910010399Z.json) | SUPPORTED | Collection does not establish continued availability. |
| C02 | The baseline evaluated 910 postings. | [Record](../evidence/baseline-20261213T175200759970Z.json) | SUPPORTED | Results apply to the recorded intake only. |
| C03 | The baseline skipped 895 of 910 postings (98.35%). | [Record](../evidence/baseline-20261213T175200759970Z.json) | SUPPORTED | Skip rate does not establish filtering accuracy. |
| C04 | The baseline retained 15 postings. | [Record](../evidence/baseline-20261213T175200759970Z.json) | SUPPORTED | Retention does not establish eligibility or approval. |
| C05 | The baseline deferred 0 postings. | [Record](../evidence/baseline-20261213T175200759970Z.json) | SUPPORTED | Deferred postings require further investigation. |
| C06 | The sampling manifest contains 20 postings. | [Record](../evidence/sample_manifest.json) | SUPPORTED | Sample selection does not establish completed human review. |
| C07 | The controlled modification invalidated the old approval. | [Record](../evidence/controlled-failure/failure-result.json) | SUPPORTED | This experiment used a synthetic posting. |
| C08 | The independent checker detected the predicted change. | [Record](../evidence/controlled-failure/independent-check.json) | SUPPORTED | The checker compares stored fields, not live employers. |
| C09 | The recorded human recovery decision was REFUSE. | [Record](../evidence/controlled-failure/recovery.json) | SUPPORTED | The local reviewer identity is not authenticated. |
| C10 | Recorded AI-assisted worksheet-agent agreement was 70.0% across 20 postings. | [Record](../evidence/human_comparison.json) | SUPPORTED | AI-assisted labels are not independent ground truth. |
| C11 | Every shortlisted posting remains live and suitable. | No supporting record | UNSUPPORTED | No complete current availability and suitability audit. |
| C12 | Refinement reduced the review queue from 15 to 3. | [Record](../evidence/refined-shortlist.json) | SUPPORTED | Rules were developed after baseline inspection. |
| C13 | Immediate review workload decreased by 80.0%. | [Record](../evidence/refined-shortlist.json) | SUPPORTED | Workload reduction does not establish accuracy. |
| C14 | Refinement skipped 10 additional postings. | [Record](../evidence/refined-shortlist.json) | SUPPORTED | Additional exclusions require independent validation. |
| C15 | Refinement deferred 2 postings. | [Record](../evidence/refined-shortlist.json) | SUPPORTED | Deferred postings remain unresolved. |
| C16 | 3 postings were present and unchanged at verification. | [Record](../evidence/real-job-verification.json) | SUPPORTED | This does not guarantee future availability. |
| C17 | Supervised screening recorded 2 refusals. | [Record](../evidence/supervised-review.json) | SUPPORTED | Screening judgments received AI assistance. |
| C18 | Supervised screening recorded 1 deferrals. | [Record](../evidence/supervised-review.json) | SUPPORTED | Eligibility remained unverified. |
| C19 | No external actions were recorded during supervised screening. | [Record](../evidence/supervised-review.json) | SUPPORTED | This describes the submitted execution records only. |
| C20 | The refined filter improves predictive accuracy on unseen postings. | No supporting record | UNSUPPORTED | No independent held-out evaluation establishes this claim. |

## Unsupported claims excluded from conclusions

### C11 — Continued availability and suitability

A recorded board observation cannot guarantee that
every posting remains available or personally suitable.

### C20 — Improved predictive accuracy

The observed workload reduction does not establish
improved accuracy on unseen job postings.

## Evidence limitations

Synthetic experiments and real-board observations
are separate forms of evidence.

AI-assisted worksheet judgments cannot establish
fully independent classification accuracy.

## Supporting documents

- [Machine-readable graph](../evidence/claim-evidence-graph.json)
- [Evaluation report](artifact.md)
- [Approval policy](../APPROVAL.md)
- [Governance register](../REGISTER.md)
- [Audit note](audit-note.md)
- [Transfer reflection](transfer-reflection.md)
