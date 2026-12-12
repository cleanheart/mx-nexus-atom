# M2 Controller Implementation Report

## Status
**Implementation status: PARTIAL — source and test files committed; execution evidence pending.** No test is reported as passed because this environment did not execute the repository test suite or a GitHub Actions run.

## Files committed
- `mx/github_controller.py`: read-only REST adapter; PR/commit/run/job/step/artifact reads; PR head/base/event association; synthetic-merge SHA is treated as separate event-manifest evidence; artifact digest verification; bounded requests; fail-closed errors.
- `tests/test_github_controller_fake.py`: 13 deterministic fake-transport test cases covering exact binding, wrong event/head, ambiguous PR association, job steps, artifact digest, missing artifact and head/merge distinction.
- `tests/test_github_controller_live.py`: opt-in read-only API connectivity probe, skipped unless `MX_GITHUB_LIVE_TEST=1`.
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

## Execution evidence
- Fake tests: **NOT RUN against M2 source** (11 test methods authored; workflow PR run discovered 0 in the fake-test target).
- Live API tests: **NOT RUN**.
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
