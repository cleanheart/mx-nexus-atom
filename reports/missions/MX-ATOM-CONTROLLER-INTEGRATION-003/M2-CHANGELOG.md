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


## Latest exact-head Workflow CI — PASS (workflow-only)

- Workflow PR #38 head: `14852c805059af487552e21724447520a5897551`.
- Workflow commits: `009320a4b316eb4e331838e8b942ce853dd4a9df` (conditional tests + manifest), `6d648a36bcdb3957b20f4c19accf31a3cdb0d18c` (opt-in Live API inputs and read scopes), `501fe487b3f4d87219e5bac6c2eb9816b18c86f3` (static policy assertions), `019d0007a282bc0154ad86b64745deb1963c21ef` (trigger scan correction), `ccb7ce2644d783902db3cdc6dcb1c516b332e7f4` (diagnostic self-match correction), `14852c805059af487552e21724447520a5897551` (secret scan self-match correction).
- Exact-head Run `48926469262`, Job `150478072588`, Event `pull_request`, success.
- Static validation PASS; exact checkout PASS; controller test status `NOT_PRESENT`; Fake/Live/full-suite correctly skipped.
- Artifact ID `16595553559`; GitHub digest and downloaded ZIP SHA-256 match: `2c718f72d07b1964d19aa116eb44a6e1c8ddf610ec8ce02a872debdaf9ef548a`.
- Artifact manifest binds PR #38, head `14852c805059af487552e21724447520a5897551`, base `7f2d7894e438123684e755031c279aa95191b69a`, synthetic merge `ab3c973bbb9f2276a9e18dde1d2bb695c95153c9`, checkout SHA, and run ID `48926469262`.
- This PASS is strictly for Workflow-only CI. It is not Fake Test or Live Controller evidence.

## Repair-001 report commits

- Implementation report: `9bc59ce4bf1824c305be3c6a77e7e2b40b8c5636`, `84055dec55b43935c208db3054c9b3bb10fafc81`
- Adversarial report: `78143682c9721d73f96c89fad589fbcc4a5fd782`, `221d08a2dd9c7f5bd1c69a90cb9650ee3da6f6ad`
- Live API evidence JSON: `69a39ac91726312966b3e48211c5aa703dd4f3c9`, `843a30cf3cefe64e1725b417fb43ec1fe99ef296`
- Final verdict: `a1b06a32a3a60709a20044f41478eda05f637314`, `594c721254ab34d7003767320c95e6762c1dfa2c`

## Current disposition

- Controller Code: PARTIAL.
- Fake Tests: BLOCKED (27 authored, 0 executed).
- Live API Integration: BLOCKED (opt-in test authored, not dispatched).
- PR #38 Exact-Head CI: PASS for workflow-only static validation; Controller source/tests remain NOT_PRESENT.
- PR #38 remains Open / Draft / Unmerged. Main, Contract and PR #36 remain unchanged.


## Final audit snapshot

- Controller repair/evidence branch final HEAD at this snapshot: `2d498eb1d155001a54e0e76a4f565678b7d1ca69`.
- Main SHA rechecked: `7f2d7894e438123684e755031c279aa95191b69a` (unchanged).
- Contract blob rechecked: `c01268d49cda864254cd70cc012f9d88e3df7fac` (unchanged).
- PR #36 rechecked: Open / Draft / Unmerged; head `34a1c82804b51f501aa38c30cb566a2f52a2fd5d` (unchanged).
- PR #38 rechecked: Open / Draft / Unmerged; exact head `14852c805059af487552e21724447520a5897551`.
- Latest report commits: M2 Live Evidence JSON `90442c3e41af08fc1e4e81b8f8da1f3da277c9a8`; Artifact Integrity `91fee0c438f31993f46a997d000150afea1f053b`; Security `2d498eb1d155001a54e0e76a4f565678b7d1ca69`.
- Exact-head PR #38 Run `48926469262` is the only successful run for current PR head. Run/Job both success; artifact digest verified. Controller test status explicitly NOT_PRESENT.

The source branch remains separate from PR #38; no merge, force push, release, deployment, secret read, or reviewer identity assertion.
