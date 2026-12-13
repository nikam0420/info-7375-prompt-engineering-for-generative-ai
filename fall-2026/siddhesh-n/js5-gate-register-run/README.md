# Job-Search Agent 5 — The gate, the register and the supervised run

INFO 7375 · Siddhesh Nikam · December 13, 2026

**Recommendation: narrow use to discovery and review.** Morgan, a fictional early-career candidate, needs a manageable list of US data roles. The review reduced 15 leads to three, but two required at least five years of experience and one needed clarification. No real posting received approval. The separate synthetic experiment tested whether a changed posting could reuse a prior approval.

## Verify the submission offline

Run these commands from the extracted ZIP root or the repository folder
`fall-2026/siddhesh-n/js5-gate-register-run/`. The recorded environment was macOS, Python 3.12.2, Git 2.46.0 and Claude Code 2.1.308. Python uses the standard library. Claude Code was used for static review only. Apple Numbers was used to edit the review worksheet.

```sh
python3 --version
python3 -B -m unittest discover -s tests -v
python3 -B check_links.py
cat evidence/gate-tests-verified.txt
cat evidence/controlled-failure/failure-result.json
cat evidence/controlled-failure/independent-check.json
cat evidence/controlled-failure/recovery.json
```

The recorded gate run passed 15 tests. Check the current run against the [dated test log](evidence/gate-tests-verified.txt). The link checker checks local file existence and size. It cannot verify the document contents, whether required files are missing or whether linked records support the text.

## Results and evidence

| Stage | Observed result | Record |
|---|---|---|
| Collection | 731 Stripe and 179 Airbnb postings | [Collection report](evidence/collection-20261213T174910010399Z.json) |
| JS4 baseline | 895 skipped, 15 retained and 0 deferred out of 910. Skip rate 98.35%. | [Selected evaluation](evidence/baseline-20261213T175200759970Z.json) |
| Worksheet | 14 agreements, 2 SKIP/KEEP and 4 SKIP/DEFER differences | [Comparison](evidence/human_comparison.json) |
| Refinement | 10 additional skips, 2 deferrals and 3 review candidates | [Rule outcomes](evidence/refined-shortlist.json) |
| Source check | Three Stripe records checked against the board | [Verification](evidence/real-job-verification.json) |
| Supervised screening | Two refusals and one deferral | [Decisions](evidence/supervised-review.json) |

The [sample manifest](evidence/sample_manifest.json) identifies the baseline used for the worksheet. All 20 sampled jobs were baseline skips. The 70% agreement rate (Wilson 95% interval 48.10%–85.45%) cannot estimate the quality of retained jobs. ChatGPT suggested labels and wording. The worksheet is AI-assisted and cannot serve as independent ground truth. The interval does not account for labeling bias.

Rules tuned after inspecting this same intake reduced the immediate queue by 80% (15 to 3). This measures workload. Accuracy on unseen postings remains unknown. Authorization was unverified. The real review script only offered refusal, deferral or escalation, so zero approvals cannot establish that every candidate was unsuitable.

## What the gate demonstrated

The [approval policy](APPROVAL.md) limits local review to five items and expires proposals 24 hours after creation. The [gate](gate.py) checks a SHA-256 digest of the ordered proposal, scope and expiry. It trusts the terminal operator and supplied status fields. It does not authenticate identities or independently verify eligibility.

In the [synthetic experiment](evidence/controlled-failure/failure-result.json), TEST-101 changed from two to seven years of experience with the same ID. The saved approval failed the fingerprint check. The [field comparison](evidence/controlled-failure/independent-check.json) and [reviewed recovery](evidence/controlled-failure/recovery.json) are separate records. The original mutation and report were produced through Terminal commands. To exercise the stale-approval rule without changing saved evidence, run the test suite above and inspect test_03_stale_approval_refused.

Commit ad70271c contained an incomplete premortem. Commit 0b9304f1 restored the recovered text. The [backup metadata](evidence/premortem-recovery/recovery-metadata.json) records an earlier modification time. This alone cannot prove when the prediction was written.

## Optional fresh collection and review

Use a disposable copy. Preserve the submitted evidence. The following commands create a separate directory containing only the Python scripts and empty output directories. Use only permitted public endpoints under the [register](REGISTER.md).

```sh
run_dir=$(mktemp -d)
cp ./*.py "$run_dir/"
cd "$run_dir"
mkdir evidence packet
python3 -B collect.py
python3 -B evaluate.py
python3 -B blind_sample.py
```

Stop if collection fails. Complete the new evidence/human_review.csv with KEEP, SKIP or DEFER and a reason per row. Preserve the IDs, headers and CSV format. Then run each command separately and check its output before continuing.

```sh
python3 -B compare_review.py
python3 -B refine_shortlist.py
python3 -B verify_real_jobs.py
python3 -B supervised_review.py
```

Collection, evaluation and verification require network access. Fresh results can differ. Verification expects one to five Stripe candidates. Stop if the scope changes. The saved metadata omits full descriptions, so the original live scoring cannot be reproduced from the ZIP alone. No login, application or outreach is authorized.

## Chapter 15 packet

[Brief](packet/brief.md) · [Data boundary](packet/data-boundary.md) · [Action surface](packet/action-surface-map.md) · [Plan](packet/plan.md) · [Gates](packet/gates.md) · [Premortem](packet/premortem.md) · [Evidence](packet/evidence.md) · [Artifact](packet/artifact.md) · [Audit note](packet/audit-note.md) · [Transfer reflection](packet/transfer-reflection.md)

[Sources and assistance](SOURCES.md) · [Frictional log](FRICTIONAL.md) · [Sign-off](SIGN-OFF.md)

## Post-audit improvements

The initial implementation passed 15 automated tests.

Following Claude Code review, five additional tests
were introduced to investigate scope enforcement,
evidence integrity, ambiguous experience requirements,
real-posting deferral and batch decision consistency.

The revised implementation passed all 20 automated tests.

The original synthetic experiment was also reproduced
using the recorded approval time.

### Additional verification commands

    python3 -B -m unittest discover -s tests -v
    python3 -B check_links.py

The following scripts regenerate derived evidence.
Run them in a separate copy to preserve original records.

    python3 -B replay_failure.py
    python3 -B independent_audit.py
    python3 -B verify_f12.py
    python3 -B extend_evidence.py

### Post-audit evidence

- [Scope validation](evidence/audit/scope-validation.txt)
- [Independent structural audit](evidence/independent-audit.json)
- [Controlled failure replay](evidence/failure-replay.json)
- [Evidence consistency check](evidence/audit/f12-verification.json)
- [Premortem recovery metadata](evidence/premortem-recovery/recovery-metadata.json)

The revised implementation conservatively defers real
approval until additional verification requirements are
satisfied. The recorded real-posting screening remains
separate from synthetic approval testing.
