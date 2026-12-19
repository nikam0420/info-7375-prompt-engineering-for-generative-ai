# CheckedSQL — Data Boundary

## 1. Purpose

CheckedSQL operates within a restricted educational
environment. Its purpose is to investigate financial
query generation, verification and supervised report
release while limiting unnecessary data exposure.

The project owner is responsible for maintaining
these boundaries.

### Source classes and handling rules

The first column describes content. Access and retention are separate controls. Apply the most restrictive relevant handling rule to mixed records.

| Class | Sources and files | Handling |
|---|---|---|
| Public | UCI Online Retail workbook and its derived financial values, published dependency information | Cite the source. Keep raw rows and invoice-level derivatives local |
| Synthetic | CF01 and multi-order CSVs, development and held-out inputs, fixture reports | Share only invented examples |
| Internal | Code, prompts, plans, model outputs, run memory, approval database, evaluation logs, generated reports and evidence | Publish reviewed code and minimized evidence only. Keep raw conversations, authentication material and approval storage private |
| Personal | Retail customer identifiers, author and reviewer identifiers, narration, paths and account details | Exclude customer IDs from analysis. Limit owner attribution to submission needs. Remove incidental identifiers |
| Unknown | Unclassified uploads, new columns and external inputs of unclear origin | Stop ingestion. Establish provenance and permission or delete the copy |

**Affected people and contestability.** The UCI records describe transactions involving a UK retailer's customers. The [source record](../SOURCES.md) documents public release and attribution. Individual consent to this particular analysis has not been established. No individual eligibility, customer scoring or employment decision is authorized. Invoice IDs can still support linkage, so keep row-level records local.

A person questioning a total can contact the project owner through the course channel with the run ID and disputed rule. Do not send customer data through a public issue. The proposed procedure is to suspend use, compare source scope and rule versions, reproduce the calculation, document the disposition and require fresh review of any corrected report. Escalate unresolved source errors to the data provider. This is a proposed human process. The prototype has no automated appeals service.

## 2. Data classification

| Data category | Classification | Permitted use |
|---|---|---|
| CF01 synthetic orders | Synthetic | Testing and demonstration |
| Multi-order fixture | Synthetic | Post-audit evaluation |
| UCI Online Retail workbook | Public, locally restricted | Financial experiments |
| Prepared retail CSV | Locally restricted | DuckDB calculations |
| Invoice reference | Locally restricted | Reconciliation |
| Customer identifiers | Excluded from projection | No analytical use |
| Model prompts | Reviewed project material | SQL generation |
| Raw model responses | Private working material | Verification |
| Sanitized evidence | Submission material | Evaluation |
| Approval database | Private | Local authorization |
| Credentials | Secret | Local authentication only |
| Demo recording | Submission material | Supervised demonstration |

## 3. Synthetic datasets

The original controlled-failure dataset contains
one completed order worth $100 and three related
order items.

The post-audit multi-order fixture contains eight
orders, eleven item records and one refund.

Both datasets are deliberately constructed.
They contain no actual company customer records.

The fixtures can be distributed with the project
to support reproducible demonstrations.

## 4. Public dataset

The public experiment uses the UCI Online Retail
dataset.

- Dataset: Online Retail
- Source: UCI Machine Learning Repository
- DOI: 10.24432/C5BW33
- Source rows: 541,909
- Currency: GBP
- License: CC BY 4.0

Source documentation is maintained in the
[public dataset documentation](../data/public/README.md).

The original workbook contains fields that are
unnecessary for the financial experiment.

The prepared analytical projection retains:

- Invoice number.
- Quantity.
- Invoice date.
- Unit price.

Customer identifiers, product descriptions and
country information are excluded from the projection.

Invoice numbers remain transaction identifiers and
are treated as locally restricted working data.

The raw workbook and invoice-level projection remain
outside the submitted repository.

## 5. Information sent to Claude

The public SQL generation experiment supplied the
schema, financial definition and SQL restrictions.

No transaction rows were included in the frozen
public generation prompt.

The original audit supplied a selected package of
69 project files, including implementation code,
synthetic examples and recorded evidence.

The audit package excluded the original financial
workbook, private approval database and pre-audit
prediction document.

The live agent uses a locally authenticated Claude CLI.
The audit identified repository-context isolation
as a remaining concern.

Disabling model tools does not independently establish
complete context isolation.

## 6. People and organizational boundaries

CheckedSQL does not require:

- Employee records.
- Employer databases.
- Company credentials.
- Confidential advertising performance data.
- Banking information.
- Customer contact information.
- Production financial reports.

No employer system is connected to this project.

The prototype must not be used to evaluate individual
customers, employees or financial eligibility.

## 7. Storage locations

| Location | Purpose | Distribution |
|---|---|---|
| data/synthetic/ | Constructed fixtures | Included |
| data/public/ | Public source documentation | Included |
| private/public-data/ | Workbook and prepared data | Excluded |
| private/public-model/ | Raw generation responses | Excluded |
| private/agent-runs/ | Runtime memory | Excluded |
| private/audit/ | Raw audit working files | Excluded |
| private/ | Local approval and working records | Excluded |
| exports/ | Generated local reports | Excluded |
| evidence/ | Reviewed experimental records | Included after inspection |
| prompts/ | Reviewed generation instructions | Included |

The committed technical audit response is a separately
preserved review artifact.

Git exclusion reduces accidental publication.
It does not provide encryption or access control.

## 8. Retention and deletion plan

The following is the proposed owner-managed retention
policy for this educational prototype.

| Material | Retention | Disposal |
|---|---|---|
| Synthetic fixtures | Project lifetime | Repository removal |
| Public workbook | Through evaluation and grading | Delete local copies |
| Prepared CSV and reference | Through evaluation and grading | Delete local copies |
| Private model responses | Through grading and review | Delete local copies |
| Private approval history | Through grading and review | Delete after evidence retention review |
| Temporary execution files | Execution lifetime where supported | Remove temporary workspace |
| Sanitized evidence | Project documentation lifetime | Controlled repository revision |
| Credentials | Only while required | Revoke or remove locally |

Deletion is a manual responsibility.

Automated retention enforcement and independently
verified deletion have not been implemented.

## 9. Incident response

If sensitive or unauthorized information is discovered:

1. Stop the affected processing operation.
2. Prevent further report release.
3. Identify affected files and recipients.
4. Remove exposed material from distribution.
5. Revoke exposed credentials when applicable.
6. Investigate repository history where necessary.
7. Record the incident and corrective action.
8. Require owner review before continuing.

Removing a tracked file from the current directory
alone may leave historical copies accessible.

## 10. Remaining limitations

- Local reviewer identity is self-declared.
- Git exclusion is not a security boundary.
- Retention depends on manual action.
- Public financial calculations share preprocessing.
- External model processing introduces additional
  data-handling considerations.
- Production privacy controls have not been validated.

## 11. Supporting evidence

- [Public dataset profile](../evidence/public-data/retail-profile.json)
- [Public generation metadata](../evidence/public-data/claude-generation-v1.json)
- [Audit package manifest](../evidence/audit/review-package-manifest.json)
- [Approval gates](gates.md)
- [Audit assessment](audit-note.md)

## 12. Authorship

ChatGPT assisted with drafting this document.

The project owner is responsible for confirming
the proposed retention policy and maintaining
the documented data boundaries.
