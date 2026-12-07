# MX-ATOM — INDEPENDENT UNIFIED VERIFIER SECURITY REVIEW — FINAL REPORT 009

**Mission ID:** `MX-ATOM-INDEPENDENT-VERIFIER-REVIEW-P0-009`  
**Parent:** `MX-ATOM-UNIFIED-VERIFIER-P0-008`  
**Repository:** `cleanheart/mx-nexus-atom`  
**Correction Branch:** `fix/independent-verifier-review-p0-009`  
**Mission 008 Reference Branch:** `fix/unified-verifier-p0-008`  
**Project Owner:** User  
**Execution Coordinator:** Khushi (owner-designated)  
**Independent Reviewer:** ChatGPT  
**Final Status:** **VERIFIED_PASS — Runtime Security Hardening and Adversarial Verification**  
**PR #11 ADR Status:** **READY FOR OWNER DECISIONS — NOT FINALIZED**

## 1. Executive Summary

Mission 009 found and corrected real Runtime Defensive gaps. MXBC v2 previously accessed local slots through raw Python list indexing and did not enforce declared local types in its own LOAD/STORE paths. CFG Runtime also treated KILL_LOCAL differently from the shared typed verifier. CFG resource ceilings were higher than MXBC v2's canonical hard limits, and linear IR did not expose KILL_LOCAL even though the shared typed transfer core supported the operation.

The corrections are implemented on a new isolated branch. Runtime local validation is now shared by linear IR, CFG and MXBC v2. Call/return diagnostics and resource ceilings are aligned. KILL_LOCAL now has consistent implementation semantics across the three runtimes.

The exact tested source/test commit passed **422/422 repository tests**, all focused suites and all five executable demonstrations. Exact-SHA GitHub Actions succeeded and produced an evidence artifact with source-file SHA-256 values and a log manifest.

A separate, critical Binary Contract mismatch remains between the frozen MXBC v2 document on `main` and the implementation on PR #11. It was documented, not silently changed. Mission 009 can pass its security-hardening acceptance gate, but **PR #11 must not be finalized or merged until the owner resolves the wire-format and KILL_LOCAL contract decisions**.

## 2. Repository Snapshot and Preservation

Initial snapshot is preserved in `evidence/mission-009/INITIAL-REPOSITORY-SNAPSHOT.md`.

| Reference | SHA at Mission 009 start / recheck |
|---|---|
| `main` | `7f2d7894e438123684e755031c279aa95191b69a` |
| Mission 008 source/test baseline | `78cc4e0efd5fdbb733342350e9105993eb513105` |
| Mission 008 report/reference branch HEAD | `086a2459e63973e54dcfcfd143118d2ba274418c` |
| PR #5 head | `6dc78dc372448e7f066db1bc4099116107f04f50` |
| PR #6 head | `43ad786df8682c336a7b9d71ba06aa4abb09c095` |
| PR #7 head | `6d24b9fdfab4b90d3791e00be0555d8dad72c78d` |
| PR #11 head | `78fb811c0437664657c4175ff5d4f3663bfdc6de` |

At the final recheck, PR #5, #6, #7 and #11 were all Open and Unmerged. PR #5/#6/#7 were Draft; PR #11 was not Draft.

The Mission 008 branch remained at `086a2459...`; the PR #5 correction branch remained at `d390286730c10de8bf25e050a2151139d24b9abe`; `main` remained at `7f2d7894...`. No PR was merged and no direct main change was made.

## 3. Security Findings and Root Causes

