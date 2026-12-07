# MX-ATOM-TYPE-SAFETY-FINAL-REPORT-007

**Mission:** MX-ATOM-TYPE-SAFETY-P0-004  
**Repository:** cleanheart/mx-nexus-atom  
**Base / unchanged PR #5 source:** 6dc78dc372448e7f066db1bc4099116107f04f50  
**Correction branch:** fix/pr5-type-safety-p0-004  
**Status:** VERIFIED_PASS — correction branch only; no merge  
**Report date:** 2026-12-07

## 1. Executive result

The original PR #5 validator defects were reproduced by importing the actual repository modules on GitHub Actions at the exact unchanged PR #5 SHA. A typed abstract interpreter and runtime defensive checks were then implemented on a separate correction branch. The final correction commit passed the full repository suite (332 tests), focused language/runtime/compiler/verifier suites, three executable demonstrations, and SHA-pinned GitHub Actions execution.

This report does not merge PR #5, alter main, or claim that the correction is already part of the default branch.

## 2. Original-source reproduction

**Workflow run:** https://github.com/cleanheart/mx-nexus-atom/actions/runs/47789148452  
**Workflow branch/commit:** mission/pr5-remote-repro-006 / 52b81e7d69e4c8b2b724169fbc714469b9a0cb72  
**Checkout SHA verified in runner:** 6dc78dc372448e7f066db1bc4099116107f04f50  
**Environment:** Ubuntu 26.04.1; CPython 3.11.18; actions/checkout@v4; actions/setup-python@v5. No third-party Python packages appeared in the recorded pip-freeze output.

The harness imported mx.ir_v2.validate_ir and mx.runtime_v2.run_ir_v2 from the checked-out repository and executed 20 forged cases.

| Test IDs | Actual validator result | Runtime / consequence |
|---|---|---|
| F01 Int local <- Bool | ACCEPTED | Execution also succeeded; local type violation |
| F02 Bool local <- Int | ACCEPTED | Execution also succeeded; local type violation |
| F03 uninitialized local read | ACCEPTED | Runtime rejected with RuntimeV2Error |
| F04 return type mismatch | ACCEPTED | Runtime rejected |
| F05 wrong arithmetic operand type | ACCEPTED | Runtime rejected |
| F06 call argument type mismatch | ACCEPTED | Runtime rejected |
| F07 wrong call arity | REJECTED | IRValidationError |
| F08 invalid local slot | REJECTED | IRValidationError |
| F09 stack underflow | ACCEPTED | Runtime rejected |
| F10 stack depth 2000 | ACCEPTED | Validator did not enforce stack-depth bound |
| A01 parameter/local slot type mismatch | ACCEPTED | Runtime later rejected |
| A02 extra value at RETURN | ACCEPTED | Runtime rejected |
| A03 incompatible repeated local stores | ACCEPTED | Execution succeeded and returned 7 |
| A04 nested call argument type mismatch | ACCEPTED | Runtime later rejected |
| A05 implicit Int/Bool mixing | ACCEPTED | Runtime later rejected |
| A06 malformed instruction record | Unhandled AttributeError | Not a controlled IRValidationError |
| A07 depths 1999, 2000, 2001 | ACCEPTED | Validator did not enforce stack-depth bound |
| A08 invalid empty/unsupported signature | ACCEPTED | Runtime later rejected |

The two expected structural rejections were F07 and F08. Seventeen invalid programs were accepted by the validator; A06 failed with an uncontrolled AttributeError rather than a typed validation error. Several accepted malformed programs were only rejected by the runtime, while F01, F02, and A03 actually executed successfully despite local type violations.

## 3. Root causes

- validate_ir checked opcode membership, local-slot bounds, call target/arity, and final RETURN placement only.
- It did not abstractly track operand-stack types or depth.
- It did not track local initialization or enforce declared local types on STORE_LOCAL.
- Function signatures were represented only by parameter count and return type for call validation.
- Parameter/local slot type alignment and supported signature types were not validated.
- Malformed instruction records were dereferenced before record-shape validation.
- Runtime STORE_LOCAL assigned a popped value without checking its declared local type.

## 4. Corrections implemented

Files changed on the correction branch:

- mx/ir_v2.py — structural validation plus typed abstract interpretation.
- mx/runtime_v2.py — defensive checks for local store/load, call arguments, return values, and maximum operand-stack depth.
- tests/test_ir_v2_validation.py — 24 focused verifier and runtime-safety tests.
- .github/workflows/pr5-type-safety-correction.yml — exact-SHA CI and evidence artifact workflow.

The verifier now checks Int/Bool signatures, parameter/local slot alignment, typed constants, operand stack transitions, initialized locals, local store types, call argument types, return type and exact return stack shape, stack underflow, malformed records, and a maximum operand stack depth of 1024. The IR is currently straight-line; the abstract interpreter is scoped to the currently supported opcode set and does not claim control-flow join analysis for future branch opcodes.

The runtime repeats the critical type checks defensively. Dedicated tests bypass the validator only in a controlled test context to demonstrate that runtime guards independently reject invalid STORE_LOCAL, LOAD_LOCAL, CALL, and RETURN values.

## 5. Final exact-SHA verification

**Correction commit tested:** 312c09eb51c6ef1a27398bdac0742f1524b2f372  
**Workflow run:** https://github.com/cleanheart/mx-nexus-atom/actions/runs/47790154407  
**Result:** SUCCESS  
**Runner checkout:** 312c09eb51c6ef1a27398bdac0742f1524b2f372  
**Python:** 3.11.18

