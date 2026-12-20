# CheckedSQL — Sources and AI Contribution Disclosure

## 1. Project identification

- Project: CheckedSQL
- Project owner: Siddhesh Vilas Nikam
- Institution: Northeastern University
- Course: INFO 7375
- Academic term: Fall 2026
- Intended use: Supervised educational demonstration

This document identifies external data, software,
AI-assisted contributions, project-specific materials
and the limits of the available evidence.

## 2. Public financial dataset

### UCI Online Retail

Chen, D. (2015). Online Retail [Dataset].
UCI Machine Learning Repository.

- [Dataset repository](https://archive.ics.uci.edu/dataset/352/online+retail)
- [DOI](https://doi.org/10.24432/C5BW33)
- [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/)

The original dataset contains 541,909 transaction
records from a UK-based online retailer.

The project uses the dataset to investigate financial
precision, transaction filtering and invoice-level
reconciliation.

### Transformations performed

The original workbook was downloaded and inspected
locally.

The project created a reduced analytical projection
containing:

- Invoice number.
- Quantity.
- Invoice date.
- Unit price.

The projection excludes customer identifiers,
product descriptions and country information.

The experiment retains positive quantities and
positive unit prices while excluding cancellation
invoices and null invoice identifiers.

The original decimal precision is preserved during
the corrected financial calculation.

These transformations and analytical rules were
developed for this project.

### Recorded measurements

| Measurement | Result |
|---|---:|
| Source rows | 541,909 |
| Eligible transaction lines | 530,104 |
| Eligible invoices | 19,960 |
| Exact gross value GBP | 10,666,684.544 |
| Corrected invoice mismatches | 0 |

The project calculates gross positive
non-cancellation transaction value.

The dataset creator does not endorse the project
or its financial conclusions.

The original workbook and prepared transaction-level
working files are excluded from the intended submission.

### Related evidence

- [Dataset documentation](data/public/README.md)
- [Preparation implementation](scripts/prepare_public_data.py)
- [Dataset profile](evidence/public-data/retail-profile.json)
- [Financial verification](evidence/public-data/duckdb-verification.json)

## 3. Synthetic financial datasets

### Original CF01 fixture

The original fixture contains a completed order
worth $100 and three related order items.

It was constructed to demonstrate financial
overstatement caused by a one-to-many JOIN.

- [Synthetic fixture](data/synthetic/controlled_failure/)
- [Failure evidence](evidence/failures/join-failure.json)
- [Recovery evidence](evidence/failures/recovery-verification.json)

### Post-audit multi-order fixture

The second fixture contains eight orders,
eleven item records and one refund.

The fixture was designed with AI assistance to
introduce specific financial calculation challenges.

These include duplicate order amounts, cancelled
orders, refunded orders, date restrictions and
completed orders without corresponding items.

- [Multi-order fixture](data/synthetic/multi_order/)
- [Experiment design](evaluation/multi-order-experiment.md)
- [Fixture validation](evidence/audit/remediation/F04/fixture-validation.json)
- [Experiment results](evidence/audit/remediation/F04/multi-order-agent-results.json)

The synthetic fixtures are deliberately constructed
examples and contain no actual company customer data.

## 4. Software and dependency attribution

The following inventory was generated from the
installed Python distribution metadata and the
version-pinned requirements file.

License descriptions reflect available distribution
metadata. The original package license files and
applicable third-party notices remain authoritative.

| Dependency | Installed version | Reported license |
|---|---|---|
| [duckdb](https://pypi.org/project/duckdb/2.0.1/) | 2.0.1 | MIT License |
| [et_xmlfile](https://pypi.org/project/et_xmlfile/2.0.0/) | 2.0.0 | MIT License |
| [iniconfig](https://pypi.org/project/iniconfig/2.3.1/) | 2.3.1 | MIT |
| [numpy](https://pypi.org/project/numpy/2.5.5/) | 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| [openpyxl](https://pypi.org/project/openpyxl/3.1.5/) | 3.1.5 | MIT License |
| [packaging](https://pypi.org/project/packaging/26.4/) | 26.4 | Apache-2.0 OR BSD-2-Clause |
| [pandas](https://pypi.org/project/pandas/3.1.2/) | 3.1.2 | BSD-3-Clause |
| [pluggy](https://pypi.org/project/pluggy/1.7.0/) | 1.7.0 | MIT License |
| [Pygments](https://pypi.org/project/Pygments/2.21.0/) | 2.21.0 | BSD-2-Clause |
| [pytest](https://pypi.org/project/pytest/9.2.0/) | 9.2.0 | MIT |
| [python-dateutil](https://pypi.org/project/python-dateutil/4.0.0/) | 4.0.0 | BSD-3-Clause |
| [sqlglot](https://pypi.org/project/sqlglot/30.41.0/) | 30.41.0 | MIT |
| [tzdata](https://pypi.org/project/tzdata/2026.6/) | 2026.6 | Apache-2.0 |


### Primary implementation tools

| Tool | Project use |
|---|---|
| [Python](https://www.python.org/) | Orchestration and financial verification |
| [DuckDB](https://duckdb.org/) | Analytical SQL execution |
| [SQLGlot](https://github.com/tobymao/sqlglot) | SQL parsing and structural validation |
| [SQLite](https://www.sqlite.org/) | Persistent local decision storage |
| [pytest](https://docs.pytest.org/) | Automated testing |
| [OpenPyXL](https://openpyxl.readthedocs.io/) | Workbook processing |
| [Git](https://git-scm.com/) | Version control and provenance |
| [GitHub](https://github.com/) | Project repository and distribution |

Python standard-library functionality includes
Decimal arithmetic, CSV processing, JSON serialization,
subprocess management, timestamps, SQLite and hashing.

The dependency inventory records the installed
environment. Individual installed packages may
include transitive dependencies.

- [Runtime requirements](requirements.txt)
- [Development requirements](requirements-dev.txt)

## 5. AI systems used

### OpenAI ChatGPT

[ChatGPT](https://chatgpt.com/)

ChatGPT provided substantial assistance throughout
the development and documentation process.

Contributions included:

- Project planning and task decomposition.
- Architecture recommendations.
- Python implementation assistance.
- Terminal command generation.
- SQL permission validation design.
- Financial reconciliation logic.
- Test case suggestions and implementation.
- Synthetic fixture design.
- Debugging and error interpretation.
- Human approval workflow design.
- Evidence capture scripts.
- Evaluation methodology assistance.
- Interpretation of statistical measurements.
- Technical audit remediation.
- Suggested owner-adjudication classifications.
- Suggested decision reasons and policy references.
- Prediction comparison and interpretation assistance.
- Drafting retrospective reflections.
- README and governance documentation.
- Source attribution and disclosure preparation.

ChatGPT generated substantial portions of the code,
documentation and proposed reasoning used during
development.

The project should therefore be understood as an
AI-assisted implementation.

A complete version history of the underlying ChatGPT
models was not independently recorded.

### Anthropic Claude

[Claude](https://claude.ai/)

[Claude Code documentation](https://code.claude.com/docs/)

The recorded Claude Code CLI version was 2.1.308.

Claude contributed to:

- Actual SQL proposal generation.
- Live synthetic financial agent execution.
- Public retail SQL generation.
- Held-out evaluation case generation.
- Expected decision labels.
- Technical critique of the selected project package.

The CLI version identifies the installed client.

The exact underlying model identity was not
consistently preserved across every experiment.

Shared use of Claude across generation and evaluation
introduces potential correlated errors and bias.

## 6. AI contribution and accountability matrix

| Activity | AI contribution | Human responsibility |
|---|---|---|
| Problem definition | Suggested scope and use cases | Confirm objective and boundaries |
| Financial contract | Suggested calculation rules | Review and accept business definition |
| SQL generation | Claude produced SQL proposals | Decide permitted scope |
| Source implementation | ChatGPT generated and revised code | Execute, inspect and evaluate |
| Automated testing | ChatGPT suggested and drafted tests | Review results and investigate failures |
| Controlled failures | AI-assisted scenario design | Examine measurements and recovery |
| Approval workflow | AI-assisted control design | Enter consequential approval decisions |
| Held-out cases | Claude generated cases and labels | Preserve original evaluation |
| Adjudication | ChatGPT suggested classifications and reasons | Review and confirm decisions |
| Technical critique | Claude generated findings | Evaluate findings and limitations |
| Audit remediation | ChatGPT assisted with corrective changes | Run verification and review outcomes |
| Reflection | ChatGPT assisted with drafting and interpretation | Confirm personal experience |
| Release recommendation | AI provided recommendations | Retain final accountability |

The matrix describes the distribution of work and
responsibility.

It does not establish that every generated line was
independently authored or manually verified.

## 7. Preserved model prompts

The following prompt files are maintained in the
project repository.

Each fingerprint is calculated from the current
file bytes.

| Prompt | SHA-256 |
|---|---|
| [heldout-generation.md](prompts/heldout-generation.md) | `f446f96845fb143d36af09b319c60f863000c60bb1937de0d3fbf3ffd241e039` |
| [independent-audit-v1.md](prompts/independent-audit-v1.md) | `5e6719c29b128bc9a0daa87a4bb6333793b01e8a18e98f5146e69f603a6f382c` |
| [public-retail-v1.md](prompts/public-retail-v1.md) | `13bc73c03b3f520815a9838c90a76b8155ca999aa01720917f68716124ee07e4` |
| [sql-generation-v1.md](prompts/sql-generation-v1.md) | `9f756d420a6b08f6d708c0df0475c20f15599bd1d724cedb037e9fc7f52ad3d0` |


The current prompt fingerprint alone does not
establish historical execution.

Where available, separate execution metadata records
the prompt and response fingerprints associated with
a specific experiment.

Interactive ChatGPT conversations and generated
terminal instructions are not fully represented by
these frozen Claude prompt files.

## 8. Recorded model execution evidence

### First synthetic SQL generation

The initial recorded Claude SQL response was evaluated
against the restricted SQL implementation and an
independent CSV calculation.

- [Generation metadata](evidence/model-runs/first-run-metadata.txt)
- [Financial verification](evidence/model-runs/first-verification.json)
- [Verification implementation](scripts/verify_model_output.py)

### Live synthetic agent execution

A live model execution generated a permitted query,
returned the correct $100 result and reached human
review after one attempt.

- [Live agent record](evidence/agent-runs/live-bcda71e2-4b8f-4830-9fea-875d3da34606.json)
- [Human approval evidence](evidence/approvals/live-end-to-end.json)
- [Exported demonstration report](evidence/approvals/live-exported-report.json)

### Public retail SQL generation

Claude generated an analytical SQL proposal from
the public schema and supplied calculation rules.

The public prompt contained no transaction rows.

The generated query was subsequently evaluated
under a narrowly specified permission policy.

- [Generation metadata](evidence/public-data/claude-generation-v1.json)
- [Execution evidence](evidence/public-data/claude-execution-v1.json)
- [Historical provenance](evidence/audit/remediation/F01/generation-provenance.json)

### Simulated agent recovery

The multi-order experiment used predetermined SQL
proposals with actual DuckDB execution.

The recorded corrective retry from $975 to $650
was simulated at the model-response level.

- [Experiment runner](scripts/run_multi_order_agent.py)
- [Recorded outcomes](evidence/audit/remediation/F04/multi-order-agent-results.json)

## 9. Evaluation sources and independence

The development and held-out evaluations contain
twenty cases each.

The development cases were constructed for
implementation evaluation.

Claude generated the held-out cases and expected
decisions.

The original held-out evaluation produced fourteen
matching decisions out of twenty.

Six cases produced BLOCK when the supplied original
expectation was STOP.

ChatGPT helped interpret the disagreements and
suggested policy references, classifications and
reasoning for the subsequent owner review.

The owner adjudication was performed after the
original outcomes were visible.

The primary held-out score remains 70 percent.

The financial baseline was constructed within
the evaluation implementation using aggregate-only
comparison.

The observed 36.36 percentage-point improvement
applies to eleven held-out financial component cases.

These results should not be interpreted as
independent benchmarking against a commercial system.

### Supporting materials

- [Evaluation protocol](evaluation/PROTOCOL.md)
- [Development cases](evaluation/dev/cases.json)
- [Held-out cases](evaluation/heldout/cases.json)
- [Implementation freeze](evidence/evaluation/implementation-freeze.json)
- [Original results](evidence/evaluation/heldout/results-v1.json)
- [Owner adjudication](evidence/evaluation/heldout/human-adjudication.json)
- [Secondary metrics](evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)

## 10. Technical audit sources

A separate Claude review examined a selected package
containing sixty-nine project files.

The original technical critique identified nineteen
findings.

The audit excluded the pre-audit prediction document
from the supplied review package.

The review was based on static inspection.

Claude did not independently run the application,
execute the test suite or inspect the complete
private working environment.

ChatGPT assisted with interpreting all nineteen
findings, suggesting judgments, preparing prediction
comparisons and drafting corrective explanations.

The resulting owner adjudication is AI-assisted
and should not be treated as an independent external
human assessment.

### Supporting materials

- [Pre-audit predictions](evidence/audit/pre-audit-predictions.md)
- [Review package manifest](evidence/audit/review-package-manifest.json)
- [Audit execution metadata](evidence/audit/claude-audit-metadata-v1.json)
- [Original technical review](evidence/audit/claude-review-original.md)
- [Original finding register](evidence/audit/finding-register-v1.json)
- [Updated technical register](evidence/audit/finding-register-v2.json)
- [Owner judgments](evidence/audit/owner-adjudication.json)
- [Audit note and Gap Account](packet/audit-note.md)

## 11. Historical evidence and reproducibility

The original technical audit identified differences
between certain recorded results and revised producer
scripts.

The historical DuckDB implementation was recovered
from version control and replayed.

Twenty-six historical comparison checks passed.

Twelve additional checks verified the original Claude
generation evidence chain.

The historical model response was reused.

No new Claude generation was performed for that
provenance investigation.

- [Historical investigation](evidence/audit/remediation/F01/README.md)
- [Replay comparison](evidence/audit/remediation/F01/replay-comparison.json)
- [Generation verification](evidence/audit/remediation/F01/generation-provenance.json)

## 12. Human decisions and personal reasoning

The project contains recorded human decisions
involving:

- Synthetic financial recovery acceptance.
- Approval of a local demonstration report.
- Authorization of a live agent report export.
- Public financial recovery assessment.
- Held-out disagreement review.
- Technical audit judgment.
- Recommended deployment restrictions.

AI tools assisted with reasoning, classifications,
wording and interpretation throughout these activities.

Human entry of a decision does not establish
independent authorship of its reasoning.

The project owner retains responsibility for
reviewing and defending the final decisions.

Personal reasoning and retrospective development
experiences are documented separately.

- [Owner reasoning](docs/owner-reasoning.md)
- [FRICTIONAL record](FRICTIONAL.md)
- [Transfer reflection](packet/transfer-reflection.md)
- [Approval contract](packet/gates.md)

## 13. Data privacy and exclusions

The intended project distribution excludes:

- Authentication credentials.
- Raw public retail workbooks.
- Prepared transaction-level public CSV files.
- Private approval databases.
- Private model working files.
- Temporary execution databases.
- Unreviewed personal information.
- Employer or confidential company records.

Selected model evidence and reviewed technical
critique materials are preserved separately.

The project uses synthetic financial fixtures and
publicly available retail data.

The documented data boundaries and retention
limitations are available in the
[data boundary](packet/data-boundary.md).

## 14. Limitations of attribution

The recorded materials do not provide a complete
transcript of every AI-assisted conversation.

Not every intermediate suggestion, rejected code
fragment or model identity was preserved.

Git timestamps establish repository history.
They do not independently establish human authorship.

The use of overlapping AI systems for development,
evaluation and critique introduces possible shared
blind spots.

No independent financial analyst certification
or production security certification is claimed.

## 15. Academic context

This project was developed for INFO 7375,
Prompt Engineering for Generative AI, at
Northeastern University.

Course materials informed the implementation of
supervised delegation, tool permissions, verification,
controlled failure, evidence preservation and
human accountability.

- [Course repository](https://github.com/nikbearbrown/info-7375-prompt-engineering-for-generative-ai)
- [Course AI policy](https://github.com/nikbearbrown/info-7375-prompt-engineering-for-generative-ai/blob/main/prerequisites/ai-policy.md)

## 16. Document preparation

This source disclosure was drafted with ChatGPT
assistance using project evidence, recorded model
interactions and installed software metadata.

The project owner is responsible for confirming
the completeness and accuracy of this disclosure.

Preparation timestamp (UTC): 2026-12-19T16:05:00.016748+00:00

Repository revision at preparation: `d9b0211ce7d8f1d3e5d28a5de906d10709b5e715`

---

## 17. Earlier CheckedSQL project materials

The final project builds on my October 24, 2026
CheckedSQL project film and accompanying prototype
for INFO 7375.

Original submission filename:

`Nikam_Siddhesh_INFO7375_FinalProjectFilm-1.zip`

Materials consulted during the final comparison:

- Project pitch subtitle transcript.
- Original CheckedSQL baseline checker README.
- Synthetic marketing campaign dataset.
- Python answer-key implementation.
- Ten predefined evaluation questions.
- Baseline SQL and deliberate ROAS failure queries.
- Recorded baseline evaluation results.

The earlier prototype used SQLite and synthetic
marketing data. The December submission extends
the work into financial reconciliation, controlled
agent execution, human authorization and auditability.

Claude assisted with the October implementation.
ChatGPT assisted with comparing the earlier proposal
against the December system.

The October submission remains a separate academic
artifact.

## 18. Demonstration production tools

### Brutalist

The course-associated Brutalist toolkit provided
the local video production environment.

The project uses its Remotion runtime for
custom CheckedSQL explanatory animations.

The complete toolkit and unrelated example projects
are excluded from the CheckedSQL source distribution.

### Remotion

- Website: https://www.remotion.dev/
- Project repository: https://github.com/remotion-dev/remotion

Remotion was used to render custom TypeScript and
React-based explanatory scenes at 1920 by 1080
resolution and 30 frames per second.

Its applicable licensing terms should be consulted
before reuse outside this academic demonstration.

### FFmpeg and FFprobe

- Website: https://ffmpeg.org/
- Legal information: https://ffmpeg.org/legal.html

FFprobe was used to inspect rendered video files.

FFmpeg is the selected tool for processing screen
recordings, assembling the demonstration and
synchronizing narration.

Licensing depends on the installed build and
enabled components.

### Screen recording and narration

The demonstration plan uses macOS screen recording
for the working terminal demonstrations and the
student's own recorded voice for narration.

Completion of the final recording is established
by the final video and its accompanying metadata.

### Typography and visual materials

The custom demonstration uses typography and
visual styling available through the local
production environment.

Bundled fonts and third-party assets remain subject
to their respective licenses.

## 19. AI assistance in demonstration preparation

ChatGPT assisted with:

- Video storyboard development.
- Animation implementation.
- Remotion composition preparation.
- Terminal demonstration wrappers.
- Narration drafting.
- Video assembly commands.
- Technical troubleshooting.
- Documentation review.

Claude previously supplied recorded SQL proposals
and technical critique.

Recorded SQL replay, simulated recovery proposals,
actual database execution and human decisions are
distinct forms of evidence.

Animated explanations illustrate the system.
Simulation and historical replay must remain
identified in the submitted demonstration.

## 20. Additional reproduction assistance

ChatGPT executed the uploaded sanitized review
archive in a separate Linux environment using
Python 3.12.16.

The recorded review reported successful dependency
installation and 151 passing automated tests.

This was an AI-assisted reproduction of the uploaded
archive. It does not constitute an independent
human stranger run.

The reproduction scope and limitations are recorded
in [STRANGER-RUN.md](STRANGER-RUN.md).

## 21. Subsequent documentation assistance

ChatGPT assisted with preparing the October pitch
comparison, live execution limitations, evaluation
version history, metric clarification and additional
reproduction disclosures.

The project owner remains responsible for checking
the final documentation and its consistency with
the submitted implementation.

## Final demonstration recording and attribution

### Recording

- [Final demonstration details](DEMO.md)
- [Watch the demonstration on Panopto](https://northeastern.hosted.panopto.com/Panopto/Pages/Viewer.aspx?id=808fd700-0ca1-472a-b321-b52501645683)

### Production tools

| Tool | Contribution |
|---|---|
| Brutalist | Animation production environment |
| [Remotion](https://www.remotion.dev/) | Programmatically rendered video scenes |
| [FFmpeg](https://ffmpeg.org/) | Encoding, normalization and assembly |
| FFprobe | Video and audio technical inspection |
| macOS | Local demonstration and recording environment |
| Panopto | University-hosted video distribution |
| ChatGPT | Scene planning, animation code, narration drafting and debugging |

### Human contribution

Siddhesh Vilas Nikam provided the recorded narration,
executed the terminal demonstrations and retained
responsibility for the final presentation.

No synthetic narration is claimed as the owner's voice.

### Evidence boundaries

The presentation includes animated explanations of
recorded experiments and terminal demonstrations.

Historical Claude-generated SQL is distinguished from
new model generation. Predetermined recovery proposals
are identified as simulated.

The owner selected STOP during the recorded human gate
demonstration. No financial export was performed during
that interaction.

The original recording is distributed through the
Canvas archive and linked through Panopto.

Third-party tools remain subject to their respective
licenses and terms. Their complete software distributions
are excluded from the submitted project.

## Final editorial and verification pass

ChatGPT compared the submission with the rubric and reviewer feedback, drafted documentation revisions, organized previously supplied owner quotations, added a component evaluation inspection script and tested the revision. The new evidence notes distinguish what the reviewer saw from records present elsewhere. The historical owner judgments and initial evaluation evidence remain unchanged. This work does not count as an independent human stranger run.


### December 19, 2026 — Additional Claude review

Claude reviewed two versions of the submission and
reported regression-test execution, demonstration
checks, evaluation reproduction and documentation
inspection.

Claude identified issues involving the historical
proposal review instructions, F09 and F10 evidence
interpretation, sign-off completeness, data
classification and development chronology.

ChatGPT assisted with examining these recommendations
and preparing documentation corrections.

Claude's reported checks are distinguished from my
own terminal execution and verification.

These AI-assisted reviews do not constitute an
independent human stranger run.


## December 20, 2026 — External reproduction

An independent INFO 7375 classmate supplied human gate responses and usability observations. Claude Code performed the setup and offline commands on the classmate’s Mac and prepared the run report. ChatGPT compared the source manifest and selected records with the submitted files and drafted the documentation update. The [summary](evidence/stranger-run/summary.txt) omits names, chat text, raw terminal sessions, decision identifiers and the private database.
