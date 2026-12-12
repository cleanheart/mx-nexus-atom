# MX-ATOM-GLOBAL-P0-001 — GitHub & ATOM Audit / Evidence Report

Audit date: 2026-12-02
Auditor: MX NEXUS external engineering review
Scope: read-only audit of the current MX ATOM GitHub source, PR #4, CI evidence, and the MX-MISSION control record; plus a separately authorized Mirror-only compiler vertical slice.
Status: AUDIT EVIDENCE RECORDED — GLOBAL MISSION NOT CLOSED.

## 1. Safety boundary

- No change was made to main.
- No merge, release, publication, deployment, or production change was made.
- Compiler work is isolated to branch mirror/atom-native-compiler-p0-001 and draft PR #5.
- No paid API call or external AI provider receipt was fabricated.
- PR #4 remains open/draft; PR #5 remains open/draft.
- All technical PASS labels below are limited to the exact CI run, commit, and test command cited.

## 2. Repository control record

Repository: cleanheart/MX-MISSION
File: MISSION-CONTROL.md
Blob SHA: 6b50362b6050bb6f8eedc66f03119641073688e4

The current control record says canonical ATOM P0-001/P0-002 source and evidence recovery, independent encrypted backup and restore test, authenticated mobile PWA, AI provider registry, and Business/Research MVP remain unchecked. It records a prior verification run and explicitly says external AI receipts, Cloudflare deployment, independent backup, and authenticated PWA were not verified/complete. This report does not override those blockers.

Repository: cleanheart/mx-nexus-atom
Default branch: main
Audited current main commit: 10851ece0c7def258e8570d77eb39dc1b571edf4
Commit title: Test strict execution uses verified rebuilt IR identity
Commit status endpoint: pending / zero status contexts at time of inspection. Actions workflow runs are separately visible; a pending status object is not proof that all tests are absent.

## 3. Main-branch ATOM source inventory

The following files were fetched from main and their Git blob SHAs recorded:

| File | Blob SHA | Finding |
|---|---|---|
| mx/lexer.py | 92b1923fe1e92541d21ca68e04c937fa099f7317 | Token scanner; NFC and source offsets; restricted token set |
| mx/native.py | ad36f0de4f99e3893e48654d898df39a20af38c3 | Strict line-based parser/executor; SUM_EVEN only |
| mx/atom_language.py | 9530ae77169a00fc91d3cb8097bce84743219e52 | Invocation wrapper; still delegates to legacy parser/executor |
| mx/ir.py | bc528865db4f90ad190736334cf4e3d5b5fd3c11 | Typed IR with one operation SUM_EVEN |
| mx/semantics.py | 7e97964f4b9c5a152a8bf9ab2c7983f6ed963650 | Deterministic bounded SUM_EVEN evaluator |
| tests/test_lexer.py | 54a06839df563a3cd574159d0a710868cd48665a | Lexer unit tests present |
| tests/test_parser_integration.py | 20a3d46ba64f7743377033613325fdfed0a9111e | Parser integration tests present |
| tests/test_ir.py | b177328429e87fa383367de51688ad1c48411d52 | IR tests present |
| tests/test_semantics.py | 2b18fba6c837e7b5dc105e515a87fb900dfe5831 | Semantic tests present |
| tests/test_native.py | b907fa71a14b45f25bae4055a6b007673a29fb88 | Native subset tests present |

Language documents:
- docs/MX_GRAMMAR_V01.md blob b974f3ff759956a1c2d686f1b41e1d4fda41ae4f: explicitly says implemented subset, seven ordered declarations, SUM_EVEN only, line-based parser boundary.
- docs/MX_NATIVE_LANGUAGE_SPEC_BN.md blob 27788642ad4cc5a43ad8633c749ca658440c6237: explicitly says research design, not a complete compiler/interpreter.

Conclusion: ATOM has a real but narrow bootstrap prototype and several component tests. It is not yet a general-purpose language/compiler. The current source supports one operation and does not establish the four-language complete compiler vision.

## 4. PR #4 branch divergence and review

