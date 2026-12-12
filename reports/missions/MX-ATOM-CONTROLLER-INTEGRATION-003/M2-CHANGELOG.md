# M2 Changelog

Working branch: `mission/controller-integration-003-m1-m2`  
Base: `e57f74a5c3bdfc3cefd33c3400000012c85ab220`

| Commit SHA | Change |
|---|---|
| `c92aaf0bb7f30d22eb51515cdaa2f6a666d2fedd` | M1 final audit report |
| `c70a86d85ef83fb7f7908e2100d9861189a88cc5` | M1 owner-reported settings evidence JSON |
| `4f3a3176408b1732596f88c39abd86e1b87aa5eb` | M2 architecture document |
| `256caea9de1fae093090e2cf384d06b9ddebbdc9` | Initial read-only GitHub controller adapter |
| `e0410c1fdd1e5bff76e859c38bd859f3fc10688f` | Fake controller tests (10 authored cases) |
| `3f9769ad2dcb3d89f2db4037ba66a93e42d01556` | Opt-in live API probe |
| `01536b690aeec4fb88caad981933d37539a7175e` | Disable automatic redirects on authenticated API transport |
| `793ce44afe90c76fcbfa55e25f6f402b53880181` | Validate artifact redirect host and strip Authorization |
| `a799cbc01c574381885079006d809ccd2e11624c` | Bind PR run head to PR head; synthetic merge stays in event manifest |
| `cbbe4af59638f6472a7985930b05b42f869e5f62` | Add fake test for GitHub pull_request run SHA semantics |
| `8d5f8bf7203e525dc4ba1c7c7096527fa45e5630` | Correct fake assertion for PR head SHA |
| `9ad7d22f9c21f1e0e0322b61237801496ef9616c` | Require completed successful run and schema-bound event manifest |
| `d78de59e47970a375a6366bf750e5eebb00d0fb2` | Add fake tests for failed runs and event-manifest binding |
| `ca95a69ea79d414384b2f35df80f728432195b59` | Workflow-only PR head: nonzero fake-test guard and evidence manifest |
| `d3890b16d6cbe7034ce3e8b4585f14dc41b145ce` | Document actual GitHub PR run SHA semantics |
| `f6178d3b03ccf56630fea2bdd28d1220993660de` | Record workflow run's zero targeted-test discovery |
| `394b6d63739dc65fd21848ffd1bd116b9f34f8c1` | Adversarial report updated with CI evidence |
| `1662d2398a64bc7b6ebb7f2075bfb0d7fefdc5da` | Record workflow CI run and downloaded artifact digest |
| `ebde793751745f549c45dfff3e4587f6c4678f4a` | Add adversarial test coverage and gap report |

A separate workflow-only Draft PR #38 was opened: `mission/m2-controller-ci-workflow` → `main`, head `71f9c6820cdcb811bf7821f4168a225441b29a1a`. PR #38 is Open/Draft/Unmerged and has not been merged. The new workflow will not validate itself until the Owner-approved workflow is merged and a later code PR triggers it. Main, Contract, original Mission branch and PR #36 remain unchanged. No force push, release, deployment, secret read or reviewer orchestration.

| `01536b690aeec4fb88caad981933d37539a7175e` | Disable automatic redirects on authenticated API transport |
| `793ce44afe90c76fcbfa55e25f6f402b53880181` | Validate artifact redirect host and strip Authorization |
| `ebde793751745f549c45dfff3e4587f6c4678f4a` | Add adversarial test coverage and gap report |
| `2b2aeb5f08758fd1a5c283c2aa079af4babe0534` | Update changelog with redirect hardening and adversarial report |
| `71f9c6820cdcb811bf7821f4168a225441b29a1a` | Separate workflow-only PR #38 head (not merged) |

## Test / CI / artifact record
Fake tests: NOT RUN. Live tests: NOT RUN. CI run/job/step IDs: none captured. Artifact ID/digest: none captured. No tests are marked PASS.
