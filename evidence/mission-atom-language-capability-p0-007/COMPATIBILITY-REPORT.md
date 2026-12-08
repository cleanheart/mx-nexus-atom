# Compatibility Report

The canonical MXBC v2.0 contract remains frozen. Type IDs remain Int=1 and Bool=2; no opcode, section, field layout, canonicalization, digest coverage, or runtime rule is added. String expressions must fold to Bool before CFG/MXBC lowering. Existing MXBC v2.0 CONST_BOOL encodes the result. Required contract blob SHA: c01268d49cda864254cd70cc012f9d88e3df7fac. Verify unchanged in final repository inspection.
