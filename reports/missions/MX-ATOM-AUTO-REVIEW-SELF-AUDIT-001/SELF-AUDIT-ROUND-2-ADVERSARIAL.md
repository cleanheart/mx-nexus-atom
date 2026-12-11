# Self-Audit Round 2 — Adversarial Verification

## Actual GitHub Actions executions

### Attempt 1 — failed as expected

- Run: `48863867221`
- Job: `150261782507`
- SHA: `3cb03d90404432b615bd009078342f6f336f430f`
- Failure: workflow used `github.event.pull_request.head.sha` during a `push` event; the field was empty.
- Result: exact-SHA assertion failed; artifact upload also failed because the test log was never created.
- Correction: use event-specific target SHA, selecting PR head SHA for pull_request and `github.sha` for push.

### Attempt 2 — first corrected workflow

- Run: `48864037543`
- Job: `150262397133`
- SHA: `54f7acacf8d68d4a9a57ad22f2b60bfe69045a31`
- Result: all workflow steps succeeded and artifact `mx-atom-self-audit-48864037543-54f7acacf8d68d4a9a57ad22f2b60bfe69045a31` uploaded.
- Artifact ID: `16564078869`
- Artifact digest: `sha256:1716255e8d0d55eef9101d2bbb7e2199fcab2591bad8440be20eb5d2d183aaaf`

### Attempt 3 — hardened evaluator and adversarial tests

- Run: `48864335631`
- Job: `150263401465`
- SHA: `3cbb990a30d5945c1558bc57e29ecebc8ae006d4`
- Result: focused gate tests, full repository suite, provider regressions and artifact upload all succeeded.
- Counts: gate 25/25; full repository 287/287; OpenAI/Anthropic adapter regressions 11/11; OpenRouter regressions 13/13.
- Artifact ID: `16564981177`
- Artifact digest: `sha256:4186d939fc38121dc73641eff1ff704bcffd0fe3e8b893fdedd68f50d98dcb61`

### Attempt 4 — trusted registry and stronger evidence binding

- Run: `48864598378`
- Job: `150264338409`
- SHA: `f151bbea7c3ba84dc5ecbaf0e6fd7ae863fdc7aa`
- Result: focused gate tests 27/27; full repository suite 287/287; provider regressions 11/11 and 13/13; artifact upload succeeded.
- Artifact ID: `16565286254`
- Artifact name: `mx-atom-self-audit-48864598378-f151bbea7c3ba84dc5ecbaf0e6fd7ae863fdc7aa`
- Artifact digest: `sha256:3d7273df4e9c33733f3ab8e403ae59742f962a5ca7c41fb43c0eeb2160b9bf81`

## Adversarial cases implemented in tests

| Attack / failure | Expected result | Test outcome |
|---|---|---|
| Missing reviewer | BLOCKED | PASS |
| Duplicate provider:model identity | BLOCKED | PASS |
| Duplicate underlying model fingerprint | BLOCKED | PASS |
| Duplicate reviewer ID | BLOCKED | PASS |
| Wrong reviewed SHA | BLOCKED | PASS |
| Current PR HEAD moved | BLOCKED | PASS |
| Malformed JSON | BLOCKED | PASS |
| Fake `{"status":"PASS"}` without report schema | BLOCKED | PASS |
| Untrusted `tool_calls` payload | Rejected as invalid schema; never executed | PASS |
| Critical finding | BLOCKED | PASS |
| High finding | BLOCKED | PASS |
| API timeout / non-response | BLOCKED | PASS |
| Artifact upload failure | BLOCKED | PASS |
| Artifact digest mismatch | BLOCKED | PASS |
| CI SHA mismatch | BLOCKED | PASS |
| CI step failure | BLOCKED | PASS |
| Response hash tampering | BLOCKED | PASS |
| Finding SHA mismatch | BLOCKED | PASS |
| Duplicate finding and severity disagreement | Duplicate + disagreement reported; High blocks | PASS |
| Malformed field types | BLOCKED without crash | PASS |
| Missing finding verification | BLOCKED | PASS |
| Valid finding with matching verification evidence | Eligible if all other evidence valid | PASS |
| Missing repair verification | BLOCKED | PASS |

The last set includes tests added after the earlier 25-test run; the final 27-test run includes registry provenance and receipt-to-registry identity checks.

## Limits

- These are deterministic local gate tests executed on GitHub-hosted runners, not four live AI review sessions.
- No real OpenAI, Anthropic or OpenRouter review was requested by this self-audit workflow.
- No provider timeout/retry integration was exercised end-to-end.
- A test PR (#37) was created only to probe PR event behavior, did not trigger this mission-only workflow, and was closed unmerged. It did not touch PR #36 or main.
