# M2 Adversarial Test Report

## Execution status
**NOT RUN.** The test cases below describe authored deterministic fake tests and required adversarial cases. No test count is reported as passed. No CI run, job, step or artifact was produced during this session.

## Authored fake tests (27 methods)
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
| Failed workflow run conclusion | BLOCKED | NOT RUN |
| Event manifest PR/head/base/synthetic-merge binding | Accept only exact manifest binding | NOT RUN |
| Expected synthetic merge SHA is preserved (regression) | Exact argument retained in evidence | NOT RUN |
| Missing/undefined SHA | BLOCKED | NOT RUN |
| Wrong base SHA | BLOCKED | NOT RUN |
| Missing PR association | BLOCKED | NOT RUN |
| Wrong PR association number | BLOCKED | NOT RUN |
| Stale run head | BLOCKED | NOT RUN |
| Missing job | BLOCKED | NOT RUN |
| Failed step | BLOCKED | NOT RUN |
| Expired artifact | BLOCKED | NOT RUN |
| Manifest tampering | BLOCKED | NOT RUN |
| Missing token | BLOCKED | NOT RUN |
| API 403/404 | Sanitized BLOCKED | NOT RUN |
| API timeout | Sanitized BLOCKED | NOT RUN |
| Artifact redirect host violation | BLOCKED without credential forwarding | NOT RUN |

## Repair-001 exact-head CI evidence
- Run `48926230310`, PR #38 Event `pull_request`, run head `501fe487b3f4d87219e5bac6c2eb9816b18c86f3`, Job `150477279252`.
- Result: **FAIL** at workflow static validation; the static check matched the literal forbidden-trigger name in its own source. Fake and Live tests were skipped because source/tests are `NOT_PRESENT` in the workflow-only PR.
- Correction committed to Workflow PR head `019d0007a282bc0154ad86b64745deb1963c21ef`. A new run for that exact head is not yet visible.

## Real CI evidence from separate workflow-only PR #38
- Run: `48925268872`; Job: `150474120699`; Event: `pull_request`; tested PR head: `71f9c6820cdcb811bf7821f4168a225441b29a1a`.
- Job conclusion: success; every reported step completed successfully.
- Focused fake-controller target: **0 tests discovered** (therefore no M2 fake test pass).
- Opt-in live test target: **0 tests discovered** on the workflow-only branch.
- Full repository suite: **260 tests, 260 passed**.
- The PR was subsequently updated to add a nonzero test-discovery guard and to avoid self-triggering on workflow-only edits. The above run is for the prior PR head and is not current-head evidence.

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

## Current workflow-only exact-head CI
- PR #38 exact head `14852c805059af487552e21724447520a5897551`; Run `48926469262`; Job `150478072588`; Event `pull_request`; job success.
- Static validation and exact checkout PASS. Source/test detection is `NOT_PRESENT`; 27 fake tests were not executed. Live API and full suite skipped.
- Artifact `16595553559` downloaded; GitHub digest and ZIP SHA-256 match `2c718f72d07b1964d19aa116eb44a6e1c8ddf610ec8ce02a872debdaf9ef548a`.

## Verdict
**ADVERSARIAL TESTS: NOT VERIFIED.** 27 fake test methods are authored; none have been executed against the M2 source. The workflow-only run did not contain the M2 tests; zero targeted tests were discovered. Full-suite 260/260 PASS is unrelated to M2 adapter tests. This report must not be interpreted as a PASS.