| Finding | Before correction | Root cause | Result |
|---|---|---|---|
| F-009-01 MXBC local access | Direct `locals_[arg]`; no local declared-type check in MXBC LOAD/STORE | MXBC VM duplicated CFG dispatch without shared slot guard | FIXED |
| F-009-02 CFG KILL_LOCAL | CFG runtime cleared uninitialized locals instead of rejecting | Runtime state logic diverged from typed transfer | FIXED |
| F-009-03 Runtime ceilings | CFG allowed 10,000,000 steps / call depth 256; MXBC hard caps were 1,000,000 / 64 | Duplicated constants and validation | FIXED |
| F-009-04 Linear KILL_LOCAL | Shared transfer knew KILL_LOCAL; linear IR/runtime did not support it | Incomplete integration | FIXED |
| F-009-05 Call diagnostics | CFG and MXBC emitted different call argument errors | Duplicate runtime checks | FIXED |
| F-009-06 Binary contract drift | Frozen document wire layouts differ from encoder/decoder | Implementation and contract evolved separately | OPEN — OWNER DECISION |

Detailed reproduction and correction record: `evidence/mission-009/FINDING-REGISTER.md`.

## 4. Implemented Runtime Corrections

### Shared local validation

Added `mx/runtime_safety_v2.py`:
- `checked_local_type()` validates exact integer index type and bounds. Python bool is not accepted as an integer index.
- `validate_local_value()` enforces initialization and exact declared Int/Bool representation.
- LOAD_LOCAL, STORE_LOCAL and KILL_LOCAL now use the same helper in linear IR, CFG and MXBC v2 runtimes.
- STORE_LOCAL validates the value before popping the operand stack or mutating the local table.
- KILL_LOCAL rejects an uninitialized slot and clears the initialized value; later LOAD_LOCAL rejects.

### Runtime parity

- Call arity and argument-type diagnostics aligned.
- Return-type rejection aligned.
- Stack underflow behavior aligned for the tested operation.
- `MAX_OPERAND_STACK_DEPTH`, `MAX_EXECUTED_INSTRUCTIONS` and `MAX_CALL_DEPTH` remain owned by `mx/opcodes_v2.py`; all runtime paths consume the canonical limits.
- Effective hard limits: operand stack 1024, executed instructions 1,000,000, call depth 64.
- MXBC v2 runtime contains malformed function-table and common host-level indexing/type/key/attribute exceptions at the execution boundary.
- `run_mxbc_v2()` continues to decode and semantically verify the artifact before executing it. Controlled tests mock the decoder to bypass that gate and independently exercise Runtime Defensive Checks.
- `run_cfg_v2()` verifies CFG before execution. Controlled tests mock the verifier to test the Runtime Defensive Layer independently.

No claim is made that Runtime Defensive Checks replace static verification.

## 5. Shared Transfer Semantics

Static instruction transfer remains centralized in `mx/typed_state_v2.py`; linear IR and CFG use the shared typed transfer core. MXBC v2 decoding reconstructs CFG IR and applies CFG semantic verification.

The Mission 009 regression now compares linear IR, CFG and MXBC v2 execution for scalar operations:
- CONST_INT / CONST_BOOL
- LOAD_LOCAL / STORE_LOCAL / KILL_LOCAL
- NEG / POS
- ADD / SUB / MUL / DIV / MOD
- EQ / NE / LT / LE / GT / GE
- CALL / RETURN

Bool and Int remain distinct. EQ/NE accepts two operands of the same type (Int or Bool); mixed Int/Bool equality rejects; result type is Bool. KILL_LOCAL is now available in linear IR and shares the same clear-and-invalidate semantics in all three runtimes.

Cross-runtime tests also compare call arity, call argument type, return type and stack-underflow diagnostics.

## 6. Adversarial Verification

The tests use forged internal CFG programs with the decoder/verifier deliberately bypassed where necessary. This proves Runtime Defensive Checks rather than merely proving the static verifier rejects the input.

Verified adversarial categories include:
- Negative, out-of-range, bool and malformed local indexes.
- Uninitialized local read; actual/declaration type mismatch.
- Int-local/Bool-store and Bool-local/Int-store; STORE_LOCAL stack underflow.
- KILL_LOCAL on uninitialized slot and LOAD_LOCAL after kill.
- Invalid function reference; wrong call arity and argument type; wrong return type.
- Invalid branch target; duplicate block ID; unreachable/cyclic CFG and branch stack/local join mismatch.
- Stack underflow and stack depth 1025.
- Malformed terminator, invalid opcode, unexpected operand.
- Malformed/duplicate function table and invalid entry function.
- Section count/order/flags, invalid version, truncation/trailing bytes and integrity failure.
- Selected malformed internal tables do not leak host IndexError/KeyError/TypeError/AttributeError.

