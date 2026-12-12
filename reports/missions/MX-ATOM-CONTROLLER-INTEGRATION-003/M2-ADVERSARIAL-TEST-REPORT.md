# M2 Adversarial Test Report

## Execution status
**NOT RUN.** The test cases below describe authored deterministic fake tests and required adversarial cases. No test count is reported as passed. No CI run, job, step or artifact was produced during this session.

## Authored fake tests (10 methods)
| Test | Expected outcome | Execution |
|---|---|---|
| Exact PR/head/base/merge/run binding | Accept only exact association | NOT RUN |
| Wrong event (push instead of pull_request) | BLOCKED | NOT RUN |
| Multiple PR associations | BLOCKED | NOT RUN |
| Wrong PR head SHA | BLOCKED | NOT RUN |
| Required job step success | Accept complete successful step list | NOT RUN |
| Missing required step | BLOCKED | NOT RUN |
| Artifact downloaded bytes digest | Accept exact SHA-256 | NOT RUN |
| Artifact digest mismatch | BLOCKED | NOT RUN |
| Missing artifact | BLOCKED | NOT RUN |
| Head SHA equals merge SHA | BLOCKED | NOT RUN |

## Additional adversarial cases required but not yet implemented/executed
1. Token must not be forwarded to a cross-host artifact redirect; reject HTTP and non-allowlisted redirect hosts.
2. API timeout, 401, 403, 404, 429 and 5xx; no success fallback.
3. Malformed JSON, duplicate fields, missing repository identity and wrong repository.
4. Changed PR head after run creation; stale run must BLOCK.
5. Changed synthetic merge SHA; stale run must BLOCK.
6. Run missing PR association, duplicate association, wrong base SHA and wrong event.
7. Job missing, job bound to another run, failed/cancelled/in-progress job.
8. Step missing, skipped, failed, cancelled, in-progress or duplicate step names.
9. Artifact expired, wrong artifact/run ID, duplicate artifact ID, missing GitHub digest.
10. Downloaded ZIP digest mismatch, invalid ZIP, missing/duplicate manifest and manifest tested-SHA mismatch.
11. Pagination truncation and total_count mismatch.
12. Rate limit and secondary rate limit.
13. Secret/token absence; token must never appear in exception text, output or evidence JSON.

## Redirect hardening change
The adapter was amended to disable automatic redirects on authenticated requests and handle the artifact redirect as a separate request without Authorization, after HTTPS and host validation. Commits:
- `01536b690aeec4fb88caad981933d37539a7175e`
- `793ce44afe90c76fcbfa55e25f6f402b53880181`

This is a source-level correction only. It has not been executed or proven by an adversarial transport test.

## Verdict
**ADVERSARIAL TESTS: NOT VERIFIED.** No fake or live test execution evidence is available. This report must not be interpreted as a PASS.
