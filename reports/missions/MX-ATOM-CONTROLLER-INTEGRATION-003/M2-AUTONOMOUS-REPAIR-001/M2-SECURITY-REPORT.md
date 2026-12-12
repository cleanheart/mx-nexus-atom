# M2 Security Report

Tested HEAD: `aae76c94da369229435b5b3a4bff670cbfbd46bc`

## Controls verified

- Runner permissions: `contents: read`, `pull-requests: read`, `actions: read`.
- Checkout is pinned to exact pushed commit and `persist-credentials: false`.
- Third-party Actions are pinned to full commit SHAs.
- No fork PR secret access, no `pull_request_target`, no repository secret values read or printed.
- API token supplied only as an ephemeral GitHub Actions token to the opt-in Live Test; no token value logged.
- Redirect host is validated and Authorization is not forwarded to redirected download host.
- API errors are sanitized.
- Main, Contract, PR #36 and PR #38 were not modified by this mission.

## Trust limitation

The test runner workflow itself resides on the Controller mission branch. Its `workflow_sha` equals the tested commit. PR #38's workflow definition is also not present on Main. Therefore neither is claimed as a Main-anchored independent trust source. The test logs and artifacts are genuine GitHub Actions evidence and independently retrievable through GitHub API, but workflow authorship/trust remains PARTIAL/BLOCKED pending a trusted Main-side runner or signed attestation.

Security verdict: no observed secret exposure; execution permissions are read-only; workflow provenance is not fully trusted.
