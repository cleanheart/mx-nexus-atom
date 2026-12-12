# M2 Four-Gap Repair — Exact-Head Verification Report

Mission: `MX-ATOM-V09-DISCOVERY-FIRST-001`
Repository: `cleanheart/mx-nexus-atom`
Branch: `mission/controller-integration-003-m1-m2`

## Implementation

Source/test commit: `b0d1e1229bec558cc3ead2ebaa239ae532bebe24`

Controller changes:
- GitHub API JSON decoding now rejects duplicate object keys and non-standard `NaN`, `Infinity`, and `-Infinity` constants.
- ZIP archive inspection enforces the download byte cap, a maximum of 128 members, a maximum total uncompressed size of 32 MiB, a maximum per-member compression ratio of 100:1, and a maximum manifest size of 64 KiB.
- Duplicate ZIP member names are rejected.
- Controller evidence and test execution verdicts are separate. A verified controller evidence package no longer implies that test execution passed. A test-execution PASS requires an explicit record with exact tested SHA, at least one executed test, all executed tests passing, and zero failures, errors, or skips.
- Existing required-step behavior is covered: a missing required step or a skipped required step is BLOCKED; an optional skipped step remains allowed.

## Exact GitHub Actions evidence

- Run: `48930193275`
- Job: `150490290463`
- Event: `push`
- Tested / checked-out SHA: `b0d1e1229bec558cc3ead2ebaa239ae532bebe24`
- Job conclusion: `success`
- Artifact ID: `16597602187`
- GitHub artifact digest: `sha256:bbb08702f55fc692b2e812b513a6492f77ac2f352cb0ac76782a2b093f11bce0`
- Downloaded ZIP SHA-256: `bbb08702f55fc692b2e812b513a6492f77ac2f352cb0ac76782a2b093f11bce0` (MATCH)

Test counts from the uploaded raw logs:
- Focused Fake Tests: 45 executed, 45 PASS, 0 FAIL, 0 ERROR, 0 SKIP.
- Read-only Live GitHub API: 1 executed, 1 PASS, 0 FAIL, 0 ERROR, 0 SKIP.
- Default Live discovery: 1 skipped by design (opt-in guard).
- Full repository regression: 368 executed, 367 PASS, 0 FAIL, 0 ERROR, 1 SKIP.

Source SHA-256:
- `mx/github_controller.py`: `9a7bb377968bc7fb3bd232a89a1b782fd60b4f0b426e87d1361a7ff92a48eee4`
- `tests/test_github_controller_fake.py`: `ddcfd45a45a9bce5afc74c0bfc56c678c3c788b127a08cab7a0b31a43e873943`
- `tests/test_github_controller_live.py`: `ede8b69114f5b547a2a85d33894679ae6a493f6480d29eef350a2a3aaf919e2c`

## Verdict

- Four requested engineering gaps: PASS on the exact tested SHA.
- Regression and adversarial tests: PASS.
- Live read-only GitHub API test: PASS.
- Artifact digest integrity: PASS.
- Independent workflow trust anchor: BLOCKED / NOT VERIFIED. The runner workflow is still branch-local and is not anchored by Main or a signed external attestation.
- Overall M2: PARTIAL — not COMPLETE.

No Main, Production, Contract, PR #36, or PR #38 changes were made. No merge, force push, release, deployment, or secret access occurred. PR #36 and PR #38 remain untouched.
