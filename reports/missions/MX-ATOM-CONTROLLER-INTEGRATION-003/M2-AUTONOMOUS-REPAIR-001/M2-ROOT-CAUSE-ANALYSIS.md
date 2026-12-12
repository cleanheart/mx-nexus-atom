# M2 Root Cause Analysis

Mission: `MX-ATOM-CONTROLLER-INTEGRATION-003-M2-AUTONOMOUS-REPAIR-001`

Repository: `cleanheart/mx-nexus-atom`

Tested implementation HEAD: `aae76c94da369229435b5b3a4bff670cbfbd46bc`

## Baseline reconciliation

GitHub API confirmed Controller Branch HEAD `e9402b703f84a8732b1059a585b966cb8b93a49e` had parent `2d498eb1d155001a54e0e76a4f565678b7d1ca69`. The latter was the previous report snapshot; the former added the final audit snapshot to the changelog. The apparent mismatch was chronological, not a divergent branch pointer.

## Confirmed root causes and repairs

1. `tests/test_github_controller_fake.py` contained a literal backslash-n sequence inside the fixture dictionary. Python raised SyntaxError during import. Replaced it with a real newline.
2. `verify_jobs_and_steps()` treated every skipped workflow step as failure. A workflow-only PR legitimately skips source-dependent tests. It now accepts skipped non-required steps and still rejects skipped required steps.
3. `verify_pr_run()` accepted the supplied synthetic merge SHA without comparing it to the GitHub PR API. It now requires exact equality with `pull_request.merge_commit_sha`.
4. API response structures and PR association objects were not consistently type-checked. Added fail-closed mapping/schema validation for PR, commit, run, jobs, job steps, associations and artifact metadata.
5. Python's default JSON decoder accepts duplicate object keys. Evidence manifest parsing now rejects duplicate keys.
6. Redirect response objects were not closed, producing ResourceWarnings. Responses are now closed. The redirect test proves Authorization is present only on the API request and absent on the redirected download request.

## Resolution

All listed repair items were fixed on the Controller mission branch and verified on exact HEAD `aae76c94da369229435b5b3a4bff670cbfbd46bc`. No Main, Contract, PR #36 or PR #38 content was changed by this mission.
