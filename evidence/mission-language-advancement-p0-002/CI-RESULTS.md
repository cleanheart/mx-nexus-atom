# CI Results — Mission P0-002

Final candidate SHA: `6dea33cc6f1999b0c0020c4a0db2205261e532d7`

Workflow: **ATOM compiler and full regression**  
Workflow file: `.github/workflows/atom-compiler-ci.yml`  
Workflow ID: `437685292`  
Successful run: [47967456441](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47967456441)  
Run number: 134  
Event: `push` on `mirror/atom-language-advancement-p0-002-run`  
Conclusion: **success**.

The exact same commit SHA was fast-forwarded to PR #13's development branch `mission/atom-language-advancement-p0-001`. The CI execution therefore tested the exact final PR source SHA; no source differences exist between the tested commit and PR head.

## Completed jobs

Single job `compiler` completed successfully. Completed steps:
1. Checkout — success
2. Setup Python 3.11 — success
3. Host architecture — success
4. Full repository test suite — success (367 tests)
5. ATOM language v0.2 — success (17 tests)
6. Integrated v0.2 compiler/runtime — success (11 tests)
7. Compiler vertical-slice tests — success (13 tests)
8. Structured control-flow compiler and CFG verifier — success (25 tests)
9. Explicit v0.1 compatibility regression — success (14 tests)
10. Frozen MXBC v2 contract tests — success (4 tests)
11. Tested revision record — success

Run job ID: `147144725980`.

## Failed diagnostic runs

- [47967030656](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47967030656), SHA `5c034db7b218aef0de69164f2d6697d3f759d546`: failed on test module SyntaxError caused by a literal escaped newline.
- [47967141537](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47967141537), SHA `90d584b3832942e111bc1d9adf61c3b258e9af16`: failed the TYPES assertion because expected bytes were represented as literal backslash text.
- [47967144043](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47967144043), same SHA and same assertion failure.

Both defects were corrected before the final SHA. They are preserved here rather than hidden.
