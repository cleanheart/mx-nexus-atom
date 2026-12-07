# Mission 009 — Source Diff

Compared against Mission 008 reference SHA `086a2459e63973e54dcfcfd143118d2ba274418c`.

GitHub compare result: `ahead`, 35 commits, 0 behind. The effective file diff contains:

| File | Change |
|---|---|
| `.github/workflows/independent-verifier-review-p0-009.yml` | Added exact-SHA CI, full regression, focused suites, five demos, source hashes and artifact upload |
| `mx/runtime_safety_v2.py` | New shared local-slot bounds and exact-type validator |
| `mx/runtime_mxbc_v2.py` | Bounds/type validation for LOAD/STORE/KILL; stable call/return diagnostics; host-exception containment |
| `mx/runtime_v2.py` | Shared local checks in linear/CFG paths; KILL_LOCAL enforcement; canonical instruction/call-depth ceilings; consistent call diagnostics |
| `mx/ir_v2.py` | KILL_LOCAL enabled in linear IR |
| `tests/test_mxbc_v2_roundtrip.py` | Forged runtime local tests, resource ceilings, CFG/MXBC contract comparison, cross-runtime opcode/KILL tests |
| `tests/test_control_flow_v2.py` | Forged local-index and KILL runtime-defense tests |
| `tests/test_ir_v2_validation.py` | Linear local-index and KILL tests |
| `tests/test_mxbc_v2_adversarial.py` | Forged decoder/function-table/CFG mutation tests |
| `scripts/mission_009_runtime_security_demo.py` | Five executable security demonstrations |
| `evidence/mission-009/*` | Snapshot, findings, ADR readiness and evidence indexes |

Mission 008 reference branch and PR #5 correction branch are not in the diff and remain at their original HEADs. No PR or main-branch merge was performed.
