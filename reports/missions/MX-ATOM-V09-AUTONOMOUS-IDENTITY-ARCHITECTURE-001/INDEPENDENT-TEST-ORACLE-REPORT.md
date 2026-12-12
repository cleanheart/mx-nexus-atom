# Independent Test Oracle Report — MX-ATOM v0.9

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Implementation/test snapshot: a089821d964f45a9217fb052e82c239a656ac3be

## 1. Independence goal

The original defect was that the compiler, decoded CALL parity test and CLI all reused declaration-order indexes. This report distinguishes implementation verification from test-oracle evidence that does not repeat that mapping.

## 2. Independent identity oracle

tests/test_v09_identity_architecture.py::independent_identity_oracle:
- Scans fixture Function declarations independently with a constrained regular expression.
- Extracts parameter type names from declaration text.
- Builds the documented canonical identity object itself.
- Serializes it with an independently written canonical JSON call.
- Computes SHA-256 directly in the test.
- Compares expected source-name-to-identity mappings across declaration permutations.

It does not call the compiler's identity helper, semantic model, or manifest builder.

Scope warning: this is a fixture oracle for the supported simple declaration syntax, not a replacement ATOM parser. It is not suitable for arbitrary future grammar constructs without extension.

## 3. Independent decoded CALL oracle

The adversarial test decodes the real MXBC v2 binary, reads each decoded Function name, independently matches the documented backend-symbol grammar, and reconstructs the stable identity digest from that symbol. It then maps identities to source names using the independent identity oracle and reconstructs caller/target edges from decoded CALL instructions.

No decoded function index is used to infer a source Function name or identity.

## 4. Independent graph oracle

The test suite implements its own breadth-first reachability function. For every SCC returned by the implementation it checks mutual reachability for all member pairs. For every pair of distinct SCCs it checks that mutual reachability does not hold in both directions. This oracle does not call the production SCC function.

## 5. Implementation verifier versus independent oracle

verify_identity_binding_v09 is the production fail-closed verifier. It shares source identity analysis with the compiler entry point; therefore its successful result alone is not independent proof. The separate regex identity oracle, decoded backend-symbol reconstruction, hand-authored expected edge sets and BFS reachability tests provide independent checks against the original positional-mapping failure.

Tests that rely only on verify_identity_binding_v09 are classified as implementation-integrity tests, not independent oracle tests.

## 6. Results on the implementation/test snapshot

- Focused suite: 57/57 PASS.
- Full repository regression: 824/824 PASS.
- Independent declaration permutation oracle: PASS.
- Independent decoded CALL identity reconstruction: PASS.
- Independent SCC reachability oracle: PASS.
- Duplicate call accounting: AST=2, decoded CALL=2, unique edge=1 in the dedicated fixture.
- Multi-SCC execution: VM output 31, 8 AST calls, 8 decoded CALLs, 8 unique edges.

## 7. Remaining oracle work

- A separately implemented grammar/parser oracle is not present.
- Property-based generation of valid and malformed function graphs is not present.
- Cross-module namespace tests await a real module syntax and symbol-resolution design.
- Gemini Flash 3.8 has not reviewed the package. Independent AI review status is NOT VERIFIED.
