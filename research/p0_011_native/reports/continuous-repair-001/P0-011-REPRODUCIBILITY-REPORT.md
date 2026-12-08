# MX-ATOM P0-011 Continuous Repair — Evidence Record

- Mission: MX-ATOM-P0-011-CONTINUOUS-REPAIR-001
- Authorized baseline: 373275f5153abac907ae693b6709670be1fdae8a
- Prototype source commit: d23f5eb3d23894bb1a45165dbf78ae6acb0f2d9b
- Original prototype branch HEAD: f176542eac1f1ecc1e8af773717f9e5bee5d6960
- Mission branch: mission/atom-p0-011-continuous-repair-001
- Validated code/test SHA: fc2f5cf95ad19a3debda7e4382fdc4310a2b730b
- Experimental CI: Run #8, ID 48112519346 — PASS
  https://github.com/cleanheart/mx-nexus-atom/actions/runs/48112519346
- Full regression: Run #250, ID 48112519355 — PASS
  https://github.com/cleanheart/mx-nexus-atom/actions/runs/48112519355
- Draft review PR: #17 — OPEN / DRAFT / NOT MERGED
  https://github.com/cleanheart/mx-nexus-atom/pull/17

The original prototype source commit remains intact. All mission changes are additive on the separate mission branch. No merge, release, deployment, or production promotion was performed.

## Reproducibility

Both hashseeds ran 17/17 tests. Ten structured CFG evidence records were compared directly; they were identical.

- CFG SHA256 at seed 0: e2f4c89d63c28f61b27b03376387949a67e496dd7e478ce91c1f03902ea2dbbd
- CFG SHA256 at seed 983: e2f4c89d63c28f61b27b03376387949a67e496dd7e478ce91c1f03902ea2dbbd
- Test log SHA256 at both seeds: 069badeeb6e33bfb3a33220252f15fdbe09dc06f56d26ca0b71ad5d4b7bf58af
- Source tree unchanged from pre-test manifest: true
- Historical unittest.txt SHA256: ed8aad1545ae22e343df456d62c20f0b4814a974f6bc6269bbb79900c0da2d06
- Historical qa-evidence.jsonl SHA256: 0344949af3eaba3c8e416a0d0d2d0588750e1118d1e5d575d12a9f7e4fd6986f

The evidence artifact records Python 3.12.16 and the exact tested commit. Deterministic CFG verification is not inferred from test pass alone; the serialized CFG records were compared byte-canonically after JSON normalization.