Decoder mutations with a recomputed digest are used for semantic rejection tests; digest-only corruption is separately tested for integrity rejection. This is a targeted adversarial matrix, not a claim of exhaustive fuzzing or formal verification.

## 7. Five Executable Demonstrations

Full console output is in the CI artifact `five-demos.txt`; the committed index is `evidence/mission-009/DEMO-OUTPUTS.md`.

**Demo A — Local Access Defense**
- Negative and bool indexes: `Invalid local slot`.
- Actual Bool in declared Int local: `Local value has wrong declared type`.
- Uninitialized read: `Read of uninitialized local`.

**Demo B — Runtime Consistency**
- Same forged negative index tested in CFG and MXBC Runtime.
- Both returned `Invalid local slot`.
- Separate parity tests cover call count/type, return type and underflow.

**Demo C — Forged Bytecode**
- Unsupported version rejected by decoder.
- Integrity mutation rejected by decoder.
- Runtime refuses the corrupted artifact before execution.

**Demo D — Call and Return Safety**
- Wrong count: `Wrong argument count for 'callee'`.
- Wrong argument type: `Argument 0 of 'callee' has wrong type`.
- Wrong return: `Return value has wrong type`.

**Demo E — Stack and CFG Safety**
- Depth 1024 accepted; result 1.
- Depth 1025 rejected: `Maximum operand stack depth 1024 exceeded`.
- Missing target 99 rejected.
- Incompatible stack join rejected.

All five demos completed in the successful exact-SHA run.

## 8. Full Regression and Exact-SHA CI

**Mission 008 baseline:** 396 tests.  
**Mission 009 full repository:** **422 tests PASS**.  
No baseline tests were removed.

| Suite | Tests passed |
|---|---:|
| Full repository | 422 |
| Linear IR Type Safety | 31 |
| CFG verifier/runtime | 22 |
| MXBC v2 round-trip/runtime | 38 |
| MXBC v2 adversarial decoder/CFG | 7 |
| MXBC v1 regression | 13 |
| Execution v2 regression | 11 |

**Exact tested source/test SHA:** `0918cc71ff0f8410f4d71aeeb005e50dbf7d2954`  
**GitHub Actions Run:** [47814362868 — SUCCESS](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47814362868)  
**Evidence Artifact:** [16057243273](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47814362868/artifacts/16057243273)  
**Artifact ZIP SHA-256:** `30b110453e413be37f9db67350db0c64aef9deed2ad810adf50f05203478d0a0`

The workflow checked out `github.sha`, ran the full and focused suites, ran all five demos, generated source-file hashes and a SHA-256 evidence manifest, then uploaded the artifact. GitHub artifact metadata and job logs agree on run ID, commit SHA, artifact ID and digest.

## 9. Source SHA-256

These are SHA-256 file-content digests captured by the successful exact-SHA workflow:

| File | SHA-256 |
|---|---|
| `mx/runtime_safety_v2.py` | `ece55474feb46cbbfd66671387e87e46876ceec1dfa7208f2504e863c4473fd1` |
| `mx/runtime_mxbc_v2.py` | `0a4b7dd6b1228f3f4bfa0da57468f10b10e89375bfcbf1246033b811f886d1e0` |
| `mx/runtime_v2.py` | `35928bcd6ef17838d882f1fd756aaa9411ff6011a3828f760b7144a10b37ade0` |
| `mx/ir_v2.py` | `b341d18de6208f4651c34c3df83f54afb2c31e3919a5fd0e7ee215482674338d` |
| `mx/typed_state_v2.py` | `2b609c51c771ff0f1f6fe6ff17ef35d0d63b504a7207ef4087c7f47da7e8f348` |
| `mx/control_flow_v2.py` | `4b5656695b1bc2c137d2c96900a07fbba3277441ab43b59bfc48b17b3899bc42` |
| `mx/bytecode_v2.py` | `9373ada5c1acd0a367a15ad522e6c5d7b40505ac1fca38125f81fd549ad510a9` |
| `mx/opcodes_v2.py` | `9232902c817d647343bbfb2992745711628e5fd5a948ea7f7a71b89812d89f5a` |