PR #4: https://github.com/cleanheart/mx-nexus-atom/pull/4
Title: MX ATOM: exact quote regression, Qarina architecture and native language roadmap
State: OPEN, DRAFT, not merged.
Head: mission/atom-reliability-2026-12-01 @ eec4c7f043fb7e08432b94029f7766fde83cf3da
Base: main; PR metadata base SHA 6396a2ca0c8f0404748ef27aa291e5d3e36aeed6
Current main at audit: 10851ece0c7def258e8570d77eb39dc1b571edf4

Comparison of current main to PR head:
- PR head ahead: 5 commits.
- PR head behind: 11 commits.
- Status: diverged.
- Changed files: 4; additions: 237; deletions: 0.
- No submitted PR reviews were returned by GitHub at audit time.

The 11-behind / 5-ahead values are not a merge conflict verdict. They mean each branch has commits the other does not. PR #4 should not be merged until its changes are reconciled with current main and independently reviewed.

## 5. PR #4 CI SHA investigation — resolved

Workflow run: https://github.com/cleanheart/mx-nexus-atom/actions/runs/46490741048
Event: pull_request
Run head SHA: eec4c7f043fb7e08432b94029f7766fde83cf3da
Run conclusion: success.
Job: 142102321792, conclusion success.
Reported test: exact_quote_bytes, 13 tests, 0 failures, 0 errors.

The report SHA c3fd3e6c913e32666522af3aa58edf134bb6be1f differs from the PR head SHA because it is GitHub's synthetic pull-request merge-test commit. Its commit message is "Merge eec4c7f... into 6396a2c..." and it has exactly those two parent commits. The workflow run metadata identifies eec4c7f as head_sha. Therefore this specific SHA difference is expected pull_request behavior, not evidence that a different PR branch was tested.

The run tested the PR against its then-current base 6396a2c, not today's main 10851ece. It did not test all repository suites; it ran only the exact quote workflow.

## 6. Prior ATOM verification record

Mission Control references run:
https://github.com/cleanheart/mx-nexus-atom/actions/runs/46292674240
Run conclusion: success; one test job completed successfully.
The Mission Control record associates this with earlier ATOM verification. It is historical evidence only and does not prove the present main revision or current full compiler.

## 7. Mirror compiler vertical slice

Mirror branch: mirror/atom-native-compiler-p0-001
Draft PR #5: https://github.com/cleanheart/mx-nexus-atom/pull/5
Base: main @ 10851ece0c7def258e8570d77eb39dc1b571edf4
Latest branch head at report preparation: ddbfa33c322e9830c7927de5f34a73c5d913d712
Branch comparison: 8 commits ahead, 0 behind.
PR #5 is open/draft and unmerged.

Added files:
- docs/architecture/atom-native-compiler-spec-v0.1.md
- docs/architecture/atom-compiler-verification-matrix-v0.1.md
- mx/bytecode.py
- mx/compiler.py
- mx/runtime.py
- tests/test_bytecode.py
- .github/workflows/atom-compiler-ci.yml

Implemented subset:
- ATOM v0.1 source -> existing parser -> typed IR -> MXBC v1.
- MXBC v1 currently encodes only SUM_EVEN followed by HALT.
- Deterministic decoder rejects malformed header/version/flags/length/digest and non-canonical opcodes.
- Runtime enforces list/type/size/integer bounds and has no host I/O instruction.
- This is a narrow vertical slice, not a general compiler, not a native machine-code backend, and not self-hosting.
- Python remains the bootstrap implementation language.
- The runtime is a deterministic evaluator with no bytecode-provided host capabilities; it is not yet an OS-level sandbox.

## 8. Compiler CI evidence

Latest run: https://github.com/cleanheart/mx-nexus-atom/actions/runs/46777903792
Event: pull_request
Run head SHA: ddbfa33c322e9830c7927de5f34a73c5d913d712
Run conclusion: success.
Tested synthetic merge commit: 9799b373b93b23712a5efdfce28b50bbabcad650, whose parents are ddbfa33 and main 10851ece.
Environment: Ubuntu Linux, Python 3.11.18.
- Full repository suite: 272 tests, OK.
- Compiler vertical slice: 12 tests, OK.
- All job steps completed successfully.

The earlier first CI run 46777861105 also passed 272 + 12, but it tested the pre-correction branch head 86006a4. The latest run is the authoritative evidence for the corrected test file at ddbfa33.

## 9. Status ledger

