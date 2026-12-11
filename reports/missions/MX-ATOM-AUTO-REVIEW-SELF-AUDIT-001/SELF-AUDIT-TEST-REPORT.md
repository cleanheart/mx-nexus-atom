# Self-Audit Test Report

## Latest verified exact-HEAD run before this report refresh

- Workflow run: `48865331729`
- Job: `150267020681`
- Event: `push` on the isolated mission branch
- Tested SHA: `cbb9bae189ed19858d05f9cb93b60fac40b50ba8`
- Conclusion: SUCCESS
- All workflow steps completed, including exact target SHA assertion and artifact upload.

| Test group | Result |
|---|---:|
| New adversarial gate tests | 27/27 PASS |
| Full repository unittest suite | 287/287 PASS |
| Existing OpenAI/Anthropic adapter tests | 11/11 PASS |
| Existing OpenRouter adapter tests | 13/13 PASS |

Counts overlap; do not add them to derive a unique test total.

## Artifact

- Name: `mx-atom-self-audit-48865331729-cbb9bae189ed19858d05f9cb93b60fac40b50ba8`
- ID: `16563343919`
- Size: 758 bytes
- GitHub SHA-256 digest: `754c2448f8a5a268dacd6c2776166cb992c41a25c20aed6cd4ca2b316ae668c2`
- Retention expiry: 2026-12-25T20:07:02Z
- [GitHub Actions run](https://github.com/cleanheart/mx-nexus-atom/actions/runs/48865331729)

## Prior failed attempt retained

Run `48863867221` failed at exact-SHA assertion due to the push/PR event context bug. This is recorded as a reproduced defect, not hidden.

## Scope limits

The successful run proves the committed evaluator and test suite execute on GitHub Actions. It does not prove four live AI providers responded, provider retry/backoff works, or a Section PR review pipeline is active.
