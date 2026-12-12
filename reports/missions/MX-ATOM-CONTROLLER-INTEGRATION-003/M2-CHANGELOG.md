# M2 Changelog

Working branch: `mission/controller-integration-003-m1-m2`  
Base: `e57f74a5c3bdfc3cefd33c3400000012c85ab220`

## Source and test commits

| Commit SHA | Change |
|---|---|
| `256caea9de1fae093090e2cf384d06b9ddebbdc9` | Initial read-only GitHub controller adapter |
| `e0410c1fdd1e5bff76e859c38bd859f3fc10688f` | Initial fake controller tests |
| `3f9769ad2dcb3d89f2db4037ba66a93e42d01556` | Opt-in live API probe |
| `01536b690aeec4fb88caad981933d37539a7175e` | Disable automatic redirects on authenticated API transport |
| `793ce44afe90c76fcbfa55e25f6f402b53880181` | Validate artifact redirect host and strip Authorization |
| `a799cbc01c574381885079006d809ccd2e11624c` | Bind API run head to PR head; synthetic merge remains separate event evidence |
| `cbbe4af59638f6472a7985930b05b42f869e5f62` | Test GitHub pull_request run SHA semantics |
| `8d5f8bf7203e525dc4ba1c7c7096527fa45e5630` | Correct PR head SHA assertion |
| `9ad7d22f9c21f1e0e0322b61237801496ef9616c` | Require successful completed run and schema-bound event manifest |
| `d78de59e47970a375a6366bf750e5eebb00d0fb2` | Add failed-run and event-manifest fake tests |

## Workflow-only PR

- PR #38: https://github.com/cleanheart/mx-nexus-atom/pull/38
- Branch: `mission/m2-controller-ci-workflow`
- Current head: `ca95a69ea79d414384b2f35df80f728432195b59`
- Base: `main` at `7f2d7894e438123684e755031c279aa95191b69a`
- State: Open / Draft / Unmerged.
- Workflow commit before the guard/manifest update: `71f9c6820cdcb811bf7821f4168a225441b29a1a`.
- Updated workflow commit: `ca95a69ea79d414384b2f35df80f728432195b59`.

## Evidence and report commits

- M1 report: `c92aaf0bb7f30d22eb51515cdaa2f6a666d2fedd`
- M1 Settings JSON: `c70a86d85ef83fb7f7908e2100d9861189a88cc5`
- M2 architecture: `4f3a3176408b1732596f88c39abd86e1b87aa5eb`; updated SHA semantics: `d3890b16d6cbe7034ce3e8b4585f14dc41b145ce`
- M2 implementation report: `71089a92bb4033b54a25c8532ddc60be9b30d249`; updates: `490dea762b0d9cc2b7446cca3b46bb169ffc38c4`, `f6178d3b03ccf56630fea2bdd28d1220993660de`, `80ac06261f419e081b5320776cc7e8826de74f56`
- M2 adversarial report: `ebde793751745f549c45dfff3e4587f6c4678f4a`; updates: `394b6d63739dc65fd21848ffd1bd116b9f34f8c1`, `803fe804e2c11386884d088205bf97c0dbb35fa8`
- M2 Live API evidence: `3406b4dedf9636fd22c0a5e7ca253dd1701649db`; updates: `bde6f3239c62beebb74444bad212221ab5a93a5a`, `1662d2398a64bc7b6ebb7f2075bfb0d7fefdc5da`, `c9e0b8ece36e24b9280de69f2898e690e2ae4338`
- M2 security report: `fd0e592f0d7d803798f15381797fa4ed7f1b178d`; update: `09f791bda4c2821b1fcf2e5fd3c3d8a07b8641f7`
- M2 artifact report: `65c9f0ae489aa934c41b7a838b1b4a9d03b762a5`; update: `66b12ac4e3ba2b8d47283e4f55eb090a59462b66`
- M2 verdict: `71788b73c755134c448b6665dda17e64b0bf77c6`; updates: `0d8e446b8d0e117966ce4e6eaf996016c30dc0d2`, `6ae24fa69db725e97bce8bf344887ef76b08f86c`, `7700bcbb03ba5289b2147d684d50198149ef45b5`

