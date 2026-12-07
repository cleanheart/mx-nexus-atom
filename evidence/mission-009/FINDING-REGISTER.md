# Mission 009 — Finding Register

## F-009-01 — MXBC v2 Runtime local-slot access lacked defensive validation
- Severity: High
- Source before fix: `mx/runtime_mxbc_v2.py`, LOAD_LOCAL/STORE_LOCAL/KILL_LOCAL dispatch.
- Reproduction: bypassed the decoder in a controlled test and supplied forged CFGProgram objects with local index -1, index beyond the local table, bool index, string index, uninitialized local, and mismatched actual/declaration types.
- Expected: strict integer index bounds; exact Int/Bool value type; no negative-index aliasing.
- Actual before fix: direct Python list indexing and untyped STORE_LOCAL allowed negative-index aliasing and omitted declared-type enforcement; malformed indices could raise host exceptions.
- Root cause: the MXBC VM duplicated CFG execution logic but did not reuse its local-slot guard.
- Correction: new `mx/runtime_safety_v2.py`; all three runtimes use the same checked slot/type helpers. MXBC STORE_LOCAL validates before popping/mutating the stack.
- Regression: `MXBCV2RuntimeLocalDefenseTests`; CFG and linear IR defensive-index tests.
- Status: FIXED; exact-SHA regression passed.

## F-009-02 — CFG KILL_LOCAL runtime semantics differed from the typed verifier
- Severity: Medium
- Source before fix: `mx/runtime_v2.py`, CFG KILL_LOCAL path.
- Reproduction: bypassed CFG verification and killed an uninitialized local.
- Expected: reject KILL_LOCAL on an uninitialized slot; after a valid kill, later LOAD_LOCAL must reject.
- Actual before fix: CFG runtime silently cleared the slot, while the shared typed interpreter rejected killing an uninitialized slot.
- Root cause: CFG runtime had a separate local-state implementation.
- Correction: shared local validator now enforces initialized-before-kill and clears the slot consistently in linear IR, CFG, and MXBC v2.
- Regression: `CFGRuntimeLocalDefenseTests`, `MXBCV2RuntimeLocalDefenseTests`, linear IR KILL_LOCAL tests and cross-runtime parity.
- Status: FIXED; exact-SHA regression passed.

## F-009-03 — Runtime resource ceilings differed
- Severity: Medium
- Source before fix: `mx/runtime_v2.py` CFG budget validation versus `mx/opcodes_v2.py` and `mx/runtime_mxbc_v2.py`.
- Expected: same hard ceilings for instruction budget and call depth across IR, CFG and MXBC.
- Actual before fix: CFG accepted up to 10,000,000 steps and call depth 256; MXBC v2 used the canonical 1,000,000 steps and call depth 64.
- Root cause: duplicated numeric limits in the reference runtime.
- Correction: runtime defaults and validation now consume `MAX_EXECUTED_INSTRUCTIONS` and `MAX_CALL_DEPTH` from `mx/opcodes_v2.py`.
- Regression: CFG/MXBC budget-boundary tests.
- Status: FIXED; exact-SHA regression passed.

## F-009-04 — Linear IR did not expose KILL_LOCAL despite shared transfer support
- Severity: Medium
- Source before fix: `mx/ir_v2.py` opcode allowlist; `mx/runtime_v2.py` linear dispatch.
- Expected: the linear IR path should implement the same lifetime operation as CFG/MXBC where the shared typed transfer core supports it.
- Actual before fix: the transfer core knew KILL_LOCAL, but linear IR rejected it and the linear runtime had no dispatch case.
- Root cause: incomplete integration of shared transfer semantics.
- Correction: KILL_LOCAL added to linear IR allowlist and runtime dispatch, using shared local checks.
- Regression: positive kill, uninitialized kill rejection, post-kill read rejection, cross-runtime KILL_LOCAL parity.
- Status: FIXED; exact-SHA regression passed.

## F-009-05 — Runtime call diagnostics were inconsistent
- Severity: Low
- Source before fix: `mx/runtime_v2.py` and `mx/runtime_mxbc_v2.py` CALL handling.
- Expected: same rejection category and stable diagnostic for argument count/type.
- Actual before fix: MXBC and CFG/linear runtime emitted different call argument messages.
- Root cause: duplicated call argument checks.
- Correction: indexed argument diagnostics and callee-specific arity diagnostics aligned across runtimes.
- Regression: `test_cfg_and_mxbc_runtime_contract_match_for_calls_returns_and_underflow`.
- Status: FIXED; exact-SHA regression passed.

## F-009-06 — MXBC v2 implementation and frozen binary document disagree
- Severity: Critical for binary contract readiness; not an execution bypass finding.
- Evidence: compare `docs/architecture/mxbc-v2-binary-contract-v1.0.md` on main with `mx/bytecode_v2.py` on PR #11/Mission 008 reference.
- Differences: CONSTANTS record width/reserved bytes; TYPES table record layout; FUNCTION record parameter-count width and additional range fields; DEBUG record width/fields; INTEGRITY algorithm/digest-length field encoding; signed-Int canonical constant ordering; KILL_LOCAL execution semantics.
- Root cause: implementation wire layout evolved without a matching versioned contract update.
- Correction: deliberately not changed in this mission; changing wire layout silently could invalidate artifacts and compatibility assumptions.
- Required action: owner decision and a versioned ADR/contract correction before PR #11 is finalized.
- Status: OPEN — ADR BLOCKER.

No finding above is treated as fixed solely because a test was authored. Fixed statuses are backed by the exact-SHA CI run recorded in the final report.
