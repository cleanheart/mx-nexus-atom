# Self-Audit Test Report

## Latest exact-HEAD run before this report refresh

- Workflow run: `48865528897`
- Job: `150267715308`
- Event: `push` on the isolated mission branch
- Tested SHA: `ce0b5bb40daa24baabb251b97d398bc2c09ed619`
- Conclusion: SUCCESS
- Exact event target SHA assertion, focused tests, full suite, provider regressions and artifact upload all completed successfully.

| Test group | Result |
|---|---:|
| New adversarial gate tests | 27/27 PASS |
| Full repository unittest suite | 287/287 PASS |
| Existing OpenAI/Anthropic adapter tests | 11/11 PASS |
| Existing OpenRouter adapter tests | 13/13 PASS |

Counts overlap; do not add them to derive a unique test total.

## Artifact

- Name: `mx-atom-self-audit-48865528897-ce0b5bb40daa24baabb251b97d398bc2c09ed619`
- ID: `16565425964`
- Size: 759 bytes
- GitHub SHA-256 digest: `fa20bd5343abb67f3f353202560b69c721c72564abbd776a3c8f1124b61ff7ba`
- Retention expiry: 2026-12-25T20:08:05Z
- [GitHub Actions run](https://github.com/cleanheart/mx-nexus-atom/actions/runs/48865528897)

## Prior failed attempt retained

Run `48863867221` failed at exact-SHA assertion due to the push/PR event context bug. This is recorded as a reproduced defect, not hidden.

## Scope limits

The successful run proves the committed evaluator and test suite execute on GitHub Actions. It does not prove four live AI providers responded, provider retry/backoff works, or a Section PR review pipeline is active.