## Actual CI observation

Run `48925268872`, Job `150474120699`, Event `pull_request`, prior PR #38 head `71f9c6820cdcb811bf7821f4168a225441b29a1a`. Job success; focused fake target discovered 0 tests; live target discovered 0 tests; full repository suite ran 260/260 successfully. Artifact ID `16595707017`; GitHub digest and downloaded ZIP SHA-256 both `135f03b981a62cfc368e1127859225d48a5c589bd24a9c21ca61425b836c94cf`. This is workflow-only evidence, not controller integration evidence.

No M2 source fake tests have been executed. No real controller API verification has been executed. No controller artifact has been verified. No workflow has been merged. No Main, Contract, original Mission branch or PR #36 changes. No force push, release, deployment, secret read or reviewer orchestration.


## Repair-001 — runtime, tests and live verifier

| Commit SHA | Change |
|---|---|
| `e05637e847d1c87afea18f0f308ec690e404bb1d` | Fix undefined `merge` runtime variable; preserve `expected_merge_sha` |
| `ce9ea441388b2fb0ba0c6d44198d1316f5b5e302` | Add expected merge, missing SHA, wrong base, missing/wrong association and stale-run regression tests |
| `feb0c6861e2ec177addacba5799d39e43b6fd905` | Verify exact PR base commit object |
| `21a2e642f60f874250d5870a3eaaac10a793a4fb` | Add base commit fixture |
| `166f0b64acbb8e7b75c517c05cdd3172f36d875a` | Expand opt-in live test to PR/run/job/step/artifact/digest/manifest verification |
| `70eafcd0e3432bca23d9e956328e6e66b8d14e43` | Add missing job, failed step, expired artifact, manifest tamper, token, 403/404, timeout and redirect tests |

Fake test inventory: **27 methods authored; 0 executed**.

## Repair-001 — Workflow-only PR #38

Latest workflow-only PR head: `ccb7ce2644d783902db3cdc6dcb1c516b332e7f4` (Open / Draft / Unmerged). It includes the workflow's own path in `pull_request.paths`, static YAML/permission/action-pin validation, explicit `NOT_PRESENT` status when controller source/tests are absent, conditional Fake Tests when present, nonzero test-discovery guard, read-only permissions (`contents: read`, `pull-requests: read`, `actions: read`), and opt-in Live API inputs. No secret references or `pull_request_target` trigger.

### CI evidence
- Successful workflow-only static validation at earlier head `6d648a36bcdb3957b20f4c19accf31a3cdb0d18c`: Run `48926173807`, Job `150477094130`; static validation PASS; controller tests `NOT_PRESENT`; Fake/Live/full-suite steps skipped. This is not controller-code test evidence.
- Run `48926230310`, exact head `501fe487b3f4d87219e5bac6c2eb9816b18c86f3`, Job `150477279252`: FAIL at static validation due to self-match in forbidden-trigger scanner. Artifact `16596201385`; GitHub digest and downloaded ZIP SHA-256 both `830edd6a2621b2bc88f43a57f6d72267b65a92e945927b7f140d0f8788343817`.
- Run `48926290923`, exact head `019d0007a282bc0154ad86b64745deb1963c21ef`, Job `150477486947`: FAIL at the same scanner self-match because diagnostic text retained the searched token. Artifact `16595502501`; GitHub digest and downloaded ZIP SHA-256 both `1e93e3d2b7b39bf408f5b017d796cf038a20d92717e888e699a09c9fe70fdb4a`.
- Scanner diagnostic corrected in workflow commit `ccb7ce2644d783902db3cdc6dcb1c516b332e7f4`. At report time, a run for this latest head was not yet returned by GitHub Actions API.

No Fake Test or Live API Test has passed. PR #38 remains unmerged. Main, Contract and PR #36 remain unchanged.