The full source, test and log SHA-256 manifest is committed at `evidence/mission-009/SHA256-MANIFEST.md`.

## 10. PR #11 — Binary Contract ADR Readiness

The detailed matrix is committed at `evidence/mission-009/ADR-READINESS-MATRIX.md`.

### A. Implemented and Verified
- Strict MXBC magic/version and no v1 fallback.
- Header checks, section envelope/order/length checks.
- Fixed instruction records, opcode registry and unused operand rejection.
- Function/block range validation.
- CFG targets, acyclicity, typed stack/local joins, calls and returns.
- Runtime stack/call/instruction limits and defensive local access.

### B. Implemented but Needs Stronger Evidence
- SHA-256 integrity behavior and complete per-region mutation matrix.
- Every resource limit at boundary and one beyond.
- DEBUG metadata bounds/order/reference checks.
- Explicit statement that SHA-256 integrity is not producer authentication.

### C. Not Ready / Owner Decision Required
The frozen document `docs/architecture/mxbc-v2-binary-contract-v1.0.md` and current `mx/bytecode_v2.py` disagree on:
1. CONSTANTS records: documented 16-byte records; implementation emits 12-byte records.
2. TYPES: documented 6-byte table; implementation emits 4 bytes.
3. FUNCTIONS: documented u16 parameter count and no explicit code-range fields; implementation uses u8 parameter count plus reserved and code-range fields.
4. DEBUG: documented 24-byte records with source end and 32-bit line/column; implementation uses 16-byte records and omits source end.
5. INTEGRITY: document specifies u16 algorithm ID + u16 digest length; implementation packs a u32 algorithm ID plus digest.
6. Canonical constant order: document requires signed numeric Int ordering; implementation sorts the raw little-endian byte representation.
7. KILL_LOCAL: document says VM execution is a deterministic no-op; verifier and runtimes clear the local's initialized/value state and reject killing an uninitialized slot.

These are wire-format/semantic contract decisions, not harmless documentation typos. They must be reconciled before PR #11 ADR finalization. No wire layout was silently changed in Mission 009.

## 11. Remaining Work and Blockers

1. Owner must select canonical wire layouts for CONSTANTS, TYPES, FUNCTIONS, DEBUG and INTEGRITY.
2. Owner must decide the normative KILL_LOCAL runtime behavior.
3. Owner must approve whether SHA-256 integrity alone is sufficient or whether signed provenance is a future requirement.
4. After decisions, update the versioned Binary Contract and implementation together, with compatibility fixtures and exact-SHA regression.
5. Complete a resource-limit boundary test matrix for all declared MXBC resource caps.
6. Independent review of the final Mission 009 diff remains advisable before any merge.

No loop support was added. Cyclic CFG remains rejected under the v2.0 contract.

## 12. Repository Safety and Final Verdict

- All Mission 009 changes are isolated on `fix/independent-verifier-review-p0-009`.
- Mission 008 branch remains unchanged.
- PR #5 correction branch remains unchanged.
- `main` remains unchanged.
- PR #5/#6/#7/#11 remain Open and Unmerged.
- No release, deployment or production use is claimed.

**Mission 009: VERIFIED_PASS — Runtime Security Hardening and Adversarial Verification.**

**PR #11: NOT READY TO FINALIZE.** The ADR readiness report is complete, but its wire-format and semantic decisions require explicit Owner approval. No PR merge is authorized by this report.
