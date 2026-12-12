# M2 Controller Implementation Report

## Status
**Implementation status: PARTIAL — source and test files committed; execution evidence pending.** No test is reported as passed because this environment did not execute the repository test suite or a GitHub Actions run.

## Files committed
- `mx/github_controller.py`: read-only REST adapter; PR/commit/run/job/step/artifact reads; PR head/base/event association; synthetic-merge SHA is treated as separate event-manifest evidence; artifact digest verification; bounded requests; fail-closed errors.
- `tests/test_github_controller_fake.py`: 27 deterministic fake-transport test cases covering exact binding, wrong event/head, ambiguous PR association, job steps, artifact digest, missing artifact and head/merge distinction.
- `tests/test_github_controller_live.py`: opt-in read-only end-to-end API verification of PR metadata, exact head/base commit, exact pull_request run and association, jobs/steps, artifact metadata/download SHA-256, and event manifest binding; skipped unless `MX_GITHUB_LIVE_TEST=1`.
- `M2-LIVE-CONTROLLER-ARCHITECTURE.md`: trust boundary and verification design.

## Commit record
- Architecture: `4f3a3176408b1732596f88c39abd86e1b87aa5eb`
- Adapter implementation: `256caea9de1fae093090e2cf384d06b9ddebbdc9`
- Fake tests: `e0410c1fdd1e5bff76e859c38bd859f3fc10688f`
- Opt-in live test: `3f9769ad2dcb3d89f2db4037ba66a93e42d01556`

## Workflow enablement
A separate workflow-only Draft PR #38 was opened with `.github/workflows/mx-atom-controller-ci.yml` pinned to full action SHAs and `pull_request` only. PR #38 is Open/Draft/Unmerged. Because the workflow file is not yet present on Main, it cannot validate itself. After independent review and Owner-approved merge, a subsequent controller code PR can trigger the fake/full-suite CI. No merge was performed.

## Real CI observation for workflow-only PR #38
GitHub Actions Run `48925268872` / Job `150474120699` ran on the original PR #38 head `71f9c6820cdcb811bf7821f4168a225441b29a1a`, Event `pull_request`, and concluded success. However, the focused fake-controller test command discovered **0 tests**, and the opt-in live test module also discovered **0 tests**, because PR #38 is workflow-only and does not contain the M2 source/tests. The full repository suite ran **260 tests, all passed**. This run is not M2 controller test evidence and is stale relative to the updated PR #38 head. The workflow was subsequently amended to exclude workflow-only self-trigger and to fail if the fake test discovery count is zero.

## Repair-001 changes
- Runtime defect fixed: `PRRunEvidence.expected_merge_sha` now receives the defined `expected_merge_sha` argument, not the undefined `merge` name. Commit: `e05637e847d1c87afea18f0f308ec690e404bb1d`.
- Exact PR Base Commit is now read and verified as well as the PR Head Commit. Commit: `feb0c6861e2ec177addacba5799d39e43b6fd905`.
- Regression/adversarial suite expanded to 27 test methods. Test commits: `ce9ea441388b2fb0ba0c6d44198d1316f5b5e302`, `70eafcd0e3432bca23d9e956328e6e66b8d14e43`, `21a2e642f60f874250d5870a3eaaac10a793a4fb`.
- Live test module expanded to require explicit run, PR, artifact, SHA and digest inputs. Commit: `166f0b64acbb8e7b75c517c05cdd3172f36d875a`.
- These 27 test methods are authored, not yet executed.

## Exact-head workflow CI observation
- PR #38 current head after the static-scan correction: `019d0007a282bc0154ad86b64745deb1963c21ef`.
- Run `48926230310` tested the immediately previous PR head `501fe487b3f4d87219e5bac6c2eb9816b18c86f3`, Event `pull_request`, Job `150477279252`, and failed at Static Validation because the validator matched its own forbidden-trigger string. Fake and Live tests were skipped because this is workflow-only and source/tests are `NOT_PRESENT`.
- The validator self-match was corrected in commit `019d0007a282bc0154ad86b64745deb1963c21ef`. Exact-head CI for this latest head has not yet appeared in the Actions API.

## Current exact-head Workflow-only CI
- PR #38 head: `14852c805059af487552e21724447520a5897551`.
- Run `48926469262`, Event `pull_request`, Job `150478072588`, conclusion **success**.
- Static workflow validation and exact checkout: PASS.
- Controller source/test detection: `NOT_PRESENT`; Fake, Live and full-suite steps correctly skipped.
- Artifact `16595553559`; GitHub digest and downloaded ZIP SHA-256 match: `2c718f72d07b1964d19aa116eb44a6e1c8ddf610ec8ce02a872debdaf9ef548a`.
- This is workflow-only validation, not controller test execution.

## Execution evidence
- Fake tests: **NOT RUN against M2 source** (27 test methods authored; current workflow-only PR detects `NOT_PRESENT`, so fake tests must be skipped rather than counted as PASS).
- Live API tests: **NOT RUN**; module now performs end-to-end verification but remains explicit opt-in.
- CI run/job/step: **NOT AVAILABLE** for this commit series.
- Artifact download/digest: **NOT RUN**.
- Live Controller PASS: **NOT CLAIMED**.

## Limitations / required follow-up
1. Execute fake tests in CI and record exact tested SHA, run, job, steps and test counts.
2. Run a separately opted-in live test against an actual PR and actual pull_request workflow run. The simple connectivity probe alone is not a Live CI verification.
3. Verify artifact download against GitHub's digest and a manifest containing the exact tested implementation SHA.
4. Execute adversarial transport tests proving the implemented redirect handling never forwards API Authorization to the redirect host.
5. Confirm GitHub API behavior for the open PR synthetic merge SHA against an actual pull_request run; any missing or ambiguous association must remain BLOCKED.

No Main, Contract, PR #36, or original Mission branch changes were made. No workflow was added or dispatched. No secrets were read.