| Work item | Status | Reason |
|---|---|---|
| Current main source inventory | PASS (read-only inspection) | Core source and test files fetched; blob SHAs recorded |
| PR #4 divergence count | PASS (investigated) | 11 behind / 5 ahead verified against current main |
| PR #4 CI SHA difference | PASS (explained) | Synthetic merge commit has PR head and base as parents |
| PR #4 independent review | BLOCKED / pending | No review submission present |
| Existing Lexer/Parser/IR/Semantics test inventory | PASS (inventory only) | Tests exist; test execution on main current head not separately isolated |
| Full repository suite on PR #5 merge-test revision | PASS | 272/272 in run 46777903792 |
| MXBC v1 compiler vertical slice | PASS (limited scope) | 12/12 in run 46777903792 |
| Full general-purpose compiler | NOT IMPLEMENTED | Only SUM_EVEN compiles |
| Native machine-code backend | NOT IMPLEMENTED | No target backend |
| Full ATOM Runtime | NOT IMPLEMENTED | Only bounded SUM_EVEN VM behavior |
| ATOM-written compiler | NOT IMPLEMENTED | No compiler written in ATOM yet |
| Self-hosting / reproducible two-stage build | NOT VERIFIED | No ATOM compiler exists to bootstrap |
| Four-language semantic equivalence | NOT VERIFIED | No complete grammar/adapters/test corpus |
| Independent encrypted backup + restore | BLOCKED / pending | Mission Control lists it unchecked |
| Authenticated mobile PWA / cloud deployment | BLOCKED / pending | Mission Control lists it unchecked |
| Authenticated external AI model receipts | NOT VERIFIED | No receipt evidence in Mission Control |

## 10. Required next actions

1. Obtain independent review of PR #5; keep it draft and unmerged meanwhile.
2. Expand compiler test coverage to property-based and differential tests; add explicit source-map/error-location assertions and artifact digest capture.
3. Add general AST and typed IR contracts before expanding language features.
4. Add functions, immutable values, control flow, modules, and effect/capability declarations in separately versioned stages.
5. Extend bytecode only after operation semantics and compatibility rules are reviewed.
6. Build an ATOM-written compiler subset, then conduct two-stage bootstrap and reproducible-build comparison.
7. Design a real native backend only after the portable bytecode/runtime semantics are stable.
8. Resolve backup, restore, private/public boundary, and mobile access gates independently.

## 11. Final audit conclusion

The PR #4 SHA discrepancy is explained and its 11-behind / 5-ahead branch divergence is confirmed. The current ATOM code is a narrow prototype, not a complete language. A new Mirror-only compiler vertical slice now compiles the existing SUM_EVEN subset into a canonical MXBC v1 artifact and runs it in a constrained evaluator. Its current CI evidence is 272/272 repository tests and 12/12 compiler tests on the latest Mirror PR merge-test revision.

The overall MX-ATOM-GLOBAL-P0-001 mission must remain OPEN because independent review, general language coverage, native code generation, full runtime, ATOM self-hosting, backup/restore, and other Mission Control gates remain incomplete or unverified. No merge or production action is authorized by this report.


## 12. Language Expansion progress (2026-12-02)

Added an experimental ATOM v0.2 front-end in the Mirror branch:
- mx/lexer_v2.py — Unicode-aware tokenization, NFC requirement, source positions, comments, operators, and bounded source size.
- mx/ast_v2.py — immutable AST nodes for functions, parameters, let declarations, return, names, literals, unary/binary expressions, and calls.
- mx/parser_v2.py — recursive-descent declaration parser and Pratt expression parser with precedence.
- mx/typecheck_v2.py — static Int/Bool checking, function signatures/calls, variable scope, duplicate declarations, and return-type validation.
- tests/test_language_v2.py — lexer, parser, AST shape, expression precedence, function-call, type-error and boundary tests.
- docs/architecture/atom-language-v0.2-draft.md — grammar and limitations.

CI run: https://github.com/cleanheart/mx-nexus-atom/actions/runs/46786987072
Run head: 0d8efe998e10ef6e9e1949778cf6a9ff61d8cee7
Synthetic merge-test commit: 8d6bd57034dfbeda2610fa8b3427b873a2ed2ca4
Result: full repository suite 289 tests passed; MXBC compiler vertical-slice suite 13 tests passed. Linux / Python 3.11.18.

