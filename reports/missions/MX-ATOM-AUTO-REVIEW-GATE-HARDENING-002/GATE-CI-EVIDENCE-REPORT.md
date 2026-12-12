# CI and Artifact Evidence Report

## Workflow behavior

`.github/workflows/mx-atom-gate-hardening.yml` supports `push` and `pull_request`.
- Push target: `github.sha`.
- PR target: `github.event.pull_request.head.sha`.
- PR synthetic merge SHA (`github.sha`) is recorded separately and never used as the checked-out PR head.
- Checkout is asserted against the exact target SHA.
- `persist-credentials: false`; no secrets are referenced; `pull_request_target` is not used.
- Permissions are read-only (`contents: read`).

## Final verified Push CI

- Run: `48912561194`
- Job: `150431377981`
- Event: `push`
- Exact tested HEAD: `a4a84121dd34773eb73a9b1206183751c0f73e84`
- Focused hardening tests: 31/31 PASS
- Existing gate tests: 31/31 PASS
- Full repository suite: 322/322 PASS
- All workflow steps: SUCCESS

## Artifact

- Artifact ID: `16588874820`
- Artifact name: `mx-atom-gate-hardening-48912561194-a4a84121dd34773eb73a9b1206183751c0f73e84`
- GitHub digest: `sha256:30be74cd07cf1187cd32c6919810253515d8fc48ba349245faa9a25f478b1b31`
- Downloaded ZIP bytes SHA-256: `30be74cd07cf1187cd32c6919810253515d8fc48ba349245faa9a25f478b1b31`
- Result: exact digest match; artifact was not expired when checked.
- Artifact evidence states `EVENT=push`, tested SHA equals the Push CI HEAD, and synthetic merge SHA is empty.

## PR CI

No `pull_request` run was returned for the tested SHA. The workflow file is present on the mission branch, not on the unchanged default branch `main`. GitHub requires the PR workflow to be available from the base/default branch for normal PR-trigger execution. Updating Main was explicitly outside this mission's authority. Therefore PR CI is `NOT_VERIFIED`, not PASS.

## Controller interface

The evaluator requires a `GitHubEvidenceController` and checks live run/job IDs, event, head SHA, conclusions, step results, artifact metadata/digest and downloaded bytes. Unit tests use a fake Controller to exercise the contract. A production authenticated GitHub API adapter remains unimplemented. The successful GitHub Actions run above was independently queried through GitHub's run/job/step/artifact endpoints during this audit; this is not the same as wiring that live API adapter into the evaluator.
