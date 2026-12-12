# M2 Code Verification Report

Tested source commit: `aae76c94da369229435b5b3a4bff670cbfbd46bc`

## Verified behavior

- PR metadata is bound to requested PR number and repository.
- PR head and base SHA are checked against exact expected values.
- Synthetic merge SHA is checked against GitHub PR API `merge_commit_sha`.
- Pull-request run event, head SHA, status, conclusion and unique PR association are required.
- PR head and base commits are fetched and SHA-checked.
- Jobs must be present; pagination must be complete; job and step schemas are validated.
- Non-required skipped steps are allowed; required steps must exist and complete successfully.
- Artifact identity, run binding, expiry state, name, GitHub digest and downloaded bytes are checked.
- Manifest schema, tested implementation SHA, event fields and duplicate JSON keys are checked.
- API errors are sanitized; missing token, timeout, 403/404, unsafe redirect and credential forwarding are covered by Fake Tests.

## Exact-head result

GitHub Actions Run `48927906044`, Job `150482781695`, event `push`, checked out exact SHA `aae76c94da369229435b5b3a4bff670cbfbd46bc`. The job completed successfully.

Source SHA-256 values from the runner manifest:

- `mx/github_controller.py`: `bca53b47e1f23299334e8e3680e965c9a7fa07ec663a007d52acfd4625228f54`
- `tests/test_github_controller_fake.py`: `8fcbcdb1f6c977c6ce83e0773475a87858bd1f7d58baa7ed66e76d5142a78979`
- `tests/test_github_controller_live.py`: `ede8b69114f5b547a2a85d33894679ae6a493f6480d29eef350a2a3aaf919e2c`

Code verdict: PASS for the tested scope. Independent workflow provenance remains a separate Evidence Trust limitation.
