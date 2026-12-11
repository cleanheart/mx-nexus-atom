# Self-Audit Test Report

## Final exact-HEAD verification

- Workflow run: `48865147713`
- Job: `150266395017`
- Event: `push` on the isolated mission branch
- Tested SHA: `a7a27e8e82596847411fa8f3017f4681289b76bd`
- Conclusion: SUCCESS
- All eight workflow steps completed successfully, including exact target SHA assertion and artifact upload.

| Test group | Result |
|---|---:|
| New adversarial gate tests | 27/27 PASS |
| Full repository unittest suite | 287/287 PASS |
| Existing OpenAI/Anthropic adapter tests | 11/11 PASS |
| Existing OpenRouter adapter tests | 13/13 PASS |

Counts overlap; do not add them to derive a unique test total.

## Exact-HEAD artifact

- Name: `mx-atom-self-audit-48865147713-a7a27e8e82596847411fa8f3017f4681289b76bd`
- ID: `16565410506`
- Size: 759 bytes
- GitHub SHA-256 digest: `136cae10d9395fedbccfa5547ef42a896a89d3219855ef1092522a87b4b873d9`
- Retention expiry: 2026-12-25T20:05:59Z
- [GitHub Actions run](https://github.com/cleanheart/mx-nexus-atom/actions/runs/48865147713)

## Prior iteration evidence

- Run `48863867221` failed at exact-SHA assertion due to the push/PR event context bug.
- Run `48864037543` passed after event-specific SHA selection.
- Run `48864335631` passed with 25 focused tests and 287 full-suite tests.
- Run `48864598378` passed with 27 focused tests and 287 full-suite tests after identity/prompt/artifact hardening.

## Scope limits

The successful exact-HEAD run proves the committed evaluator and test suite execute on GitHub Actions. It does not prove four live AI providers responded, provider retry/backoff works, or a Section PR review pipeline is active.