A Unicode whitespace bug was detected in the first run, fixed, and the corrected head was tested successfully. The run for head 0d8efe... is the current evidence for this Language Expansion increment.

Limitations remain explicit:
- v0.2 front-end is additive and not yet wired into MXBC compiler or runtime.
- Int and Bool are the only types.
- No assignment, conditionals, loops, closures, modules, generics, strings, or I/O.
- Function execution is not implemented.
- AST nodes do not yet preserve a full source-span map.
- Four equivalent language modes (Bangla, English, Arabic, Mixed) are not implemented; current work only permits Unicode identifiers and does not establish equivalent language adapters.

Updated status:
- Language v0.2 lexer/parser/AST/type-checker foundation: PASS on CI for the tested subset.
- General-purpose language: NOT IMPLEMENTED.
- General IR / expanded bytecode: NOT IMPLEMENTED.
- Expanded Runtime / memory model: NOT IMPLEMENTED.
- Native backend: NOT IMPLEMENTED.
- ATOM-written compiler / self-hosting: NOT IMPLEMENTED.
- Independent review: pending.


## 13. Integrated foundation increment (2026-12-02, Mirror)

Further additive changes after the v0.2 front-end test revision:

- `mx/ast_v2.py`: added the immutable `BoolLiteral` AST node.
- `mx/parser_v2.py`: recognizes `true` and `false` as boolean literals.
- `mx/typecheck_v2.py`: assigns Bool type to boolean literals.
- `tests/test_language_v2.py`: added a positive parse + type-check test for a Bool-returning function.
- `docs/architecture/atom-four-language-frontends-v0.1.md`: records the one-Core/four-adapter invariant, Unicode and RTL risks, equivalence corpus, and staged adapter order.
- `docs/architecture/atom-native-backend-targets-v0.1.md`: records x86-64 Linux as the planned first backend, AArch64 Linux second, with SysV AMD64 / AAPCS64 ABI and ELF64 object contracts. These are design targets only, not implemented backends.
- `.github/workflows/atom-compiler-ci.yml`: explicitly runs the language v0.2 test module and records `platform.machine()` / processor data so the actual hosted runner architecture can be verified.

CI evidence for this increment: PENDING. The prior successful run 46786987072 tested commit `0d8efe998e10ef6e9e1949778cf6a9ff61d8cee7` and does not cover the BoolLiteral or workflow changes. The next successful workflow run must be recorded before these additions can be marked PASS.

Current design decision:
- x86-64 Linux / SysV AMD64 / ELF64 is the first planned native target.
- AArch64 Linux / AAPCS64 / ELF64 is the second planned target.
- Neither target has native code generation yet.
- Four language adapters remain specification-only; no Bangla, English, Arabic, or Mixed complete grammar has been implemented.

No Main, Production, Release, Merge, or Publish action was performed. PR #5 remains the existing review vehicle and must remain unmerged until separate approval.


## 14. ATOM v0.2 first executable compiler/runtime vertical slice (2026-12-02)

Additive files on Mirror:
- `mx/ir_v2.py`: versioned target-independent stack IR (version 2), function records, instruction records, structural validation.
- `mx/compiler_v2.py`: validates v0.2 typed AST and lowers integer/boolean literals, locals, unary/binary arithmetic/comparison, function calls, and returns into IR.
- `mx/runtime_v2.py`: bounded reference executor for that IR; checked signed 64-bit integers, division-by-zero rejection, instruction budget, call-depth limit, argument and return type checks, and execution trace.
- `tests/test_execution_v2.py`: integration tests for function calls, arithmetic precedence, boolean comparisons, division/remainder, invalid arguments, overflow, instruction budget, call-depth limit, and v0.1 compatibility.
- Existing `mx/native.py`, `mx/ir.py`, `mx/semantics.py`, `mx/bytecode.py`, and `mx/runtime.py` were not modified by this increment.

Execution semantics:
- Integer division truncates toward zero.
- Remainder is defined as dividend minus (truncated quotient × divisor), so its sign follows the dividend.
- Runtime Int domain is signed 64-bit; overflow is rejected.
- Default instruction budget is 100,000; default call-depth limit is 64.
- This is an IR reference VM, not yet serialized MXBC v2. The legacy MXBC v1 codec/runtime still supports only SUM_EVEN.

