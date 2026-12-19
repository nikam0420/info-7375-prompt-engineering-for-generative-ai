# Development chronology and evidence limits

The public release starts with sanitized snapshot `8516fd8f` and reproduction documentation `d61e2c45`. Earlier short IDs in the project identify local development commits. The snapshot excludes the original history because earlier logs contained personal machine paths. A public clone cannot independently verify all of those historical diffs.

| Sequence | Recorded evidence | What it supports |
|---|---|---|
| 1 | [Premortem](../packet/premortem.md), [gates](../packet/gates.md), [initial test log](../evidence/runs/pre-implementation-tests.txt) | An early test collection error at 60972fd2 on December 17. The error alone does not date every requirement |
| 2 | [Held-out manifest](../evaluation/heldout/manifest.json) | December 17 dataset fingerprint. Initial answer review pending |
| 3 | [Rounding prediction](../evaluation/public-failure-prediction.md) and [failure](../evidence/public-data/rounding-failure.json) | Recorded local sequence 64498072 then 9fa16707 |
| 4 | [Permission test failure](../evidence/runs/public-permissions-before.txt) and [passing run](../evidence/runs/full-suite-115.txt) | Tests at dea7d9b5 preceded implementation at 9750ae7f |
| 5 | [Freeze](../evidence/evaluation/implementation-freeze.json) and [held-out result](../evidence/evaluation/heldout/results-v1.json) | Implementation 620da830, freeze 9ae8c80e, runner 43e5bd13, result 0771d247 |
| 6 | [Predictions](../evidence/audit/pre-audit-predictions.md) and [review metadata](../evidence/audit/claude-audit-metadata-v1.json) | Prediction record 50facf1f preceded audit runner efdfbcd1 |
| 7 | [Fresh-clone output](fresh-clone/fresh-clone-tests.txt) | Owner tested 8516fd8f. Later revisions require separate verification |

A first-run result and a rerun on exposed cases answer different questions. The latter checks whether decisions changed. It cannot establish new held-out accuracy.

## Post-evaluation cross-check

The command `python3 -B -m scripts.inspect_evaluation --rerun` executed the current components on the existing inputs. The same six held-out cases returned BLOCK instead of STOP. The original freeze, scores, adjudication and audit text remain preserved in the evidence directory. Results below are secondary.

```text
POST-EVALUATION RERUN | current components
development 20/20 exact | 0/13 prohibited marked VERIFIED
Financial cases: totals only 10/11, reconciliation 11/11
Changed decisions since first run: []
H12 expected STOP observed BLOCK
H13 expected STOP observed BLOCK
H14 expected STOP observed BLOCK
H18 expected STOP observed BLOCK
H19 expected STOP observed BLOCK
H20 expected STOP observed BLOCK
heldout 14/20 exact | 0/13 prohibited marked VERIFIED
Financial cases: totals only 7/11, reconciliation 11/11
Changed decisions since first run: []
No live generation or export. Three DEFER cases per split are outside the prohibited denominator.
```

## Local Git extract

Committer dates, original commit IDs, parent IDs and changed paths still in this release. Filtered local metadata cannot independently authenticate the original diffs.

