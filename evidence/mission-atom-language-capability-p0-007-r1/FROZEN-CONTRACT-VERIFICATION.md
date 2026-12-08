# P0-007 R1 — Frozen MXBC v2.0 Verification

Canonical contract blob SHA: c01268d49cda864254cd70cc012f9d88e3df7fac

Required unchanged surface:
- Type IDs: Int=1, Bool=2.
- No String Type ID.
- No String opcode, including CONST_STRING or CONCAT.
- No new section, field, wire layout, canonicalization, or runtime allocation.
- String expressions must fold to Bool before CFG/MXBC lowering.

Verification result: PENDING R1 exact-SHA CI and tree comparison.