CI status:
- New test module and CI steps are committed.
- A Mirror push trigger was added to `.github/workflows/atom-compiler-ci.yml`.
- At report time, no workflow run was returned for the new commit; therefore this increment is **NOT VERIFIED by GitHub Actions**. Do not mark the new execution tests PASS until a run is observed and its job result inspected.
- Prior successful CI evidence does not cover these new files.

Compatibility:
- v0.1 source parser, IR, semantics, compiler, MXBC v1 codec, runtime, and tests were left unchanged.
- A v0.1 regression test is included in `tests/test_execution_v2.py`, but its GitHub CI result is pending.

Scope boundary:
- v0.2 now has a first source -> parser -> type-check -> stack-IR -> bounded IR-runtime path for the supported straight-line subset.
- No `if/else`, loops, assignment, serialized MXBC v2, native machine code, or self-hosting compiler is included in this increment.
- No Main, Production, Release, Merge, or Publish operation was performed.


## 15. Control Flow / MXBC v2 design and CFG verifier increment (2026-12-02)

Mirror commits:
- Design baseline: `1c4d21ce0ea08780238087df008783b0a27d4bab`
- CFG model + verifier: `8987ddf5003e0775c761b539404e8c9f2223dc0e`
- Initial verifier tests: `6d00ced186338e7acf13ee3aecf253f9f65f6419`
- Corrected verifier: `84315fec94f54ec2bf9b7c6b61bc0e179e7991c4`

Added:
- `docs/architecture/atom-control-flow-mxbc-v2-spec-v1.0.md`: normative design baseline for structured if/else, CFG, Basic Blocks, typed stack-state joins, MXBC v2 section envelope, integrity, VM semantics, compatibility, resource limits, and verification matrix.
- `mx/control_flow_v2.py`: additive BasicBlock / CFGFunction / CFGProgram model and static verifier. It checks graph targets, reachability, acyclicity, typed stack operations, local initialization, exact join-state agreement, call signatures, and return-stack shape.
- `tests/test_control_flow_v2.py`: nine tests for branch outcomes, merge state, stack mismatch, local initialization mismatch, invalid branch condition, missing targets, cycles, unreachable blocks, and parameter slots.

CI evidence:
- First CI attempt Run #35: https://github.com/cleanheart/mx-nexus-atom/actions/runs/46892300631
  - Failed: 3 new verifier tests exposed defects in stack propagation and cycle-check ordering.
  - The defects were corrected in the next Mirror commit; the failure remains part of the evidence trail.
- Corrected CI Run #37: https://github.com/cleanheart/mx-nexus-atom/actions/runs/46892414463
  - PR head SHA: `84315fec94f54ec2bf9b7c6b61bc0e179e7991c4`
  - Tested synthetic PR merge SHA: `0dc1863c83e2e78fb24cd0f8372b8256762b0b97`
  - Runner: Ubuntu Linux, Python 3.11.18, x86_64.
  - Full repository suite: 308 tests, OK.
  - Language v0.2 suite: 17 tests, OK.
  - Integrated v0.2 execution suite: 9 tests, OK.
  - Existing MXBC v1 compiler suite: 13 tests, OK.
  - All job steps completed successfully.
  - This is CI PASS for the tested PR merge revision; it is not an independent code review and does not certify the entire MXBC v2 design.

Scope limits — do not mark these complete:
- The CFG verifier is currently an additive standalone module; it is not yet wired into the source parser, type checker, compiler, or Runtime v2.
- The source parser still does not accept if/else.
- The current compiler still lowers the straight-line v0.2 subset to linear IR.
- No MXBC v2 opcode registry, encoder, decoder, binary verifier, or bytecode VM exists yet.
- No end-to-end source -> CFG -> MXBC v2 -> VM execution has been demonstrated.
- No loops, native backend, or self-hosting compiler are implemented.

Status:
- Control Flow / MXBC v2 normative design baseline: RECORDED; independent review pending.
- Standalone CFG model and typed verifier: PASS on Run #37 for the nine authored tests.
- Parser/AST/type checker integration: NOT IMPLEMENTED.
- CFG lowering from source AST: NOT IMPLEMENTED.
- MXBC v2 serialization and VM: NOT IMPLEMENTED.
- Full Control Flow execution pipeline: NOT VERIFIED.
- Main remains unchanged; PR #5 remains open, draft, and unmerged.
