# Compatibility Report

The canonical MXBC v2.0 contract remains unchanged. Canonical contract blob SHA: c01268d49cda864254cd70cc012f9d88e3df7fac (verified in the P0-007 source revision tree).

Type IDs remain Int=1 and Bool=2. No opcode, section, field layout, canonicalization, digest coverage, or runtime rule was added. String expressions must fold to Bool before CFG/MXBC lowering. Existing MXBC v2.0 CONST_BOOL encodes the result. Dedicated test asserts no CONST_STRING or CONCAT opcode exists. Frozen contract tests: 4/4 PASS in Actions run #177, exact source SHA 645151d51b015e24665997cdcdf026b814e3f973.
