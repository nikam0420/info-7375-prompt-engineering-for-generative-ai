# CheckedSQL — Reproducibility and Stranger-Run Report

## December 20, 2026 · Independent classmate review with AI-assisted setup

An INFO 7375 classmate who did not build CheckedSQL tested the published [December 19 version](https://github.com/nikam0420/info-7375-prompt-engineering-for-generative-ai/tree/8ab1f167db923775cfee2f00db9e0ce31af74e74/fall-2026/siddhesh-n/final-project) on a separate Mac. The participant is identified by role for privacy.

**Who ran what.** At the classmate’s request, Claude Code used the Canvas and README instructions to set up fresh environments and run the offline checks. The classmate personally entered the gate responses, reviewed the proposal, approved it, exported it in a separate step and supplied usability observations. This demonstrates independent human use of the gate. Installation was AI-assisted.

**Setup and results.** A first attempt picked up a parent pytest configuration. The runner set it aside and repeated the checks outside that directory. Both the Python 3.12.16 GitHub clone and a Python 3.14.6 Git archive without Git metadata passed 151 tests. Both reproduced 20/20 development and 14/20 held-out decisions. The scripted recovery used real DuckDB execution. The runner did not test the Canvas ZIP directly. A subsequent ChatGPT-assisted comparison matched all 182 source hashes to the December 19 submission copy, excluding the MP4. See [selected evidence](evidence/stranger-run/summary.txt).

**Where the classmate got stuck.** The classmate initially entered APPROVE in the role field and closed that session before a decision was saved. On retry, the classmate entered `project_owner`, confirmed the $100 result and fingerprint, and chose APPROVE. Export required a separate decision ID. The classmate estimated 15–20 minutes including the retry. The classmate understood the $300 duplicate JOIN example and suggested clearer role guidance and a warning about the pauses.

**What changed.** The [README](README.md) now separates the role from the decision, explains demo pauses, shows a sparse clone, clarifies Python selection and describes test isolation. Immediate role validation and a project pytest configuration remain proposals. This update changes documentation only.

**Limits.** The runner did not try a new live model request, revocation, refusal, deferral or a second manual export. The self-declared role does not authenticate identity. The classmate has not retested these documentation changes. The following December 19 records describe the earlier status. Their pending entries apply to that date.

## 1. Verification status

| Verification activity | Status |
|---|---|
| Original development regression | Completed |
| Clean submission archive extraction | Completed |
| Fresh Python virtual environment | Completed |
| Separate dependency installation | Completed |
| Initial clean execution | Completed with four failures |
| Portability correction | Completed |
| Second clean execution | 151 tests passed |
| Independent stranger execution | Pending |
| Different physical computer | Pending |
| Independent usability feedback | Pending |

## 2. Owner disclosure

I have not yet had an independent person run this
project.

I performed a clean reproduction myself using a
fresh environment and installed the dependencies
separately.

I am documenting this as an owner-operated
reproduction.

Independent stranger-run verification remains pending.

Both clean executions were performed on the same
physical computer used during development.

## 3. Purpose

The purpose of this experiment was to investigate
whether CheckedSQL could execute from a clean
submission archive without depending on the original
development environment.

The experiment specifically investigated dependencies
that might be present on the developer's computer
but absent from an extracted submission ZIP.

## 4. Recorded environment

| Component | Recorded configuration |
|---|---|
| Operator | Project owner |
| Operating system | macOS |
| Python | 3.12.2 |
| pytest | 9.2.0 |
| DuckDB | 2.0.1 |
| SQLGlot | 30.41.0 |
| Environment | Newly created Python virtual environment |
| Installation source | Version-pinned requirements.txt |
| Git metadata inside archive | Excluded |
| Original virtual environment | Excluded |
| Private working directory | Excluded |

## 5. Reproduction procedure

The following procedure was used.

1. Confirm the project working tree was clean.
2. Identify the committed project revision.
3. Export the project directory using Git archive.
4. Extract the archive into a separate temporary directory.
5. Check the presence of required project files.
6. Confirm the absence of the original private directory.
7. Confirm the absence of Git repository metadata.
8. Create a fresh Python virtual environment.
9. Install dependencies from requirements.txt.
10. Check the installed dependency consistency.
11. Execute the complete regression suite.
12. Preserve the original unsuccessful result.
13. Investigate the observed failures.
14. Commit the implementation correction.
15. Create another clean archive.
16. Repeat installation and regression testing.

The original unsuccessful execution was retained
as evidence of the reproduction process.

## 6. Initial reproduction failure

The original development environment passed
151 automated tests.

The first clean archive produced four failures.

| Measurement | Initial result |
|---|---:|
| Total tests | 151 |
| Passed | 147 |
| Failed | 4 |
| Pass rate | 97.35% |
| Duration | 16.23 seconds |
| Exit status | 1 |

### Affected tests

- test_correct_amount_accepted
- test_overstatement_detected
- test_understatement_detected
- test_one_cent_error_detected

The changed-source rejection test continued to pass.

### Observed error

    git rev-parse HEAD

The Git revision lookup returned exit status 128.

The extracted archive did not contain the Git metadata
required by the original implementation.

[Original reproduction evidence](evidence/reproducibility/clean-run-before.json)

## 7. Root cause and correction

The independent financial verification script required
a Git commit identifier while constructing execution
metadata.

This dependency interrupted financial verification
when the project was executed outside its original
repository.

The implementation was revised to retrieve the Git
revision when available.

An unavailable revision can be represented using
a null metadata value.

The existing financial verification tests were
preserved.

No replacement Git repository was created inside
the extracted submission archive.

### Relevant implementation

- [Independent financial check](scripts/independent_check.py)
- [Independent control tests](tests/test_independent_controls.py)

## 8. Corrected clean execution

A second clean archive was generated after the
implementation correction.

A separate Python environment was created.

The dependencies were installed successfully.

The dependency consistency check reported no
broken requirements.

The five affected financial control tests passed.

The complete regression suite also passed.

| Measurement | Before | After |
|---|---:|---:|
| Total tests | 151 | 151 |
| Passed tests | 147 | 151 |
| Failed tests | 4 | 0 |
| Pass rate | 97.35% | 100% |
| Execution time | 16.23s | 15.76s |
| Financial controls | 1/5 | 5/5 |
| Exit status | 1 | 0 |

The measured pass-rate improvement was
2.65 percentage points.

Execution durations are individual observations.
No performance improvement claim is made.

[Corrected reproduction evidence](evidence/reproducibility/clean-run-after.json)

## 9. Instructions for an independent reviewer

### Prerequisites

- A compatible Python installation.
- Terminal access.
- Internet access for initial package installation.
- The extracted CheckedSQL submission directory.

The recorded development environment used Python 3.12.2.

### Step 1 — Create a fresh environment

Run from the extracted final-project directory.

    python3 -m venv .venv
    source .venv/bin/activate

### Step 2 — Install dependencies

    python3 -m pip install -r requirements.txt
    python3 -m pip check

### Step 3 — Run the full regression suite

    python3 -B -m pytest tests/ -q

Expected recorded milestone:

    151 passed

### Step 4 — Run the financial verification tests

    python3 -B -m pytest tests/test_independent_controls.py -v

Expected recorded milestone:

    5 passed

### Step 5 — Verify the synthetic calculation

    python3 -B -c "from src.reference import calculate_reference; print(calculate_reference())"

Expected financial values:

- Eligible order count: 1
- Order identifier: 101
- Revenue: 10000 cents
- Display revenue: $100.00

### Step 6 — Inspect bounded agent behavior

    python3 -B -m pytest tests/test_agent.py -v

These tests use simulated model responses.

A new live Claude request is unnecessary for the
offline regression demonstration.

### Step 7 — Inspect the recorded agent run

Review the existing historical model evidence.

- [Live agent execution](evidence/agent-runs/live-bcda71e2-4b8f-4830-9fea-875d3da34606.json)
- [Human approval](evidence/approvals/live-end-to-end.json)
- [Released demonstration report](evidence/approvals/live-exported-report.json)

The reviewer should avoid reusing historical approvals.

## 10. Independent reviewer feedback protocol

When an independent reviewer becomes available,
the reviewer should attempt the documented setup
without intervention from the project owner.

The following information should be collected:

- Review date.
- Operating system.
- Python version.
- Submission archive fingerprint.
- Whether installation succeeded.
- Whether all tests passed.
- Time required to complete the setup.
- Instructions that were confusing.
- Errors or missing dependencies.
- Assistance requested from the owner.
- Whether the financial demonstration was understandable.
- Suggested improvements.

No personally identifying information is required
to report technical feedback unless the reviewer
consents to attribution.

## 11. Independent stranger-run record

| Field | Recorded value |
|---|---|
| Independent reviewer | Pending |
| Independent execution date | Pending |
| Separate-machine operating system | Pending |
| Installation outcome | Pending |
| Independent test count | Pending |
| Independent reproduction duration | Pending |
| Usability observations | Pending |
| Owner assistance required | Pending |

No independent reviewer outcome is claimed.

## 12. Remaining reproducibility limitations

The successful owner-operated reproduction establishes
that the tested offline regression suite passed from
a fresh archive on the recorded computer.

It does not establish:

- Compatibility with every operating system.
- Independent usability by an unfamiliar reviewer.
- Availability of all future dependency versions.
- Reproduction of nondeterministic model responses.
- Independent financial correctness.
- Production security.
- Reproduction of all private-data experiments.

Some additional experiment scripts require Git
history or original locally retained inputs.

The historical public dataset replay has separate
source and provenance requirements.

## 13. Future improvements

I would improve reproducibility by introducing:

- Automated clean-archive regression testing.
- Additional operating-system test coverage.
- Automated dependency integrity checks.
- Explicit separation of optional Git metadata.
- An independent reviewer execution protocol.
- A dedicated offline demonstration command.
- Independent usability observations.

## 14. Related documentation

- [Project README](README.md)
- [Working artifact](packet/artifact.md)
- [Evidence register](packet/evidence.md)
- [Development reflections](FRICTIONAL.md)
- [Technical audit](packet/audit-note.md)
- [Source disclosure](SOURCES.md)

## 15. AI assistance and accountability

ChatGPT assisted with designing the clean execution
procedure, diagnosing the portability defect,
implementing the correction, preparing evidence
and drafting this report.

The project owner executed the recorded terminal
commands and supplied the observed results.

No independent stranger-run completion is claimed.

## 16. Recorded reproduction provenance

Corrected snapshot commit:

`536261d60646992f56a50143502d54d14bfef502`

Corrected snapshot SHA-256:

`055ede9a5dc72add27502e57b34a44f1248f95181ab7a71d5f24edfe4b3a00bf`

Recorded evidence checks passed: 13/13

Document prepared (UTC): 2026-12-19T16:14:04.333296+00:00

---

## Additional AI-assisted Linux reproduction

### Purpose

Following the owner-operated macOS reproduction,
the sanitized project review archive was uploaded
to ChatGPT for separate technical inspection and
test execution.

### Reproduction identity

- Execution operator: ChatGPT coding environment.
- Environment: Separate Linux execution environment.
- Python version: 3.12.16.
- Input archive: `CheckedSQL-Final-Review.zip`.
- Archive files: 171.
- Execution date: December 19, 2026.
- Independent human participant: None.

This reproduction was performed using AI assistance.
It is additional technical evidence and does not
satisfy the independent human stranger-run definition
by itself.

### Procedure

The review archive was extracted into a separate
workspace.

A fresh Python virtual environment was created and
the submitted requirements were installed.

The equivalent project-level commands were:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m pip check
python3 -B -m pytest tests/ -q
```

### Observed results

| Check | Observed result |
|---|---|
| Archive integrity | Passed |
| Number of archived files | 171 |
| Dependency installation | Successful |
| Dependency compatibility | No broken requirements |
| Automated regression tests | 151 passed |
| Complete test duration | 23.20 seconds |
| Independent synthetic reference | 100.00 USD |
| Packet documents | 10 |
| Packet local link targets | 153 existing targets |
| Project Markdown local link targets | 373 existing targets |
| Sanitized evidence fingerprints | 24 matched |
| Recorded owner audit judgments | 19 |

The complete test output reported:

```text
151 passed in 23.20s
```

### Additional control exercise

In an isolated copy, ChatGPT exercised the interactive
human approval workflow using a test STOP decision.

The application recorded the STOP decision and
reported that no report had been exported.

This exercise did not authorize a financial action.

### Interpretation

The reproduction provides evidence that the uploaded
archive could install its dependencies and execute
its automated suite in a separate operating-system
environment.

The historical link counts refer to the specific
review archive. Subsequent documentation additions
may change those counts.

### Limitations

- An AI coding environment performed this reproduction.
- No independent human evaluated the README.
- The sanitized review archive preceded subsequent
  live-run error-handling and documentation changes.
- The complete private development history was absent.
- The live Claude integration was not independently
  authenticated during this reproduction.
- The private public-data workbook was unavailable.
- The original live Claude responses were not regenerated.
- The review did not establish production security.
- The review did not establish general financial accuracy.
- Local link existence was checked separately from
  the factual meaning of every linked claim.

### Independent human reproduction status

Independent human stranger-run confirmation remains
pending.

The owner-operated clean reproduction and this
AI-assisted Linux reproduction are reported
separately to avoid overstating their independence.

### Evidence source and authorship

This section derives from the ChatGPT-assisted
technical review of the uploaded sanitized archive
and the observed execution output.

ChatGPT assisted with preparing this disclosure.
The original review conversation is retained privately
and is excluded from the project distribution.

Documentation timestamp (UTC): 2026-12-19T18:48:50.638418+00:00

## Final owner-operated GitHub clone reproduction

### Purpose

After publishing the sanitized CheckedSQL implementation
to GitHub, I performed an additional reproduction using
a separate clone and a newly created Python virtual
environment.

This exercise checked whether the published project
could run independently of my original development
directory and its existing virtual environment.

### Reproduction identity

| Property | Recorded value |
|---|---|
| Operator | Siddhesh Vilas Nikam |
| Relationship | Project owner and developer |
| Date | December 19, 2026 |
| Environment | macOS |
| Python | 3.12.2 |
| pytest | 9.2.0 |
| Branch | siddhesh-n-final-public |
| Tracked project files | 176 |
| Independent human reviewer | Pending |

Tested implementation commit:

    8516fd8f3f6ffb0a8fde132c83eb5cf0523cdfe4

[View the tested implementation](https://github.com/nikam0420/info-7375-prompt-engineering-for-generative-ai/tree/8516fd8f3f6ffb0a8fde132c83eb5cf0523cdfe4/fall-2026/siddhesh-n/final-project)

### Reproduction procedure

I downloaded the published branch using a fresh
GitHub clone with sparse checkout, entered the
final-project directory and created a new virtual
environment.

The following commands were used to install and
exercise the local implementation.

    python3 -m venv .venv
    source .venv/bin/activate
    python3 -m pip install -r requirements.txt
    python3 -m pip check
    python3 -B -m pytest tests/ -q
    python3 -B -m scripts.demo_replay
    python3 -B -m scripts.demo_recovery

### Observed regression results

| Measurement | Result |
|---|---|
| Dependency installation | Successful |
| Dependency compatibility | No broken requirements |
| Automated tests passed | 151 |
| Automated tests failed | 0 |
| Test execution time | 16.42 seconds |
| Test exit status | 0 |
| Final Git working tree | Clean |

### Recorded SQL proposal replay

The replay executed the previously recorded SQL
proposal against the synthetic financial dataset.

| Measurement | Observed result |
|---|---|
| SQL revenue | $100.00 |
| Independent reference | $100.00 |
| Absolute discrepancy | $0.00 |
| Order-level match | True |
| DELETE permission | BLOCK |
| DELETE executed | False |
| Automatic approval | False |
| Report exported | False |

### Agent recovery demonstration

The recovery experiment supplied predetermined model
proposals to the implemented agent loop.

The first proposal introduced duplicate revenue through
an incorrect JOIN. Financial verification identified
the discrepancy and supplied corrective feedback.

The corrected proposal passed reconciliation.

| Measurement | Observed result |
|---|---|
| Attempts used | 2 of 3 |
| Corrected revenue | $100.00 |
| Independent reference | $100.00 |
| Final absolute difference | $0.00 |
| Final agent status | HUMAN_REVIEW |
| Approved | False |
| Export performed | False |
| Model proposals | Simulated |
| New live Claude request | No |

### Preserved execution records

- [Fresh-clone regression output](docs/fresh-clone/fresh-clone-tests.txt)
- [SQL replay output](docs/fresh-clone/fresh-clone-replay.txt)
- [Recovery demonstration output](docs/fresh-clone/fresh-clone-recovery.txt)
- [Reproduction fingerprints](docs/fresh-clone/manifest.json)

### Remaining verification limitations

I performed this reproduction myself on the same
physical computer used during development.

The fresh clone and separate virtual environment
reduced dependence on existing project files and
installed Python packages.

The reproduction did not establish installation
success for an unfamiliar human operator, unrestricted
cross-platform compatibility or continuing access
to the Claude service.

The original clean archive failure and its subsequent
correction remain documented in this record.

Independent human stranger-run verification remains
pending. This owner-operated reproduction follows the
alternative procedure described in the assignment.

The tested commit identifies the implementation used
during reproduction. Subsequent documentation commits
may preserve these results without changing the
implementation.

### AI assistance

ChatGPT assisted with preparing terminal commands,
organizing the reproduction evidence and drafting
this documentation.

I executed the fresh GitHub clone, dependency
installation, regression tests and demonstrations.

## Later AI-assisted verification

In a separate Linux Python 3.12 environment, ChatGPT installed the pinned dependencies and ran the suite from an extracted copy of the December 19 submission. All 151 tests passed. The recorded SQL replay blocked DELETE and the simulated recovery reached HUMAN_REVIEW without export. On the revised package, the offline component rerun reproduced the original 20/20 and 14/20 decision counts. No new Claude generation was requested. This was an automated check on previously seen cases. The independent human test remains outstanding.
