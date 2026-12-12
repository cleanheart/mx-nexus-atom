# Independent Test Oracle Report — MX-ATOM v0.9

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Implementation/test snapshot: a089821d964f45a9217fb052e82c239a656ac3be

## 1. Independence goal

The original defect reused declaration-order indexes in compiler, decoded CALL parity and CLI. This report separates production verifier results from test-oracle evidence that does not repeat that mapping.

## 2. Independent identity oracle

tests/test_v09_identity_architecture.py::independent_identity_oracle:
- Scans fixture declarations independently with a constrained regular expression.
- Extracts parameter types from declaration text.
- Builds the documented canonical identity object itself.
- Serializes with an independently written canonical JSON call.
- Computes SHA-256 directly in the test.
- Compares source-name-to-identity mappings across declaration permutations.

It does not call the compiler identity helper, semantic model or manifest builder. Scope warning: it is a fixture oracle for simple syntax, not a replacement ATOM parser.

## 3. Independent decoded CALL oracle

The test decodes the real MXBC v2 binary, independently matches the backend-symbol grammar, reconstructs stable identity from the symbol digest, maps identities to source names using the independent identity oracle, and reconstructs caller/target edges from decoded CALL instructions. No decoded function index is used to infer source identity.

## 4. Independent graph oracle

A test-only breadth-first reachability implementation checks mutual reachability for every pair within each SCC and rejects mutual reachability across distinct SCCs. It does not call the production SCC function.

## 5. Production verifier versus independent oracle

verify_identity_binding_v09 shares source identity analysis with the compiler; its success alone is not independent proof. Separate regex identity hashing, decoded symbol parsing, hand-authored expected edges and BFS reachability tests provide independent checks against the positional-mapping defect.

Tests relying only on verify_identity_binding_v09 are implementation-integrity tests, not independent oracle tests.

## 6. Results

- Focused suite: 57/57 PASS.
- Full repository regression: 824/824 PASS.
- Independent declaration permutation oracle: PASS.
- Independent decoded CALL identity reconstruction: PASS.
- Independent SCC reachability oracle: PASS.
- Duplicate accounting: AST=2, decoded CALL=2, unique edge=1.
- Multi-SCC VM output: 31; AST calls=8; decoded CALLs=8; unique edges=8.

## 7. Remaining oracle work

- A separately implemented full grammar/parser oracle is absent.
- Property-based arbitrary valid/malformed graph generation is absent.
- Cross-module namespace tests await module syntax.
- Gemini Flash 3.8 has not reviewed this package. Independent AI review remains NOT VERIFIED.
