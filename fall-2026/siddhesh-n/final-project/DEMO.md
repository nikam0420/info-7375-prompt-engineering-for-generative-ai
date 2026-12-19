# CheckedSQL — Final Project Demonstration

**Siddhesh Vilas Nikam**

INFO 7375 — Prompt Engineering for Generative AI

Northeastern University, Fall 2026

## 1. Watch the demonstration

[Watch CheckedSQL on Panopto](https://northeastern.hosted.panopto.com/Panopto/Pages/Viewer.aspx?id=808fd700-0ca1-472a-b321-b52501645683)

The recording is hosted through Northeastern University's
Panopto platform.

The original MP4 is intended for inclusion in the Canvas
submission archive. It is excluded from GitHub.

## 2. Recording information

| Property | Details |
|---|---|
| Filename | CheckedSQL-Siddhesh-Nikam.mp4 |
| Duration | 3 minutes 53 seconds |
| Resolution | 1920 × 1080 |
| Format | MP4 |
| Narration | Siddhesh Vilas Nikam |
| Presentation | Animated explanations and terminal demonstrations |
| Hosting | Northeastern Panopto |
| Release decision | NARROW |

## 3. Recording integrity

SHA-256 of the original submitted MP4:

    6308f7138099a015ad78931d9e5628ff9f03bb46c87b774d943505f198c2f01d

Verify the original MP4 on macOS using:

    shasum -a 256 CheckedSQL-Siddhesh-Nikam.mp4

The fingerprint applies to the original video file.
Streaming platforms may generate differently encoded copies.

## 4. Demonstration contents

| Scene | Content | Evidence type |
|---|---|---|
| 01 | Project introduction | Animated explanation |
| 02 | Incorrect JOIN and inflated revenue | Controlled failure illustration |
| 03 | Agent architecture and execution budget | Animated architecture |
| 04 | SQL execution and permission enforcement | Recorded proposal replay and database execution |
| 05 | Financial discrepancy and recovery | Simulated proposals with actual agent execution |
| 06 | Human decision and authorization control | Interactive terminal demonstration |
| 07 | Public retail financial verification | Animated summary of recorded evidence |
| 08 | Evaluation and technical audit | Recorded results summarized visually |
| 09 | Release decision and limitations | Owner explanation |

## 5. Agent behavior demonstrated

The demonstration covers:

- Financial SQL proposal processing.
- Restricted DuckDB execution.
- Read-only SQL permission enforcement.
- Independent financial reconciliation.
- Duplicate order identification.
- Corrective feedback and bounded recovery.
- Human review before authorization.
- Explicit stopping conditions.

The recovery demonstration uses a maximum of three
attempts and a sixty-second processing budget.

## 6. Model execution disclosure

The SQL replay uses a previously recorded Claude-generated
proposal.

A subsequent live Claude request encountered an HTTP 403
access restriction during demonstration preparation.

The replay demonstrates local database execution without
requesting a new model response.

Recovery proposals are predetermined and explicitly
identified as simulated. The agent loop, database execution
and financial verification operate through the implemented
system.

The human gate demonstration records a STOP decision.
No report is exported during that demonstration.

## 7. Financial evidence

| Experiment | Recorded result |
|---|---|
| Incorrect JOIN | $300.00 |
| Independent synthetic reference | $100.00 |
| Detected discrepancy | $200.00 |
| Corrected synthetic revenue | $100.00 |
| Public retail transaction rows | 541,909 |
| Eligible public invoices | 19,960 |
| Premature rounding discrepancy | £0.004 |
| Affected invoices | 4 |
| Remaining invoice discrepancies after recovery | 0 |

## 8. Evaluation and limitations

The frozen development evaluation recorded 20 correct
decisions from 20 cases.

The original held-out evaluation recorded 14 correct
decisions from 20 cases, equivalent to 70 percent.

The six disagreements between BLOCK and STOP remain
visible in the original evidence.

The evaluation uses small synthetic component datasets.
It does not establish general model accuracy or
production reliability.

## 9. Human responsibility

The project owner remains responsible for financial
definitions, reviewing discrepancies, assessing evidence
and authorizing consequential actions.

The release decision is NARROW.

CheckedSQL is intended for supervised educational
demonstrations. Production financial reporting and
external distribution are outside its approved scope.

## 10. Supporting documentation

- [Project overview](README.md)
- [Working artifact](packet/artifact.md)
- [Evidence register](packet/evidence.md)
- [Human approval gates](packet/gates.md)
- [Evaluation report](evaluation/REPORT.md)
- [Technical audit](packet/audit-note.md)
- [Owner sign-off](SIGN-OFF.md)
- [Reproduction record](STRANGER-RUN.md)
- [Sources and AI contributions](SOURCES.md)

## 11. Production disclosure

Brutalist and Remotion supported animated explanations.
FFmpeg supported video processing and audio synchronization.

ChatGPT assisted with presentation code, scene planning,
narration drafting and production commands.

The project owner provided the recorded narration,
executed the demonstrations and reviewed the final video.

## 12. Reproducing the terminal demonstrations

Run these commands from the project directory after
installing the dependencies described in README.md.

### Recorded SQL proposal replay

    python3 -B -m scripts.demo_replay

This demonstration reuses a historical SQL proposal,
checks its recorded fingerprint, performs restricted
DuckDB execution and compares the result against
the independent financial reference.

It also demonstrates rejection of a DELETE statement.

### Bounded financial recovery

    python3 -B -m scripts.demo_recovery

The model proposals are simulated. The agent loop,
financial verification and DuckDB execution use
the implemented project components.

### Interactive human gate

    python3 -B -m scripts.human_gate

The reviewer can examine the proposal and select
an appropriate decision.

The recorded demonstration uses STOP without
performing a report export.

Interactive decisions create local runtime records.
Use a separate working copy when reproducing the
demonstration.
