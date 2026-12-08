# P0-009 Frozen MXBC v2.0 Verification

Base: ec734825f61c274a6748fce0337089f6ee049f2d
P0-009 tested implementation SHA: 0bffbc801fda992b7e20c6a0a749f73dc1db3d82

| Item | Base blob SHA | P0-009 blob SHA | Result |
|---|---|---|---|
| docs/architecture/mxbc-v2-binary-contract-v1.0.md | c01268d49cda864254cd70cc012f9d88e3df7fac | c01268d49cda864254cd70cc012f9d88e3df7fac | UNCHANGED |
| mx/opcodes_v2.py | 8075c5397419decf4316a6f29d550a364d7c3263 | 8075c5397419decf4316a6f29d550a364d7c3263 | UNCHANGED |
| mx/control_flow_v2.py | f6af5c20dda40b3bb938e13bcb85b06b68878fbe | f6af5c20dda40b3bb938e13bcb85b06b68878fbe | UNCHANGED |
| mx/runtime_mxbc_v2.py | 6a4437572b2e004fe8505015b25f8a91c4ea1ad9 | 6a4437572b2e004fe8505015b25f8a91c4ea1ad9 | UNCHANGED |

P0-009 adds no opcode, Type ID, bytecode section, header, operand layout, encoder/decoder behavior, verifier change, or VM change. Existing BRANCH/JUMP implement the source-level loop; existing VM instruction accounting enforces termination budget.
