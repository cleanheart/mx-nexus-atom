# MX-ATOM P0-008 — Local Reassignment

Mission: MX-ATOM-LANGUAGE-ADVANCEMENT-P0-008
Branch: mission/atom-local-reassignment-p0-008
Base: 7bea72085dc2e70de55bd23173c8f2b0c71d9f07
Capability: typed local reassignment using the existing STORE_LOCAL instruction.

## Discovery
At the base revision, ATOM v0.2 supported declarations (let), return and structured if/else. The AST/parser/typechecker/lowerer had no assignment statement. The CFG and MXBC v2.0 already had STORE_LOCAL and the runtime executed it. Thus the language front-end lacked a source construct for an existing backend capability.

## Implementation
- Added immutable Assign AST node.
- Parser recognizes identifier = expression as a statement.
- Semantic analysis requires an existing in-scope local and exact type match; assignment cannot declare or shadow a name.
- CFG lowering emits expression followed by existing STORE_LOCAL for the resolved local slot.
- No opcode, Type ID, MXBC section, binary contract, VM or runtime changes.
- Example: examples/local_assignment_p008.atom
- Tests: tests/test_local_assignment_p008.py

## Validation
Automated source-to-CFG-to-MXBC encode/decode-to-VM tests are defined. CI result and actual VM output must be appended after the branch commit is tested. Until then status is PARTIAL, not PASS.

## Safety
Base main, Frozen MXBC v2.0 contract, and P0-003–P0-007 mission branches are not to be modified. No merge, release, deployment or promotion.
