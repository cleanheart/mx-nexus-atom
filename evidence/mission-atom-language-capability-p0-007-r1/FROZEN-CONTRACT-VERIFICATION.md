# P0-007 R1 — Frozen MXBC v2.0 Verification

Canonical contract: docs/architecture/mxbc-v2-binary-contract-v1.0.md
Canonical contract blob SHA: c01268d49cda864254cd70cc012f9d88e3df7fac.

Verified source-level compatibility:
- Type IDs remain Int=1 and Bool=2.
- BY_MNEMONIC contains no CONST_STRING and no CONCAT.
- MXBC artifact magic/version remains MXBC 2.0.
- String operations fold away before CFG/MXBC lowering.
- CFG contains existing CONST_BOOL and BRANCH; decoded CFG passes verify_cfg.
- MXBC encode/decode and VM execute both branch outcomes.
- Frozen MXBC v2.0 contract CI tests: 4/4 PASS in Run #180 / 47984552939.

No contract file or wire-format definition was changed in R1.
