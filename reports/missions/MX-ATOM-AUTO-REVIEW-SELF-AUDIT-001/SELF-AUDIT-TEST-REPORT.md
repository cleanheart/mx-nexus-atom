# Self-Audit Test Report

## Final verified run for the executable gate version

- Workflow run: `48864598378`
- Job: `150264338409`
- Tested SHA: `f151bbea7c3ba84dc5ecbaf0e6fd7ae863fdc7aa`
- Conclusion: SUCCESS
- Steps: exact checkout, Python setup, exact-SHA assertion, focused gate tests, full repository suite, provider adapter regressions, artifact upload — all completed successfully.

| Test group | Result |
|---|---:|
| New adversarial gate tests | 27/27 PASS |
| Full repository unittest suite | 287/287 PASS |
| Existing OpenAI/Anthropic adapter tests | 11/11 PASS |
| Existing OpenRouter adapter tests | 13/13 PASS |

Counts overlap; do not add them to derive a unique test total.

## Artifact

- Name: `mx-atom-self-audit-48864598378-f151bbea7c3ba84dc5ecbaf0e6fd7ae863fdc7aa`
- ID: `16565286254`
- Size: 759 bytes
- SHA-256: `3d7273df4e9c33733f3ab8e403ae59742f962a5ca7c41fb43c0eeb2160b9bf81`
- Retention expiry shown by GitHub: 2026-12-25T20:02:46Z

## Additional failed run retained as evidence

Run `48863867221` failed at exact-SHA assertion due to the push/PR event context bug. This is retained as a reproduced defect, not hidden or reclassified as success.

## Scope limits

The successful run proves the committed evaluator and test suite execute on GitHub Actions. It does not prove four live AI providers responded, the provider retry system works, or a Section PR review pipeline is active.
