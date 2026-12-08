# P0-007 R1 — Test Results

Starting SHA: d3ac466ed1a2d66f90366b92d96b04bf501be783
Prior Run #178: 47981407826 tested SHA d3ac466ed1a2d66f90366b92d96b04bf501be783; 431/431 PASS. This is historical baseline only, not R1 evidence.

R1 dedicated integration tests cover:
- String equality selecting the true branch through the full VM pipeline.
- String inequality selecting the false branch through the full VM pipeline.
- Concatenation and nested concatenation inside conditions.
- Compile-time Bool folding before CFG lowering.
- Source-located String + Int semantic rejection.
- CFG verifier and MXBC encode/decode compatibility.
- Existing Int/Bool control-flow behavior.
- Frozen MXBC v2.0 opcode surface.

R1 execution results: PENDING CI.