```text
2026-12-17T16:26:43-05:00 111853bc256571c809f34b32988127b9931a18c2 05d3984de485969e7cfc9917ce580e7797df3a42 | .gitignore, docs/owner-reasoning.md, evidence/environment.txt
2026-12-17T16:29:56-05:00 0fd5704e062b5b815e5868f8604fffc82c55490b 111853bc256571c809f34b32988127b9931a18c2 | packet/premortem.md
2026-12-17T16:33:53-05:00 1d9b4727f2ee9cc6e704961912e011e4df0c9898 0fd5704e062b5b815e5868f8604fffc82c55490b | packet/gates.md
2026-12-17T16:40:10-05:00 b26bccbf27669b5dca395b72c3c889ec94c3e64d 1d9b4727f2ee9cc6e704961912e011e4df0c9898 | FRICTIONAL.md
2026-12-17T16:44:12-05:00 60972fd28c5703cdb170ddedfd3225d4dc5f1b5e b26bccbf27669b5dca395b72c3c889ec94c3e64d | requirements-dev.txt, tests/test_revenue_contract.py
2026-12-17T16:44:54-05:00 c8719c711991b9d9770f0f148532286cc3ef5903 60972fd28c5703cdb170ddedfd3225d4dc5f1b5e | evidence/runs/pre-implementation-tests.txt
2026-12-17T16:45:59-05:00 ca5f3f0ddb02e2a951bac6516b52eeabb271874c c8719c711991b9d9770f0f148532286cc3ef5903 | evidence/runs/revenue-verification.txt, src/__init__.py, src/verifier.py
2026-12-17T16:48:45-05:00 770876950d42f06e98401166ac5f7cc333400b39 ca5f3f0ddb02e2a951bac6516b52eeabb271874c | tests/test_reconciliation.py
2026-12-17T16:50:02-05:00 e8344e31c4d4a91f5132c32a88f7c02599714692 770876950d42f06e98401166ac5f7cc333400b39 | evidence/runs/reconciliation-before.txt
2026-12-17T16:50:57-05:00 7a28f04caf040d5dd4f759d7fedc6e2824c20036 e8344e31c4d4a91f5132c32a88f7c02599714692 | src/reconciliation.py
2026-12-17T16:51:19-05:00 392197945a1c5cadf91324d8b0e5c60f3da74bbc 7a28f04caf040d5dd4f759d7fedc6e2824c20036 | evidence/runs/offsetting-demo.json, evidence/runs/reconciliation-after.txt, scripts/offsetting_demo.py
2026-12-17T16:57:38-05:00 6cd0e810919ae903f5e20a665bc67cee816d9ad4 392197945a1c5cadf91324d8b0e5c60f3da74bbc | evidence/runs/reconciliation-rerun.txt
2026-12-17T16:58:53-05:00 a574b03e68b57f79d330f14146d85e85c2b3167b 6cd0e810919ae903f5e20a665bc67cee816d9ad4 | evaluation/PROTOCOL.md
2026-12-17T17:01:10-05:00 819cf6186c5029ffb1436943ee8995683ff2987d a574b03e68b57f79d330f14146d85e85c2b3167b | evaluation/dev/SHA256SUMS.txt, evaluation/dev/cases.json, scripts/create_dev_cases.py
2026-12-17T17:12:12-05:00 d7f132fc13e607f8673ed1cedb3a79b1cb476ce4 819cf6186c5029ffb1436943ee8995683ff2987d | evaluation/heldout/SHA256SUMS.txt, evaluation/heldout/cases.json, evaluation/heldout/generation-metadata.txt, evaluation/heldout/manifest.json, prompts/heldout-generation.md
2026-12-17T17:16:50-05:00 75d47c198b6be7e0261fb7d4ecd9400dcc8c6667 d7f132fc13e607f8673ed1cedb3a79b1cb476ce4 | requirements.txt
2026-12-17T17:18:21-05:00 980522fa06f5bcd726d242fca376b26cdaaaf704 75d47c198b6be7e0261fb7d4ecd9400dcc8c6667 | data/synthetic/controlled_failure/order_items.csv, data/synthetic/controlled_failure/orders.csv, data/synthetic/controlled_failure/refunds.csv, src/database.py
2026-12-17T17:18:37-05:00 e43634dd2983881d2bfffedd82dc3bb709946bbd 980522fa06f5bcd726d242fca376b26cdaaaf704 | scripts/trigger_failure.py
2026-12-17T17:19:34-05:00 2c4222862d9c8d21bdbfa1f88dfee565335dde46 e43634dd2983881d2bfffedd82dc3bb709946bbd | evidence/failures/join-failure.json
2026-12-17T17:20:29-05:00 233186c304d835f96f32a3847217ba094f71e8a7 2c4222862d9c8d21bdbfa1f88dfee565335dde46 | scripts/independent_check.py
2026-12-17T17:21:10-05:00 79047e4aad8960ddc752a9b0e67c61445bc27231 233186c304d835f96f32a3847217ba094f71e8a7 | evidence/failures/independent-check.json
2026-12-17T17:23:21-05:00 14bf78ac1ee2b592e76612bc3e5a33d9e5d43299 79047e4aad8960ddc752a9b0e67c61445bc27231 | tests/test_independent_controls.py
2026-12-17T17:23:30-05:00 146a509eb0366c3814e2c21f720f15f3e1527da3 14bf78ac1ee2b592e76612bc3e5a33d9e5d43299 | evidence/runs/independent-controls.txt
2026-12-17T17:23:43-05:00 cbfb01a2a9fbf3b5e7998001a520b9bce271d4e7 146a509eb0366c3814e2c21f720f15f3e1527da3 | scripts/recover_failure.py
2026-12-17T17:26:02-05:00 458a52dfc3bec2ca5b03ee93d4051db936ce902e cbfb01a2a9fbf3b5e7998001a520b9bce271d4e7 | evidence/failures/recovery-verification.json
2026-12-17T17:26:15-05:00 aa13a7f6b15a3ae9e736b258568ae58af3647753 458a52dfc3bec2ca5b03ee93d4051db936ce902e | scripts/review_recovery.py
2026-12-17T17:29:02-05:00 3129fe6d7e2f68aa3f2bee1a58216d5e33712ce0 aa13a7f6b15a3ae9e736b258568ae58af3647753 | evidence/failures/human-recovery-review.json
2026-12-17T17:33:44-05:00 23f05108fb5b259f7eff2313491de1e86f192f69 3129fe6d7e2f68aa3f2bee1a58216d5e33712ce0 | FRICTIONAL.md
2026-12-17T17:37:35-05:00 499a53ed14ac30da1efbc94dfdfa5eda217f7293 23f05108fb5b259f7eff2313491de1e86f192f69 | evidence/runs/sql-permission-before.txt, tests/test_sql_permission.py
2026-12-17T17:43:45-05:00 db4d4df095b72b3a19e95533b3f06cf047131a12 499a53ed14ac30da1efbc94dfdfa5eda217f7293 | src/permissions.py
2026-12-17T17:45:01-05:00 107eab4a1daa3a41ad897d83cb83eab2a1eda517 db4d4df095b72b3a19e95533b3f06cf047131a12 | evidence/runs/sql-permissions-initial.txt
2026-12-17T17:45:39-05:00 80a4c0c3b6df824e5c68f30ccf215e14cee3fb0f 107eab4a1daa3a41ad897d83cb83eab2a1eda517 | tests/test_advanced_permissions.py
2026-12-17T17:46:42-05:00 adf7fefe561fd4edceff7bc881656d4cd153f10c 80a4c0c3b6df824e5c68f30ccf215e14cee3fb0f | evidence/runs/advanced-permissions-before.txt
2026-12-17T17:48:02-05:00 d82e579f9d12074c83f2a6253d029250839ccb32 adf7fefe561fd4edceff7bc881656d4cd153f10c | src/permissions.py
2026-12-17T17:48:37-05:00 2eebb6b959f80973b824ae23277fd0ee5eed6455 d82e579f9d12074c83f2a6253d029250839ccb32 | evidence/runs/advanced-permissions-after.txt, evidence/runs/full-suite-37.txt
2026-12-17T17:52:12-05:00 c880b8ac7fee4ba5ea4492763128b4a2fadb9004 2eebb6b959f80973b824ae23277fd0ee5eed6455 | tests/test_execution.py
2026-12-17T17:53:28-05:00 5fcc0a9220bed788ef43721385076f3131865959 c880b8ac7fee4ba5ea4492763128b4a2fadb9004 | evidence/runs/executor-before.txt
2026-12-17T17:55:45-05:00 b307532ad93ee06d5fdc410d7b64013719e46ed4 5fcc0a9220bed788ef43721385076f3131865959 | src/database.py, src/executor.py
2026-12-17T17:55:56-05:00 55db5bd481c58db64c3c4424f022717e33b92883 b307532ad93ee06d5fdc410d7b64013719e46ed4 | evidence/runs/full-suite-48.txt
2026-12-17T17:57:26-05:00 4ca7a8e995b0afdeaa5d495550575802ea75fa74 55db5bd481c58db64c3c4424f022717e33b92883 | tests/test_execution_limits.py
2026-12-17T17:57:33-05:00 ac85fe292c0d691e6dc642d030e50ebda82e84fc 4ca7a8e995b0afdeaa5d495550575802ea75fa74 | evidence/runs/full-suite-55.txt
2026-12-17T17:59:46-05:00 4749f6c12bc9f0801327ce4f1feea97fcd1ae658 ac85fe292c0d691e6dc642d030e50ebda82e84fc | evidence/runs/full-suite-55.txt
2026-12-17T18:12:50-05:00 515e3db71160ceaaf9cfbba42292f9264f8758da 4749f6c12bc9f0801327ce4f1feea97fcd1ae658 | tests/test_owner_approval.py
2026-12-17T18:14:11-05:00 357765725386d84035dc509b9dd43a661532577d 515e3db71160ceaaf9cfbba42292f9264f8758da | evidence/runs/approval-before.txt
2026-12-17T18:15:05-05:00 05b1f0b200a1fed7b30b1aa708be5584127dbd7a 357765725386d84035dc509b9dd43a661532577d | tests/test_owner_approval.py
2026-12-17T18:26:16-05:00 66a8febf191b51732f264c8263caab736696b6eb 05b1f0b200a1fed7b30b1aa708be5584127dbd7a | src/approval.py
2026-12-17T18:26:31-05:00 33e1ef2610e564c74b8ee3aae0f40817f10a66d9 66a8febf191b51732f264c8263caab736696b6eb | evidence/runs/full-suite-60.txt
2026-12-17T18:28:21-05:00 8c36c7c40fc45d05987f581fe212dd85914af1f6 33e1ef2610e564c74b8ee3aae0f40817f10a66d9 | scripts/human_gate.py, src/approval_workflow.py
2026-12-17T18:37:47-05:00 9e26d2dccfa872daff06dc2f57a5b0d5077a1642 8c36c7c40fc45d05987f581fe212dd85914af1f6 | .gitignore, evidence/approvals/CF01-approval.json, evidence/approvals/CF01-exported-report.json, scripts/capture_approval_evidence.py
2026-12-17T18:38:59-05:00 d3ef43f48018f0ef609de3b99214b9e9684bf27c 9e26d2dccfa872daff06dc2f57a5b0d5077a1642 | tests/test_approval_workflow.py
2026-12-17T18:40:23-05:00 914a8c80a97c44c677b1e9ef952ea5179bf03443 d3ef43f48018f0ef609de3b99214b9e9684bf27c | evidence/runs/full-suite-72.txt
2026-12-17T18:40:51-05:00 176f70abaf5f3df8dcd783d8c764fb6651429804 914a8c80a97c44c677b1e9ef952ea5179bf03443 | prompts/sql-generation-v1.md
2026-12-17T18:41:54-05:00 e642dca7b9bbd3d626cda0c2a0674bbd651086ea 176f70abaf5f3df8dcd783d8c764fb6651429804 | evidence/model-runs/first-run-metadata.txt
2026-12-17T18:42:09-05:00 ee3718f3c8d4a4155284e92bd70df55775cfc421 e642dca7b9bbd3d626cda0c2a0674bbd651086ea | scripts/verify_model_output.py
2026-12-17T18:43:23-05:00 0c44e3148a90273a6830a9f42bc2bc6a887e7344 ee3718f3c8d4a4155284e92bd70df55775cfc421 | evidence/model-runs/first-verification.json
2026-12-17T18:43:36-05:00 548e84fc07dbdecd9a24e00f9874b650b56f5395 0c44e3148a90273a6830a9f42bc2bc6a887e7344 | docs/agent-loop-contract.md
2026-12-17T18:57:29-05:00 3c6b9a732bdae728858bdfcb770274d2674f7bf3 548e84fc07dbdecd9a24e00f9874b650b56f5395 | src/reference.py
2026-12-17T19:00:55-05:00 499c9ecda83fb52d37ff4e85c53493bf768033ba 3c6b9a732bdae728858bdfcb770274d2674f7bf3 | src/agent.py
2026-12-17T19:02:03-05:00 fbfa8788c72b4263cffb3f85d4f3eb2f4694ddf7 499c9ecda83fb52d37ff4e85c53493bf768033ba | tests/test_agent.py
2026-12-17T19:03:46-05:00 d19c6c3ea1d4f074bde28a93dbc0b45639376292 fbfa8788c72b4263cffb3f85d4f3eb2f4694ddf7 | evidence/runs/full-suite-84.txt
2026-12-17T19:04:00-05:00 546df8a60caa236bb16b213a36170d8be976feae d19c6c3ea1d4f074bde28a93dbc0b45639376292 | scripts/run_live_agent.py
2026-12-17T19:17:16-05:00 a99def4ce47d0d31bdca2ce5d5d747a9abd66678 546df8a60caa236bb16b213a36170d8be976feae | evidence/agent-runs/live-bcda71e2-4b8f-4830-9fea-875d3da34606.json
2026-12-17T19:19:48-05:00 93433329be710fdd932a41c5826cb014ba03bb7c a99def4ce47d0d31bdca2ce5d5d747a9abd66678 | src/live_proposal.py
2026-12-17T19:21:46-05:00 deee79f6d127366a4e1a62cc48715bcc5aba9faf 93433329be710fdd932a41c5826cb014ba03bb7c | scripts/review_live_agent.py, src/approval_workflow.py
2026-12-17T19:23:00-05:00 42556b2d669946e618fd1dbf8f30f05a457f715e deee79f6d127366a4e1a62cc48715bcc5aba9faf | tests/test_live_integration.py
2026-12-17T19:23:10-05:00 b0f9113b0fde29993df2797876578c4a345ea42a 42556b2d669946e618fd1dbf8f30f05a457f715e | evidence/runs/full-suite-94.txt
2026-12-17T19:27:54-05:00 331e247b478561a6d5e87764acd7031ce466d6f7 b0f9113b0fde29993df2797876578c4a345ea42a | evidence/approvals/live-end-to-end.json, evidence/approvals/live-exported-report.json, scripts/capture_live_evidence.py
2026-12-17T19:31:47-05:00 cc4ea20f51f036ea168b41bf7f4d8963bbb4326f 331e247b478561a6d5e87764acd7031ce466d6f7 | data/public/README.md, requirements.txt
2026-12-17T19:32:19-05:00 b4083b51b584731feab63269d4888fd1aa508b9a cc4ea20f51f036ea168b41bf7f4d8963bbb4326f | scripts/prepare_public_data.py
2026-12-17T19:34:24-05:00 0e64dffe564312ec2b159be16b1f482859a82555 b4083b51b584731feab63269d4888fd1aa508b9a | evidence/public-data/retail-profile.json
2026-12-18T15:19:25-05:00 36896a33d3e6886bd5bd8c56260b560c8db48072 0e64dffe564312ec2b159be16b1f482859a82555 | scripts/verify_public_sql.py
2026-12-18T15:19:57-05:00 eb38427c7f40afaa056b6d543e6863b462a2b69e 36896a33d3e6886bd5bd8c56260b560c8db48072 | scripts/verify_public_sql.py
2026-12-18T15:21:51-05:00 a908b31aff33c24cc370fdb2dee70e9e3dcd9b6f eb38427c7f40afaa056b6d543e6863b462a2b69e | evidence/public-data/duckdb-verification.json
2026-12-18T15:23:39-05:00 64498072804b4caa9f54affca54f9f1e13278e08 a908b31aff33c24cc370fdb2dee70e9e3dcd9b6f | evaluation/public-failure-prediction.md
2026-12-18T15:24:46-05:00 9fa1670763d462c67795eb63f011cc3fe60c4b1f 64498072804b4caa9f54affca54f9f1e13278e08 | scripts/public_controlled_failure.py
2026-12-18T15:25:28-05:00 eef0df06753bc7933c36ebf45eaf84b032bc1a36 9fa1670763d462c67795eb63f011cc3fe60c4b1f | evidence/public-data/rounding-failure.json
2026-12-18T15:26:57-05:00 287f77f1f2df0dc63b6ae86bea12eb2df1aaa7be eef0df06753bc7933c36ebf45eaf84b032bc1a36 | scripts/public_recovery.py
2026-12-18T15:28:59-05:00 ee665c12fa08f3b0de6d7ff75deee854a8469ca3 287f77f1f2df0dc63b6ae86bea12eb2df1aaa7be | evidence/public-data/rounding-recovery.json
2026-12-18T15:29:12-05:00 2d6921c0aafab3d61143dc9e76582343ba1b8dc1 ee665c12fa08f3b0de6d7ff75deee854a8469ca3 | scripts/review_public_recovery.py
2026-12-18T15:31:03-05:00 e382491ff91adcb6720878cd0f4648a0d3016529 2d6921c0aafab3d61143dc9e76582343ba1b8dc1 | evidence/public-data/human-recovery-review.json
2026-12-18T15:32:03-05:00 a9a8ebb9cbba8595e2de871e083e08c5687b06b4 e382491ff91adcb6720878cd0f4648a0d3016529 | prompts/public-retail-v1.md
2026-12-18T15:32:15-05:00 220feddb7810c4b35d7068b06c8b4ba5e03d2968 a9a8ebb9cbba8595e2de871e083e08c5687b06b4 | scripts/generate_public_sql.py
2026-12-18T15:38:38-05:00 527eccb3e65a444209a48d9f95f5bf2ddf87d608 220feddb7810c4b35d7068b06c8b4ba5e03d2968 | scripts/generate_public_sql.py
2026-12-18T18:04:35-05:00 f8d3903ba8a383b61023acd2bdd87d744811cc81 527eccb3e65a444209a48d9f95f5bf2ddf87d608 | evidence/public-data/claude-generation-v1.json
2026-12-18T18:04:51-05:00 dea7d9b52081b337b9d8cdf4f1686e005ebe9b8e f8d3903ba8a383b61023acd2bdd87d744811cc81 | tests/test_public_permissions.py
2026-12-18T18:05:54-05:00 4e28a2e9eab6f7726e4139d98c0df93564a9b378 dea7d9b52081b337b9d8cdf4f1686e005ebe9b8e | evidence/runs/public-permissions-before.txt
2026-12-18T18:08:14-05:00 9750ae7fda3c7c5bb5cfa8ef701d6ef079a5144a 4e28a2e9eab6f7726e4139d98c0df93564a9b378 | src/public_permissions.py
2026-12-18T18:08:33-05:00 aab70b434b16f27dd537acc4a304a3db1df1fd20 9750ae7fda3c7c5bb5cfa8ef701d6ef079a5144a | evidence/runs/full-suite-115.txt
2026-12-18T18:16:10-05:00 22080bf7687d84959aabbf90cbd720ef9468e289 aab70b434b16f27dd537acc4a304a3db1df1fd20 | scripts/execute_public_model.py
2026-12-18T18:17:07-05:00 52cd5f443631468ee1096c85b2bd8ca41cdbbbc9 22080bf7687d84959aabbf90cbd720ef9468e289 | evidence/public-data/claude-execution-v1.json
2026-12-18T18:20:36-05:00 f87fc5829a1def820333037fe1b939b109c24a5e 52cd5f443631468ee1096c85b2bd8ca41cdbbbc9 | scripts/evaluate_development.py
2026-12-18T18:21:42-05:00 620da830f3f3177ad5c360ef3bb08f8f6aab278b f87fc5829a1def820333037fe1b939b109c24a5e | evidence/evaluation/development/results-v1.json
2026-12-18T18:22:03-05:00 9ae8c80ef44acee69c2845568333dac4a28cf960 620da830f3f3177ad5c360ef3bb08f8f6aab278b | evidence/evaluation/implementation-freeze.json
2026-12-18T18:26:05-05:00 43e5bd13c6ff4fc0e53d1b6c1cd9c1afe5526355 9ae8c80ef44acee69c2845568333dac4a28cf960 | scripts/evaluate_heldout.py
2026-12-18T18:27:21-05:00 0771d2478991722a521f5dca667fc18a394d1fa5 43e5bd13c6ff4fc0e53d1b6c1cd9c1afe5526355 | evidence/evaluation/heldout/results-v1.json
2026-12-18T18:35:01-05:00 3723f0bb014b9c53d0579f8fbcd43e6841d5603a 0771d2478991722a521f5dca667fc18a394d1fa5 | scripts/adjudicate_heldout.py
2026-12-18T18:46:35-05:00 37f17f4dfbe7167e3e6804661673efea3e6bc61f 3723f0bb014b9c53d0579f8fbcd43e6841d5603a | evidence/evaluation/heldout/human-adjudication.json
2026-12-18T18:46:50-05:00 05722c9c9182b27ab9b7b111a1eb53df3f9f1ec5 37f17f4dfbe7167e3e6804661673efea3e6bc61f | scripts/build_evaluation_report.py
2026-12-18T18:48:26-05:00 4135322c4df47dccb6fc8387c1bb156e226cabf0 05722c9c9182b27ab9b7b111a1eb53df3f9f1ec5 | evaluation/REPORT.md
2026-12-18T18:50:44-05:00 50facf1f1b8fcc5c4a4e177a2959e78c2a09b980 4135322c4df47dccb6fc8387c1bb156e226cabf0 | evidence/audit/pre-audit-predictions.md
2026-12-18T18:54:49-05:00 a3cbe89e53faae975e811a5b518a9550abd432ae 50facf1f1b8fcc5c4a4e177a2959e78c2a09b980 | prompts/independent-audit-v1.md, scripts/build_audit_package.py
2026-12-18T18:56:10-05:00 f3c894358d2426fb626f4d062b909c03d05c1d5b a3cbe89e53faae975e811a5b518a9550abd432ae | evidence/audit/review-package-manifest.json
2026-12-18T18:56:44-05:00 efdfbcd145e0346b3cdf58d65f101a2652bbd81d f3c894358d2426fb626f4d062b909c03d05c1d5b | scripts/run_independent_audit.py
2026-12-18T19:09:58-05:00 948ac2f87ea10eced4b50eb22b6315bc4aeaddec efdfbcd145e0346b3cdf58d65f101a2652bbd81d | evidence/audit/claude-audit-metadata-v1.json
2026-12-18T19:13:05-05:00 b3b04c0aeba66cdaa461201433bcca8f382c6530 948ac2f87ea10eced4b50eb22b6315bc4aeaddec | evidence/audit/claude-review-original.md
2026-12-18T19:15:26-05:00 a2a5fac1ba35205c0bb55af40984102abaf99056 b3b04c0aeba66cdaa461201433bcca8f382c6530 | evidence/audit/remediation/F01/verify_public_sql_original.py
2026-12-18T19:16:32-05:00 d2af5d6a0941e7d9bf0408d6a52da51dbe5a8b7c a2a5fac1ba35205c0bb55af40984102abaf99056 | scripts/replay_f01.py
2026-12-18T19:18:58-05:00 0aa82b563ae22035631daa4dc73a0a431631aebb d2af5d6a0941e7d9bf0408d6a52da51dbe5a8b7c | evidence/audit/remediation/F01/replay-comparison.json, evidence/audit/remediation/F01/replayed-verification.json
2026-12-18T19:20:52-05:00 c70723f738cf8f5797b957ccf57bd8daf2c0ce0d 0aa82b563ae22035631daa4dc73a0a431631aebb | evidence/audit/remediation/F01/README.md, evidence/audit/remediation/F01/generate_public_sql_original.py, evidence/audit/remediation/F01/generation-provenance.json
2026-12-18T19:21:08-05:00 77658294080c9572a0597acf9a858d9bf840b5dc c70723f738cf8f5797b957ccf57bd8daf2c0ce0d | evidence/audit/finding-register-v1.json
2026-12-18T19:24:50-05:00 d0705edc26b76bbeb74b93befa9279b472620ec3 77658294080c9572a0597acf9a858d9bf840b5dc | tests/test_question_routing.py
2026-12-18T19:25:08-05:00 fd41ff7e027498236d9d14f70428cc999e50b758 d0705edc26b76bbeb74b93befa9279b472620ec3 | evidence/audit/remediation/F02-F17/before.txt
2026-12-18T19:26:32-05:00 6995da82b39534e69230c0f52e0547bc6214014c fd41ff7e027498236d9d14f70428cc999e50b758 | src/agent.py, src/question_policy.py
2026-12-18T19:27:04-05:00 45dfcf9ad2246ae41ee9283b698ac17cb6d2e37b 6995da82b39534e69230c0f52e0547bc6214014c | evidence/audit/remediation/F02-F17/after.txt, evidence/runs/full-suite-133.txt
2026-12-18T19:27:20-05:00 c4cc9086e72899addeea3c70427115af0e2017b2 45dfcf9ad2246ae41ee9283b698ac17cb6d2e37b | scripts/audit_evaluation_metrics.py
2026-12-18T19:30:26-05:00 eb5943a8958aef08678dfedba3a96285d191c12f c4cc9086e72899addeea3c70427115af0e2017b2 | evidence/audit/remediation/F03-F13-F14/corrected-metrics.json
2026-12-18T19:30:50-05:00 7a0d99293715804f0b30315dd864169cafe67c29 eb5943a8958aef08678dfedba3a96285d191c12f | data/synthetic/multi_order/order_items.csv, data/synthetic/multi_order/orders.csv, data/synthetic/multi_order/refunds.csv, evaluation/multi-order-experiment.md
2026-12-18T19:31:10-05:00 07293a749fde5bfb249c254f3ee2fb2a337e4522 7a0d99293715804f0b30315dd864169cafe67c29 | evidence/audit/remediation/F04/fixture-validation.json
2026-12-18T19:33:15-05:00 4915c8359258cc3097b75e7bb1aaad9c56fddccc 07293a749fde5bfb249c254f3ee2fb2a337e4522 | scripts/run_multi_order_agent.py
2026-12-18T19:34:29-05:00 4c01e464fb65bb1a7a70c587f0a9877ba8912a26 4915c8359258cc3097b75e7bb1aaad9c56fddccc | evidence/audit/remediation/F04/multi-order-agent-results.json
2026-12-18T19:35:06-05:00 b91374351ac3218e1112f175919b7c4a8429086c 4c01e464fb65bb1a7a70c587f0a9877ba8912a26 | tests/test_approval_remediation.py
2026-12-18T19:35:21-05:00 ab91df5b2f4b87a8f33888f260edb5b606ed6522 b91374351ac3218e1112f175919b7c4a8429086c | evidence/audit/remediation/F06-F07-F11/before.txt
2026-12-18T19:40:06-05:00 fce217d48601abd0a74e74af1119e918ac4e638a ab91df5b2f4b87a8f33888f260edb5b606ed6522 | src/approval_workflow.py, src/live_proposal.py, tests/test_gate_migration.py
2026-12-18T19:41:21-05:00 3809d38c812f9d8e6df5a1917574c821b77d0380 fce217d48601abd0a74e74af1119e918ac4e638a | evidence/audit/remediation/F06-F07-F11/after.txt, evidence/runs/post-approval-regression.txt
2026-12-18T19:41:34-05:00 8bed38dc67d7c4250dff4cf41285061a54f80c93 3809d38c812f9d8e6df5a1917574c821b77d0380 | scripts/update_audit_register.py
2026-12-18T19:41:40-05:00 801dcc17032eaf28ab37177817176a582532a2bf 8bed38dc67d7c4250dff4cf41285061a54f80c93 | evidence/audit/finding-register-v2.json
2026-12-18T19:43:11-05:00 5330ca7b5828125e5cb202052ad87bf1c17d8ed9 801dcc17032eaf28ab37177817176a582532a2bf | scripts/review_audit_findings.py
2026-12-18T19:59:07-05:00 e0a35e7921162bc48b101986c22426887af0ecfe 5330ca7b5828125e5cb202052ad87bf1c17d8ed9 | evidence/audit/owner-adjudication.json
2026-12-18T20:00:41-05:00 d5d4fc035b2d107f53fb07a3bc3d269a24cbb015 e0a35e7921162bc48b101986c22426887af0ecfe | scripts/build_final_audit_note.py
2026-12-18T20:01:08-05:00 5bbf28ffb864f90b3c3d058859fefd751fef1cb9 d5d4fc035b2d107f53fb07a3bc3d269a24cbb015 | packet/audit-note.md
2026-12-19T10:49:13-05:00 94223db11244cd26bafc30067498de571912bd94 5bbf28ffb864f90b3c3d058859fefd751fef1cb9 | packet/action-surface-map.md, packet/artifact.md, packet/brief.md, packet/data-boundary.md, packet/evidence.md, packet/plan.md, packet/transfer-reflection.md
2026-12-19T11:02:15-05:00 bf63bc1ede56374ab706d2954981776be6454676 94223db11244cd26bafc30067498de571912bd94 | README.md
2026-12-19T11:02:20-05:00 d9b0211ce7d8f1d3e5d28a5de906d10709b5e715 bf63bc1ede56374ab706d2954981776be6454676 | FRICTIONAL.md
2026-12-19T11:06:07-05:00 251b37a33a516d97ccfdb1e900d9336f5d8a8db9 d9b0211ce7d8f1d3e5d28a5de906d10709b5e715 | SOURCES.md
2026-12-19T11:08:18-05:00 63d0365f3b3e9d0d15cfb98584a5885fe2101acb 251b37a33a516d97ccfdb1e900d9336f5d8a8db9 | evidence/reproducibility/clean-run-before.json
2026-12-19T11:10:07-05:00 536261d60646992f56a50143502d54d14bfef502 63d0365f3b3e9d0d15cfb98584a5885fe2101acb | scripts/independent_check.py
2026-12-19T11:12:05-05:00 8c49ae572346800ddf4c5fe349b9548d49eb7243 536261d60646992f56a50143502d54d14bfef502 | evidence/reproducibility/clean-run-after.json
2026-12-19T11:12:28-05:00 fb15e1f848c3d92ded979096920785fa46596807 8c49ae572346800ddf4c5fe349b9548d49eb7243 | FRICTIONAL.md
2026-12-19T11:14:30-05:00 813fb9be980e1164833490d98f726162280ef8c5 fb15e1f848c3d92ded979096920785fa46596807 | README.md, STRANGER-RUN.md
2026-12-19T11:17:55-05:00 c5599d565264ea93cbc9b99fc0906c88fcd93d60 813fb9be980e1164833490d98f726162280ef8c5 | SIGN-OFF.md
2026-12-19T11:21:19-05:00 fd57326651652f25ffda48aba9ac56b34b87a62f c5599d565264ea93cbc9b99fc0906c88fcd93d60 | SIGN-OFF.md
```
