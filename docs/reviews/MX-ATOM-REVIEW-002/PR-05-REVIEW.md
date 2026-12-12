# PR #5 Independent Review — Native Compiler, MXBC v1 & Runtime

Mission: MX-ATOM-REVIEW-002  
PR: https://github.com/cleanheart/mx-nexus-atom/pull/5  
Head: `6dc78dc372448e7f066db1bc4099116107f04f50`  
Base: `main`; base snapshot in PR: `10851ece0c7def258e8570d77eb39dc1b571edf4`  
Changed files: 23; additions: 2,335; deletions: 0. Open, Unmerged.

## Scope inspected
`mx/native.py`, `mx/ir.py`, `mx/bytecode.py`, `mx/compiler.py`, `mx/runtime.py`; v0.2 `ast_v2.py`, `lexer_v2.py`, `parser_v2.py`, `typecheck_v2.py`, `ir_v2.py`, `compiler_v2.py`, `runtime_v2.py`, `control_flow_v2.py`; associated specs and tests.

## Findings

### PR5-F01 — Linear IR validator does not enforce typed local stores / stack typing
- Severity: HIGH
- Status: DISPUTED (source path is evident; adversarial reproducer was not executed in this review)
- Location: `mx/ir_v2.py`, `validate_ir`, lines 41–63; `mx/runtime_v2.py`, `run_ir_v2`, especially STORE_LOCAL at approximately lines 83–89 and RETURN at lines 95–103.
- Specification: `docs/architecture/atom-language-v0.2-draft.md`, pipeline and type-system scope; `docs/architecture/atom-compiler-verification-matrix-v0.1.md`, IR-01.
- Test gap: `tests/test_execution_v2.py` exercises compiler-produced IR and runtime cases, but no forged-IR test demonstrates rejection of a Bool value stored in an Int local.
- Source observation: `validate_ir` checks opcode membership, local-slot range, call target/arity, and final RETURN, but does not propagate operand-stack types or compare STORE_LOCAL values against the declared local slot type. The VM STORE_LOCAL path pops a value without checking its declared slot type.
- Adversarial candidate: a forged IR function with local_types=(Int,), return_type=Bool, and instructions CONST_BOOL(true), STORE_LOCAL(0), LOAD_LOCAL(0), RETURN appears to pass the current structural validator and can return Bool despite the local slot being declared Int. This must be turned into an executable negative test before the finding can be closed.
- Required correction: implement typed abstract interpretation for linear IR (including exact operand shape, stack types, local initialization and return type), or make the runtime consume only a separately verified IR type.

### PR5-F02 — The v0.2 compiler is intentionally not a general-purpose or native machine-code compiler
- Severity: LOW
- Status: VERIFIED
- Location: `mx/native.py`, `parse`/ `execute`, lines 28–90; `mx/bytecode.py`, lines 7–60; `mx/compiler.py`, lines 16–44.
- Specification: `docs/architecture/atom-native-compiler-spec-v0.1.md`, §§1–2 and §7.
- Test: `tests/test_bytecode.py`, 13 tests; full suite and focused runs below.
- Assessment: v0.1 compiles only SUM_EVEN to the exact 46-byte MXBC v1 artifact. The bootstrap is Python. The document correctly labels native machine-code generation deferred. This is a narrow verified vertical slice, not a native backend.

### PR5-F03 — Four-language frontends are design-only
- Severity: LOW
- Status: VERIFIED
- Location: `docs/architecture/atom-four-language-frontends-v0.1.md`, opening status and §§1–3; implementation files `lexer_v2.py` and `parser_v2.py`.
- Assessment: current lexer accepts Unicode identifiers but grammar keywords and parser structure are one shared experimental syntax. Bangla, English, Arabic, and Mixed adapters are not implemented. The architecture document explicitly says so; do not claim four-language support.

### PR5-F04 — Signed 64-bit minimum literal boundary is not explicitly specified/tested
- Severity: MEDIUM
- Status: NOT_VERIFIED
- Location: `mx/parser_v2.py`, `MAX_INTEGER_DIGITS` and `Parser.prefix`, lines 13 and 128–160; `mx/control_flow_v2.py`, CONST_INT transfer, lines 96–100.
- Specification: v0.2 draft does not define signed literal boundary grammar; runtime defines i64 limits in `mx/runtime_v2.py`, lines 12–13.
- Test gap: no explicit source fixture for `-9223372036854775808`.
- Assessment: parser reads the positive integer token first and wraps it in unary minus; CFG validation rejects an intermediate positive value above INT_MAX. The minimum signed i64 value may therefore be unrepresentable as a source literal. Confirm with an executable boundary test and define the literal rule.

## CI and exact SHA
- Exact-head Push Run [47332275291](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47332275291): Success; full suite 308 tests, plus focused suites 17, 9, and 13 tests; job log records tested SHA exactly `6dc78dc372448e7f066db1bc4099116107f04f50`.
- Pull-request Run 46892527319 tested merge SHA `41925379e5d43180ff7ca29e3b30a8273a7031b3`, not the PR head; use the exact-head Push Run instead.
- Current Main is one commit ahead of the PR’s merge base; re-evaluate after integration/rebase.

## Host capability review
MXBC v1 has only SUM_EVEN and HALT opcodes. The v0.2 IR opcode set has no file, network, process, environment, dynamic import, eval, or host-callback instruction. The runtime is an in-process deterministic evaluator, not an OS sandbox.

## Decision
**BLOCKED**

High finding PR5-F01 must be reproduced, corrected, and covered by negative tests. Re-run exact-head and post-integration CI. PR #6, #7, and #11 depend on this foundation and must not be integrated ahead of it.
