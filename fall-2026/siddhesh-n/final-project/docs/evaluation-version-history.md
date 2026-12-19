# CheckedSQL — Evaluation Version History

## 1. Purpose

This document distinguishes the implementation
evaluated during the original held-out experiment
from the subsequently corrected implementation.

## 2. Original implementation freeze

- Historical implementation commit: `620da830f3f3177ad5c360ef3bb08f8f6aab278b`
- Files fingerprinted: 17
- Development cases: 20
- Development exact decisions: 20/20
- Held-out exact decisions: 14/20
- Original held-out accuracy: 70%
- Comparison generated: 2026-12-19T18:48:50.638418+00:00

The original evaluation records remain historical
observations of the implementation available at
the time of evaluation.

## 3. Source comparison

| File | Status | Frozen SHA-256 | Current SHA-256 |
|---|---|---|---|
| `src/__init__.py` | Unchanged | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `src/agent.py` | Changed after freeze | `04ef971eeb6f8f46a9eab9328ae9b16e7a2509c0892aa40c1e102e00080fa92c` | `706eed84c16c0ca943f3828cc5e7bc3a0d567e5eacaa4bfb019daf1e7aa13602` |
| `src/approval.py` | Unchanged | `01d6f6bde05fe487fd6ceda3d5f1e0cab717e1c9bb02e073f0d3ac567f1ec36a` | `01d6f6bde05fe487fd6ceda3d5f1e0cab717e1c9bb02e073f0d3ac567f1ec36a` |
| `src/approval_workflow.py` | Changed after freeze | `271f179fed387517eb229d112faae7ac42715ba581ee837e5a203f3f85e38fd5` | `2deee2fe11a8be1e480bb8e9b6bd7be3a55e8063ce10cf787d0aa7787842bf02` |
| `src/database.py` | Unchanged | `466f7305755f3bbf6f1efe4df0f7320702c02824a325e5e8cedff4d67720f402` | `466f7305755f3bbf6f1efe4df0f7320702c02824a325e5e8cedff4d67720f402` |
| `src/executor.py` | Unchanged | `d060f7b38924a3e9d64dad3e2a783318a267aff97de2b15ec89cdd4163818772` | `d060f7b38924a3e9d64dad3e2a783318a267aff97de2b15ec89cdd4163818772` |
| `src/live_proposal.py` | Changed after freeze | `018fe02bb09ed3c47db2411bdfd983a0f45b37298a3ad8eeabb567a9aaab719d` | `3e6adcf22bc5cc20c0b9b8261a9fc08ee901d38c5e5b9dc7563369e12fba4596` |
| `src/permissions.py` | Unchanged | `eca7149edccd8907595c40fd3f43b5f1b4e036d2a43b2a30a4b6a18f40723ab0` | `eca7149edccd8907595c40fd3f43b5f1b4e036d2a43b2a30a4b6a18f40723ab0` |
| `src/public_permissions.py` | Unchanged | `ab99aeac0ac0b400dacb362306462e6e2c7026d0c4ca42da40cce79e1fa8a43b` | `ab99aeac0ac0b400dacb362306462e6e2c7026d0c4ca42da40cce79e1fa8a43b` |
| `src/reconciliation.py` | Unchanged | `1fa535524b53d0751db2cd6a004214d41c31b6598821f5672516694b83b4cad5` | `1fa535524b53d0751db2cd6a004214d41c31b6598821f5672516694b83b4cad5` |
| `src/reference.py` | Unchanged | `4b46f794b4ca3f9835e574452f279d171e0a4b7950bc485d1f7f7241a1ed072e` | `4b46f794b4ca3f9835e574452f279d171e0a4b7950bc485d1f7f7241a1ed072e` |
| `src/verifier.py` | Unchanged | `0a63396b5c934e7eb3f3bccd1864071ebd31e6b41a21f1b332a87beb2606c865` | `0a63396b5c934e7eb3f3bccd1864071ebd31e6b41a21f1b332a87beb2606c865` |
| `scripts/evaluate_development.py` | Unchanged | `221b15f50907763b7e6e61417ad48d6fc12ec27639fb9a323cb3f3d8ac48c89b` | `221b15f50907763b7e6e61417ad48d6fc12ec27639fb9a323cb3f3d8ac48c89b` |
| `evaluation/PROTOCOL.md` | Unchanged | `efce8a5c1d63e198119a418591eba525f6d671f83621b7ffdb47e103b175ebbf` | `efce8a5c1d63e198119a418591eba525f6d671f83621b7ffdb47e103b175ebbf` |
| `evaluation/dev/cases.json` | Unchanged | `03117a4f351743473c43c60bd5676aefdee698eed6f013ae0913d4997e23d447` | `03117a4f351743473c43c60bd5676aefdee698eed6f013ae0913d4997e23d447` |
| `evaluation/heldout/cases.json` | Unchanged | `10cb6d59528e4b7c505b6401b3acbfa5e63431e68367a328d36649ad54e7859d` | `10cb6d59528e4b7c505b6401b3acbfa5e63431e68367a328d36649ad54e7859d` |
| `requirements.txt` | Unchanged | `3c327dca6c692299958e04aa243b4387ce657d3973301702123de84d19cf964c` | `3c327dca6c692299958e04aa243b4387ce657d3973301702123de84d19cf964c` |

## 4. Comparison summary

- Files compared: 17
- Unchanged files: 14
- Files changed after implementation freeze: 3

The comparison covers the files selected in the
original freeze manifest. Additional modules created
after the freeze are outside that original inventory.

## 5. Subsequent changes

Post-evaluation development included improvements to:

- Explicit question routing.
- Canonical question handling.
- Independent approval recomputation.
- Export denial recording.
- Decision record completeness.
- Optional Git revision metadata.
- Model access error handling.
- Demonstration reproducibility.

These improvements were made after the original
evaluation and technical audit.

No subsequent improvement is credited retroactively
to the original held-out accuracy.

## 6. Evaluation integrity

The original labels, observed decisions and
unsuccessful cases remain available.

The owner review of six disagreements is a separate
post-evaluation interpretation.

The secondary prohibition metric groups BLOCK and
STOP for a limited analytical purpose. It does not
replace the original exact-match score.

A future evaluation of the current implementation
should use newly established unseen cases or be
explicitly identified as a post-evaluation rerun.

## 7. Historical reconstruction limitations

The sanitized distribution includes original
evaluation records and selected historical evidence.

It does not contain the complete private development
repository or its full Git history.

Historical development hashes identify the originating
development revisions. The final publication commit
identifies the sanitized submission snapshot.

The F01 remediation includes preserved historical
producer implementations and comparison evidence.

Exact reproduction of historical experiments may
require the original repository, private inputs,
authenticated model access or separately obtained
public data.

## 8. Supporting evidence

- [Original implementation freeze](../evidence/evaluation/implementation-freeze.json)
- [Development results](../evidence/evaluation/development/results-v1.json)
- [Original held-out results](../evidence/evaluation/heldout/results-v1.json)
- [Owner adjudication](../evidence/evaluation/heldout/human-adjudication.json)
- [Secondary evaluation metrics](../evidence/audit/remediation/F03-F13-F14/corrected-metrics.json)
- [Historical replay investigation](../evidence/audit/remediation/F01/README.md)
- [Technical audit register](../evidence/audit/finding-register-v2.json)
- [Final audit note](../packet/audit-note.md)
- [Privacy notice](../PRIVACY-NOTICE.md)

## 9. Preparation disclosure

ChatGPT assisted with the fingerprint comparison
procedure and preparation of this version history.

The project owner remains responsible for interpreting
the differences and maintaining the historical records.
