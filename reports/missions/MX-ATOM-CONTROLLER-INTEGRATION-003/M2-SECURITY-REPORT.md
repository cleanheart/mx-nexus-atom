# M2 Security Report

## Implemented controls
- Adapter is read-only; no merge, ref update, workflow dispatch, rerun, release or deployment methods.
- Token is read from environment; missing token fails closed.
- API calls are HTTPS and restricted to api.github.com.
- HTTP errors are reduced to status-only exception codes; response bodies and authorization headers are not included in error text.
- No GitHub Secrets endpoints are called and no secret values are read.
- PR binding requires the exact repository, PR number, open state, head SHA, base SHA, synthetic merge SHA, pull_request event and a unique run-to-PR association.
- Job/run binding, step status/conclusion, artifact run association, expiry, GitHub digest and downloaded bytes digest are checked.
- Fake and opt-in live tests are separate. Live tests are not enabled by default.

## Security gaps not yet closed
- Source now disables automatic redirects for authenticated requests and follows artifact redirects using a separate unauthenticated request after HTTPS and host allowlist checks. This correction is not yet covered by an executed adversarial transport test.
- The API client needs a dedicated adversarial transport test proving credentials are never forwarded across redirects.
- API pagination is currently fail-closed when total_count differs from first-page result count; multi-page collection is not implemented yet. Large runs therefore block rather than pass.
- Rate-limit reset, retry/backoff and secondary rate-limit handling need explicit tests.
- Live token scope/permissions have not been independently inspected. Use a read-only token only.
- Open-PR merge SHA behavior must be confirmed against actual run metadata before relying on the synthetic merge binding.

## Safety invariants
- Never put tokens, secrets, Authorization headers, or signed artifact URLs into evidence manifests or logs.
- Never enable secrets for fork PRs.
- Never use pull_request_target.
- Never infer Rulesets absence from HTTP 403.
- No automatic merge.
- No claim of four independent reviewers; M2 does not orchestrate AI reviewers.

**Security verdict: PARTIAL / NOT PRODUCTION-READY** pending redirect, pagination, rate-limit and live API adversarial verification.


## Repair-001 Workflow permissions

The exact-head PR #38 Run `48926469262` reported GITHUB_TOKEN permissions limited to Actions: read, Contents: read, PullRequests: read (plus GitHub Metadata: read). The workflow declares only `contents: read`, `pull-requests: read`, and `actions: read`. It contains no secret references and does not use `pull_request_target`. No secret value was read or logged. This is workflow-run evidence, not an independent repository-level settings audit.
