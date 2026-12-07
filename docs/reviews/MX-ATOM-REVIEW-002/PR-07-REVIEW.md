# PR #7 Independent Review — CFG/IR Verifier & Adversarial Cases

Mission: MX-ATOM-REVIEW-002  
PR: https://github.com/cleanheart/mx-nexus-atom/pull/7  
Head: `6d24b9fdfab4b90d3791e00be0555d8dad72c78d`  
Base: `mirror/atom-ifelse-cfg-ir-p0-003` at `43ad786df8682c336a7b9d71ba06aa4abb09c095`  
Changed files: 13; additions: 419; deletions: 11. Open, Unmerged.

## Scope inspected
`mx/control_flow_v2.py`, `mx/control_flow_compiler_v2.py`, `mx/typecheck_v2.py`, compatibility boundary and adversarial tests, control-flow/MXBC v2 design specification.

## Findings

### PR7-F01 — CFG verifier does not enforce the specified operand-stack depth limit
- Severity: HIGH
- Status: VERIFIED
- Location: `mx/control_flow_v2.py`, `verify_cfg`, instruction transfer loop at approximately lines 236–240 in the PR #7 file.
- Specification: `atom-control-flow-mxbc-v2-spec-v1.0.md`, §§7–8 and §10; requires bounded stack size and resource-limit enforcement.
- Test gap: PR #7 tests malformed CFGs and state joins but does not test a block exceeding the maximum operand stack depth.
- Assessment: PR #7 runs `_transfer` for each instruction without checking `len(stack)` against `MAX_OPERAND_STACK_DEPTH`. PR #11 adds that check as a three-line modification. Thus the PR #7 verifier alone does not satisfy its resource-bound contract.
- Correction: retain the PR #11 stack-depth guard in the verifier used for integration and add boundary tests at 1,024 and 1,025 stack entries.

### PR7-F02 — Structural fail-closed validation is materially improved
- Severity: LOW
- Status: VERIFIED
- Location: `mx/control_flow_v2.py`, `verify_cfg`, lines 156–258; `_successors`, lines 44–61; `_transfer`, lines 93–155.
- Specification: `atom-control-flow-mxbc-v2-spec-v1.0.md`, §§6–7.
- Tests: `tests/test_control_flow_v2.py`, `tests/test_control_flow_compiler_v2.py`, `tests/test_compatibility_boundary.py`.
- Assessment: exact runtime type checks for CFG records, terminator operand-shape checks, instruction operand validation, typed stack transitions, initialization tracking, branch/jump target validation, cycle detection, unreachable-block rejection and exact state joins are present.

### PR7-F03 — Dependency and compatibility scope
- Severity: HIGH
- Status: VERIFIED
- Location: PR metadata; base branch is PR #6 head.
- Evidence: compare `mirror/atom-ifelse-cfg-ir-p0-003...mirror/atom-cfg-ir-review-hardening-p0-004` reports 16 commits ahead, 0 behind.
- Assessment: PR #7 depends on PR #5 and #6. Its compatibility tests preserve v0.1 source execution and MXBC v1 exact canonical artifact behavior; v1 decoder rejects v2 major and unknown minor, truncation and trailing data.

## CI and exact SHA
- Exact-head Push Run [47694841384](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47694841384): Success; job log records tested SHA exactly `6d24b9fdfab4b90d3791e00be0555d8dad72c78d`; full suite 338 tests plus focused v0.2, control-flow, compatibility and MXBC contract suites all succeeded.
- Pull-request Run 47694847406 tested merge SHA `1d51327ae78ce8e3909fac71c4d46b7d345e5f29`, not the PR head; use exact-head Push Run 47694841384 for this candidate.

## Decision
**BLOCKED**

The stack-depth limit is a High contract gap in PR #7 alone. PR #7 is also dependent on PR #5 and #6, and PR #5 currently has an unresolved High typed-IR verification finding. The PR #11 guard can close the stack-depth finding only if it is retained and tested in the integrated revision.
