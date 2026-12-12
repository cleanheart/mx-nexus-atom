# Compatibility Report — Frozen MXBC v2.0

Canonical contract path: docs/architecture/mxbc-v2-binary-contract-v1.0.md
Canonical contract blob SHA: c01268d49cda864254cd70cc012f9d88e3df7fac.

P0-007 Source Implementation SHA: 645151d51b015e24665997cdcdf026b814e3f973.
P0-007 Evidence Commit SHA: d3ac466ed1a2d66f90366b92d96b04bf501be783.
Exact-SHA CI Run #178: 47981407826.
Run #178 tested SHA: d3ac466ed1a2d66f90366b92d96b04bf501be783.
Run #178 full suite: 431/431 PASS; frozen contract tests: 4/4 PASS.

Run #177 (47981177761) tested only the Source Implementation SHA above; Run #178 tested the Evidence Commit SHA. The two run records are kept separate.

R1 Run #180: 47984552939; tested SHA 70970499a3147ca9fb33080bade5f43b3eacc3e2; 442/442 full suite and 4/4 frozen contract tests PASS.

Compatibility boundary:
- Type IDs remain Int=1 and Bool=2.
- No String Type ID.
- No CONST_STRING or CONCAT opcode.
- No section, field layout, canonicalization, digest coverage or wire-format change.
- String expressions are compile-time-only and fold to Bool before CFG/MXBC lowering.
- CFG uses existing CONST_BOOL and BRANCH; MXBC v2.0 verifier and VM remain unchanged.
