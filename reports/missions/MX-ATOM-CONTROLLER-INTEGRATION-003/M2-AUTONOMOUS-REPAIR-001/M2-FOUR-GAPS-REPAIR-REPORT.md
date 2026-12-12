# M2 Four-Gap Repair — Exact-Head Verification Report

Mission: `MX-ATOM-V09-DISCOVERY-FIRST-001`
Repository: `cleanheart/mx-nexus-atom`
Branch: `mission/controller-integration-003-m1-m2`

## Implementation

Source/test commit: `ba1b40619be80488b304654f29513063d9d0afc6`

Controller changes:
- GitHub API JSON decoding now rejects duplicate object keys and non-standard `NaN`, `Infinity`, and `-Infinity` constants.
- ZIP archive inspection enforces the download byte cap, a maximum of 128 members, a maximum total uncompressed size of 32 MiB, a maximum per-member compression ratio of 100:1, and a maximum manifest size of 64 KiB.
- Duplicate ZIP member names are rejected.
- Controller evidence and test execution verdicts are separate. A verified controller evidence package no longer implies that test execution passed. A test-execution PASS requires an explicit record with exact tested SHA, at least one executed test, all executed tests passing, and zero failures, errors, or skips.
- Existing required-step behavior is covered: a missing required step or a skipped required step is BLOCKED; an optional skipped step remains allowed.

## Exact GitHub Actions evidence

The first run at `9d19f0e60cd2725c08eb8e2401c7c6c582d117dd` exposed two fixture errors (48 tests, 2 errors); the fixture was corrected to use a valid ZIP archive before the successful run below. The successful run tested the source/test commit shown below.

- Run: `48930787424`
- Job: `150492274759`
- Event: `push`
- Tested / checked-out SHA: `ba1b40619be80488b304654f29513063d9d0afc6`
- Job conclusion: `success`
- Artifact ID: `16598400859`
- GitHub artifact digest: `sha256:dc0a66ecdbe7a9d2d4ee3379d242b8f9f05b9413c94ef11cd9f69f25998b3691`
- Downloaded ZIP SHA-256: `dc0a66ecdbe7a9d2d4ee3379d242b8f9f05b9413c94ef11cd9f69f25998b3691` (MATCH; downloaded and independently hashed in the working container)

Test counts from the uploaded raw logs:
- Focused Fake Tests: 48 executed, 48 PASS, 0 FAIL, 0 ERROR, 0 SKIP.
- Read-only Live GitHub API: 1 executed, 1 PASS, 0 FAIL, 0 ERROR, 0 SKIP.
- Default Live discovery: 1 skipped by design (opt-in guard).
- Full repository regression: 371 executed, 370 PASS, 0 FAIL, 0 ERROR, 1 SKIP.

Source SHA-256:
- `mx/github_controller.py`: `1b0e8c6315a4d3c71084e68af2f555b0ba6612525ecbbe5269904c5f2b53d548`
- `tests/test_github_controller_fake.py`: `868a9148ace644c99490114979c24d7aadf9658a56de746f0a9076c1f356d438`
- `tests/test_github_controller_live.py`: `ede8b69114f5b547a2a85d33894679ae6a493f6480d29eef350a2a3aaf919e2c`

## Verdict

- Four requested engineering gaps: PASS on the exact tested SHA.
- Regression and adversarial tests: PASS.
- Live read-only GitHub API test: PASS.
- Artifact digest integrity: PASS.
- Independent workflow trust anchor: BLOCKED / NOT VERIFIED. The runner workflow is still branch-local and is not anchored by Main or a signed external attestation.
- Overall M2: PARTIAL — not COMPLETE.

No Main, Production, Contract, PR #36, or PR #38 changes were made. No merge, force push, release, deployment, or secret access occurred. PR #36 and PR #38 remain untouched.
