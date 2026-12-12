# M2 Live GitHub Controller Adapter — Architecture

## Trust boundary
The adapter is a read-only evidence collector. It does not merge PRs, mutate refs, dispatch workflows, rerun jobs, access repository secrets, or deploy. It authenticates with a least-privilege GitHub token supplied by the caller through an environment variable. Token values are never returned, serialized, or logged.

## Components
1. `GitHubAPITransport`: HTTPS-only REST transport, API-version and Accept headers, bounded timeout, bounded response size, typed failures. Authorization is attached only to api.github.com requests. Artifact redirect handling must not forward the token to a non-GitHub host.
2. `GitHubController`: repository/PR/commit/run/job/step/artifact read operations.
3. `PRRunBinding`: checks repository identity, PR number, open PR state, exact PR head SHA, expected base SHA, pull_request event, run id, run head SHA / synthetic merge SHA, embedded PR association, and commit existence. Missing or multiple associations fail closed.
4. `JobStepEvidence`: verifies job belongs to run and every required step is present, completed and successful. It does not treat a successful run summary as proof of successful steps.
5. `ArtifactIntegrity`: verifies artifact ID/run association/name/expiry, GitHub SHA-256 digest, downloaded ZIP bytes SHA-256 and optional manifest's tested SHA.
6. `EvidenceManifest`: records exact repo/PR/head/base/merge/run/event/job/steps/artifact metadata and digests; no token or secret values.

## Pull request SHA semantics
For a pull_request run, the PR head SHA and synthetic merge SHA are separate fields. The PR API supplies the head and base SHA. GitHub's Actions workflow-run API `head_sha` for a pull_request run is expected to equal the PR head SHA (not the synthetic merge SHA); the embedded pull_requests association also binds the run to the requested PR and head. The synthetic merge SHA is the event-context `github.sha` and must be captured in a digest-verified artifact manifest. The adapter must not assume PR `merge_commit_sha` is populated for an open PR. A run cannot pass by matching only the head SHA; the artifact manifest must separately bind the synthetic merge SHA and checked-out SHA. A checkout SHA claim must equal the intended PR head when the workflow explicitly checks out the head; if the workflow checks out the synthetic merge ref, that policy must be declared and verified separately. This adapter does not guess.

## Fail-closed rules
- 401/403/404/429/5xx, timeout, malformed JSON, missing fields, expired artifact, digest mismatch, multiple PR associations, unexpected event, wrong repo, stale SHA, absent job/step or incomplete pagination => evidence unavailable / BLOCKED.
- No retry may convert a failure into success without preserving the final response and attempt history.
- No token-bearing URL or Authorization header is emitted.
- Artifact redirect host must be allowlisted; credentials are stripped on cross-host redirects.
- API results are observations, not owner approvals or reviewer identity proof.

## Test separation
- Fake transport tests: deterministic, offline, no credentials; validate parsing, binding, errors, timeout and digest mismatch.
- Live integration tests: opt-in only, require `MX_GITHUB_LIVE_TEST=1`, repository/PR/run identifiers and read-only token. They query real GitHub and emit sanitized evidence. Live tests are never silently replaced by fakes.
- Fake tests passing does not establish Live Integration PASS.

## Current constraints
The connector exposes GitHub API reads and artifact download, but this implementation is committed to the mission branch and has not yet been executed in a GitHub Actions run. Until fake tests and separately opted-in live tests run against real evidence, M2 verdict remains PARTIAL/BLOCKED as appropriate.