| Suite | Result |
|---|---:|
| Full repository unittest discovery | 332 passed |
| ATOM v0.2 language suite | 17 passed |
| Runtime / execution v2 suite | 9 passed |
| Compiler / MXBC bytecode suite | 13 passed |
| New IR type-safety and runtime-defense suite | 24 passed |

The full suite includes the existing v0.1 execution regression test. No suite failures were reported.

## 6. Required demonstrations

All three demonstrations ran in the successful exact-SHA workflow.

### Demo A — Type Safety
- Valid Int expression: Validator ACCEPTED; execution ALLOWED; value 7.
- Forged Bool-to-Int local store: Validator REJECTED with IRValidationError: STORE_LOCAL type mismatch: expected Int, got Bool; execution BLOCKED.
- Test: tests.test_ir_v2_validation.IRTypeSafetyTests.test_reject_int_local_store_bool

### Demo B — Local Initialization
- Initialized Int local: Validator ACCEPTED; execution ALLOWED; value 9.
- Uninitialized local read: Validator REJECTED with IRValidationError: Read of uninitialized local; execution BLOCKED.
- Test: tests.test_ir_v2_validation.IRTypeSafetyTests.test_reject_uninitialized_local_read

### Demo C — Return Safety
- Correct Int return: Validator ACCEPTED; execution ALLOWED; value 5.
- Bool returned from an Int function: Validator REJECTED with IRValidationError: Return value has wrong type; execution BLOCKED.
- Test: tests.test_ir_v2_validation.IRTypeSafetyTests.test_reject_return_type_mismatch

## 7. Commits and source evidence

Correction branch commit sequence:

- 21608f69c52ddd908b07376fcdb593df06197b3a — typed abstract IR verifier.
- 5f6c735497e57f6dd25e1c68d016a2d844b7bd73 — runtime defensive checks.
- 78ad973e0da3562e6aa82b1ee553bed04866f492 — initial focused verifier tests.
- 3ddee44bcd40a63e358fa617dd1ca5a55d4ad1b2 — exact-SHA correction workflow.
- 312c09eb51c6ef1a27398bdac0742f1524b2f372 — direct runtime-defense tests.

**Evidence artifact:** MX-ATOM-TYPE-SAFETY-CORRECTION-EVIDENCE  
**Artifact ID:** 16046657521  
**Download:** https://github.com/cleanheart/mx-nexus-atom/actions/runs/47790154407/artifacts/16046657521  
**Artifact ZIP SHA-256:** 052a81671d963a6d5d7421c70cb4123156f014f5000f44647848734d5c6217a0

The artifact contains environment information, exact source SHA, full-suite output, focused suite outputs, three demo outputs, and SHA256SUMS for the evidence files.

## 8. Repository safety and scope

- Default branch main remained at 7f2d7894e438123684e755031c279aa95191b69a.
- PR #5 remains open and unmerged; its source head remains 6dc78dc372448e7f066db1bc4099116107f04f50.
- Correction work is isolated on fix/pr5-type-safety-p0-004.
- No changes were pushed to main.
- No PR was merged.
- The earlier temporary reproduction workflow's push trigger did eventually produce successful runs; GitHub Actions workflow status was active. The successful run used the push event with read-only contents permissions and no secret values in logs. No default-branch workflow registration or token-permission expansion was needed.

## 9. Remaining boundaries

- The correction has not been merged into PR #5 or main. Repository integration still requires owner review and an explicit merge decision.
- Typed abstract interpretation covers the current straight-line IR opcode set. Future branches, loops, or control-flow joins require a CFG/worklist verifier extension.
- MXBC v2 / PR #11 binary contract decisions remain separate and unresolved by this mission.
- PR #6/#7 unified verifier work has not been executed as part of this report.
- MX Education remains a separate parallel workstream; no new Education progress is claimed here.

## 10. Gate decision

**MX-ATOM-TYPE-SAFETY-P0-004: VERIFIED_PASS on the isolated correction branch.**

The source defect was reproduced, root-caused, corrected, regression-tested, demonstrated, and verified by exact-SHA GitHub Actions. The gate does not imply merge approval or main-branch integration. PR #6/#7 Unified Verifier Mission is the next technical workstream; PR #11 Binary Contract ADR preparation follows that review.

## 11. Evidence identity correction — Mission 008 audit

The source-correction commit and the documentation commit serve different purposes and must not be treated as one change.

| Evidence role | Commit SHA | Exact-SHA CI Run | Artifact ID | GitHub Artifact ZIP SHA-256 |
|---|---|---:|---:|---|
| Source correction + runtime-defense tests | `312c09eb51c6ef1a27398bdac0742f1524b2f372` | `47790154407` | `16046657521` | `052a81671d963a6d5d7421c70cb4123156f014f5000f44647848734d5c6217a0` |
| Documentation-only report commit | `d390286730c10de8bf25e050a2151139d24b9abe` | `47790406882` | `16045997503` | `ec06ae22475cec62518226af8dd7430aed66016a7ad2448370f2850e31ce6c8d` |

The first commit contains the executable type-safety/runtime correction and its dedicated tests. The second commit adds this Mission 007 report; it does not replace or contain the source correction. Each CI run checked out its corresponding exact commit SHA. Artifact IDs and GitHub-reported ZIP digests are paired with their respective run IDs above.

This addendum corrects evidence identity only. It does not alter the original Mission 007 source correction, test results, or no-merge boundary.
