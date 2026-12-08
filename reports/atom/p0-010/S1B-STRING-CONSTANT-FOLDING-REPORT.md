# MX-ATOM P0-010 S1B — String constant folding implementation and independent review

**Recommendation: ACCEPT for S1B only.** Code/test exact SHA passed local and GitHub verification; no merge, release or Owner acceptance. P0-010 as a whole remains open. Cyclic full-pipeline runs are observations of the pinned compiler/VM and not proof of frozen MXBC 2.0 cyclic conformance.

**Branch:** `mission/atom-string-folding-p0-010-s1b`  
**Exact base:** `6cec568c534fc29d1d63b684010b93094a08d271`  
**Exact implementation/reviewed/tested SHA:** `83c1860b8e5a1c57bb8977119a072ec67181ddb6`  
**[Complete base-to-implementation diff](https://github.com/cleanheart/mx-nexus-atom/compare/6cec568c534fc29d1d63b684010b93094a08d271...83c1860b8e5a1c57bb8977119a072ec67181ddb6)** (one commit before this documentation). Remote contents read back and matched locally tested sources exactly.

| Changed file | Change | Git blob after |
|---|---|---|
| [`mx/constant_folding_v2.py`](https://github.com/cleanheart/mx-nexus-atom/blob/83c1860b8e5a1c57bb8977119a072ec67181ddb6/mx/constant_folding_v2.py#L17-L62) | +31 / −17. Shared immutable traversal handles Assign, both If arms, While, For initializer/condition/update/body; recursively folds call arguments and unary operands. String concat and equality rules and per-concat UTF-8 byte limit unchanged. | `ff872f4b204d4d004fccf6bdda0d69477da804d6` |
| [`tests/test_for_loop_p010.py`](https://github.com/cleanheart/mx-nexus-atom/blob/83c1860b8e5a1c57bb8977119a072ec67181ddb6/tests/test_for_loop_p010.py#L264-L364) | +107 / −1. Six focused regression methods and a parse→typecheck→CFG compile (including folding)→verify→encode→decode→verify→VM helper. | `3dab8942d2030ac5398b5642d35fc2c5839a1e4c` |

Stateful scopes, loop execution order, AST definitions, parser grammar, CFG compiler/verifier, encoder/decoder, opcodes/header and VM were not edited. For/while loops now see folded Bool guards; supported expressions in initializer/update and nested body fold with original span. Existing compile-time size check stays 65,536 UTF-8 bytes per concatenated String; runtime String is not introduced.

## Test evidence

Local Linux x86_64 CPython 3.12.16; GitHub-pinned snapshot with all 46 files in the tests tree and verified source/fixtures, 120 blobs, then the exact two-file patch. `PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0`. Full discovery count agrees with exact-commit GitHub CI.

| Execution | Actual |
|---|---|
| `python3 -m unittest tests.test_for_loop_p010 tests.test_string_constant_folding_p007 -v` | **43/43 OK**, including 29 focused P0-010 and 14 P007 |
| `python3 -m unittest discover -s tests -v` | **483/483 OK**, including integer/Bool/loop regression suites |
| Base-folder negative control, only new tests copied into exact base: `python3 -m unittest tests.test_for_loop_p010 -k s1b -v` | **6 methods exercised; expected FAIL**: 8 pipeline-subcase `CFGCompileError: Unsupported expression StringLiteral`, one missing size diagnostic and one unfolded AST assertion (9 errors, one failure across parameterized methods). With fix **all six methods OK**. |
| **[Actions #238](https://github.com/cleanheart/mx-nexus-atom/actions/runs/48069801948)**, [compiler job 147489425616](https://github.com/cleanheart/mx-nexus-atom/actions/runs/48069801948/job/147489425616) | **SUCCESS, 483 full / 29 focused**, Linux x86_64. Both raw checkout and recorded revision match `83c1860b8e5a1c57bb8977119a072ec67181ddb6`. Overlapping counts, not additive. |

The test helper checks encoded/decoded CFG verification, Int/Bool signature and local types and absence of String-named opcodes in both CFGs. Original AST remains unchanged; new Bool nodes preserve operand expression spans; For/body spans preserved. At 65,536 bytes the nested UTF-8 expression is accepted, and 65,537 raises `constant-fold` diagnostic at the outer concat span. This tests the existing **per-expression limit**, not an aggregate memory guarantee.

### Observed VM results (same six tests; non-invasive capture)

| Source case | Value | Instructions | Artifact bytes |
|---|---:|---:|---:|
| For String equality / inequality guard | 7 / 0 | 7 / 8 | 402 / 402 |
| While String equality / inequality guard | 7 / 0 | 5 / 5 | 353 / 353 |
| Nested for→while→if with concat/equality, Let / Assign initializer | 1 / 1 | 34 / 35 | 888 / 904 |
| String comparison as argument in unary for initializer | −7 | 15 | 625 |
| Nested 65,536-byte String boundary in while | 0 | 5 | 353 |

Local focused SHA-256 `5cd0b20ce2a9725a55ce8d91a6af7d22f3ee9c27ae45e317649ae6e7bf939572`; full `31444322b3cbfccd6a19612a24631a626e1c6d04a9305097279c8e71841bd767`; base negative `45257f16270df5444558831a8eceb660fed17325d29e7ef25877416ff9216fbe`; VM values `14f78b5cdfe727666849ec5f0697cc09fa8eccff2b7e1db101a124afb04f5a05`; reconstructed complete `diff -ru base s1b` `626b0c1ccbb5b8146384aa84ce87f7ed6454077c73ea4ae8627b851472d9181a`. Logs preserve two pre-commit test-authoring errors: wrong CFG field name (`param_types` vs `parameter_types`) and attempt to declare a same-name `let` when an outer local was already present in one fixture. Fixed test setup only; no product workaround and no assertion weakened. Both failures were local, not failed #238 runs.

## Independent review and remaining gates

Four actual slots including coordinator/test lead, implementation lead (independent base/patched smoke), compatibility lead, and final independent reviewer (also handled S1A coverage review). Final reviewer examined the exact committed two-file diff and judged **ACCEPT** for S1B, with no blocking findings. Graph/version, verifier budget and unrelated source-recursion work remain outside this patch. No parser changes, runtime String feature, MXBC amendment, merge, promotion, deployment, release, or broader Owner acceptance.

Separate **S1A coverage follow-up** remains non-green as submitted: [verification report](https://github.com/cleanheart/mx-nexus-atom/blob/fcb329eb150ba88a9379e616ef18633aba2284f9/reports/atom/p0-010/S1A-LOW-COVERAGE-VERIFICATION.md). That branch was not merged or used as S1B base. The earlier S1A implementation branch remained unchanged. Report commit after `83c1860b8e5a1c57bb8977119a072ec67181ddb6` is documentation only; the linked CI evidence above is pinned to the implementation SHA.
