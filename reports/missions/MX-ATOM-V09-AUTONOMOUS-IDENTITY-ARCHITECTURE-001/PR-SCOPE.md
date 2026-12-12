# Pull Request Scope — MX-ATOM v0.9 Stable Identity Review

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Head branch: mission/atom-v0-9-adversarial-graph-invariants-001
Review base branch: mission/atom-v0-9-identity-review-base-001
Review base SHA: 3814d5ad8ba09a09c1d7814316f5dce37f2cb52e

## Purpose

Create a draft-only Pull Request so GitHub runs a real pull_request event against the exact mission base tree. This is required to distinguish Push CI from PR CI and to verify the workflow records both the PR head SHA and GitHub's synthetic merge SHA.

## Scope

The review-base branch is a mirror ref created at the exact verified base SHA 3814d5ad8ba09a09c1d7814316f5dce37f2cb52e. It is not Main or Production and has no file changes. The draft PR will compare only the mission head against this base ref.

The PR contains the v0.9 identity architecture implementation, identity/provenance documents, adversarial tests and CI workflow. It is for review and CI evidence only.

## Explicit exclusions

- Do not merge, close, publish, release or deploy this PR.
- Do not change Main, Production or Contract.
- Do not modify PR #36 or PR #38.
- Do not force-push or rewrite either branch.
- Do not treat the PR event as independent AI review.
- Keep M2 Trusted Workflow Anchor and M2 External Attestation separately PARTIAL.

The PR is intentionally draft and unmerged. Creating it grants no merge authorization.
