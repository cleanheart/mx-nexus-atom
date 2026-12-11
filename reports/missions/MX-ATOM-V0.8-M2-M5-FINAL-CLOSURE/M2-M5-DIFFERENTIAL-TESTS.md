# MX-ATOM V0.8 — M2/M5 Differential and Adversarial Test Evidence

**Tested SHA:** `d8f3942ccc905e68a7b9a194c8e637a17bc105ba`  
**Push run:** 600 / `48795310296` / job `150018776486` — SUCCESS  
**PR run:** 601 / `48795319341` / job `150018806374` — SUCCESS

## Direct M2 Oracle coverage

The 15 tests in `IndependentOracleFunctionAndLoopTests` directly execute `independent_expected()` or the minimizer's replay path.

| Case | Expected behavior | CI result |
|---|---|---|
| Arithmetic expression | Return independently computed value | PASS |
| Valid function call | Execute function and return result | PASS |
| Multiple nested function calls | Evaluate nested argument calls and function body | PASS |
| Wrong argument count | Controlled rejection | PASS |
| Wrong argument type | Controlled rejection | PASS |
| Recursive call | Reject at depth limit | PASS |
| While loop | Correct accumulated result | PASS |
| For loop | Correct accumulated result | PASS |
| Nested For loops | Correct result with shared loop counter | PASS |
| While loop limit | Reject after configured bound | PASS |
| For loop limit | Reject after configured bound | PASS |
| Invalid While condition | Reject non-Bool condition | PASS |
| Invalid For condition | Reject non-Bool condition | PASS |
| Malformed source | Controlled parser/oracle rejection | PASS |
| Oracle/evaluator disagreement | Reject minimization replay | PASS |

M2 minimizer adversarial cases additionally cover original replay bypass attempt, forged expected/actual/signature/identity, original source with no reproducible failure, replay exception, forged candidate expected, same-delta different opcode and no-failure candidate.

## M5 adversarial coverage

The provenance suite checks missing/empty/malformed/mismatched digests, stale artifact digest, identity/core mismatch, source-map tampering, semantic-core forgery, structurally valid forged branch/jump targets, malformed input and CLI error behavior.

## Regression results on the same exact SHA

| Command / suite | Result |
|---|---:|
| Full repository: `python -m unittest discover -s tests -v` | **831/831 PASS** |
| M2 focused (semantic identity + minimizer + campaign + direct Oracle) | **52/52 PASS** |
| M5 provenance-chain | **26/26 PASS** |
| Combined M2/M5 adversarial module | **41/41 PASS** |
| P0-010 counted For loop | **29/29 PASS** |
| Language v0.2 | **17/17 PASS** |
| Integrated compiler/runtime | **11/11 PASS** |
| Compiler vertical slice / bytecode | **13/13 PASS** |
| Structured control-flow compiler + CFG | **31/31 PASS** |
| V0.1 compatibility + bytecode | **14/14 PASS** |
| Frozen MXBC v2 contract | **4/4 PASS** |

Focused counts overlap with the full suite; do not add them together. The full suite count is the authoritative repository total.

## Exact event and job evidence

Both events ran the same tested SHA `d8f3942ccc905e68a7b9a194c8e637a17bc105ba`:

- Push event: run number 600, run ID `48795310296`, job ID `150018776486`, conclusion SUCCESS.
- Pull-request event: run number 601, run ID `48795319341`, job ID `150018806374`, conclusion SUCCESS.

All 17 named workflow steps, including test commands and revision recording, completed successfully in both jobs. No test failure was hidden. No local ChatGPT-runtime test execution is claimed; evidence comes from GitHub Actions logs.
