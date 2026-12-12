# Graph Invariants Verification — MX-ATOM v0.9

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Base SHA: 3814d5ad8ba09a09c1d7814316f5dce37f2cb52e
Implementation/test snapshot: a089821d964f45a9217fb052e82c239a656ac3be
Status: exact-SHA Push CI passed on the snapshot; PR CI was separately triggered on the later PR head.

## 1. Graph model

V is the set of stable Function Identity strings. E is the set of unique directed pairs (caller Function Identity, callee Function Identity). The AST call-occurrence ledger is not E: it is a multiset that preserves repeated source calls.

SCC computation uses a temporary dense integer encoding of sorted stable identities only as an algorithm input. The algorithm's output is converted immediately back to stable identity strings. The temporary integers are not persisted as semantic identity, backend identity or proof keys.

## 2. Invariants and evidence

| Invariant | Verification method | Result |
|---|---|---|
| Function Identity independent of declaration order | Two source permutations + independent canonical-hash oracle | PASS |
| AST Function Node Identity independent of declaration order | Compare AST Function IDs by source symbol | PASS |
| Call Edge order independent of SCC membership | Reverse expression Call order in equivalent graph | PASS |
| SCC members mutually reachable | Independent BFS reachability oracle for every pair in each component | PASS |
| Different SCCs are not mutually reachable | Independent BFS in both directions across every component pair | PASS |
| Self-loop forms a one-node recursive SCC | Direct recursive source fixture | PASS |
| Multiple SCCs remain separate | {alpha,beta} and {cycle_x,cycle_y,cycle_z} fixtures | PASS |
| One-way cross-SCC call does not merge SCCs | beta -> cycle_x exists; reverse path absent | PASS |
| Disconnected function remains singleton | isolated function fixture | PASS |
| Non-recursive helper remains non-recursive | helper reachable from main, no return path | PASS |
| Duplicate calls preserve occurrence count | helper called twice from main | PASS |
| Duplicate call does not create a second graph edge | occurrence multiset cardinality 2; unique edge count 1 | PASS |
| Semantic and decoded CALL identity parity | Source+artifact+manifest verifier, plus independent test oracle | PASS |
| Raw backend record reordering is rejected if it violates v2.0 source order | Reordered validly encoded artifact with updated manifest locator | PASS (rejected) |
| Recompiled declaration permutation preserves stable identities | Compiler rebuilt each permutation; backend IDs change but identity stays | PASS |

## 3. Exact multi-SCC execution evidence

Source fixture: examples/v09_multi_scc/multi_scc.atom

- Actual VM output: 31
- Instructions executed: 59
- AST Call occurrences: 8
- Decoded CALL occurrences: 8
- Unique semantic graph edges: 8
- Recursive SCCs: {alpha,beta}; {cycle_x,cycle_y,cycle_z}
- One-way cross-component edge: beta -> cycle_x
- Disconnected singleton: isolated
- Non-recursive singleton components: helper and main
- Identity binding verifier: true

The exact VM JSON, MXBC binary and .mxid.json manifest are preserved in the GitHub Actions artifact.

## 4. Adversarial and regression coverage

Focused tests: 57/57 PASS.
Full repository suite: 824/824 PASS.
Skip: 0. Failure: 0.

Adversarial tests include declaration-order permutation, Call order permutation, duplicate Call occurrence accounting, direct self-recursion, multiple SCCs, independent reachability, identity duplicate injection, identity swap, missing provenance, forged source name, unknown identity, wrong decoded CALL target after rehash, raw Function Record reordering, unknown manifest version, truncated manifest, deterministic encode/decode/re-encode, call-depth limit and instruction budget.

## 5. Important v2.0 contract interpretation

The v2.0 contract requires numeric Function IDs and record order to follow source declaration order. A raw artifact whose Function Records are reordered without corresponding source declaration order is noncanonical and must be rejected. The correct order-independence property is that recompiling a declaration-order permutation preserves stable source identities and backend symbols while assigning new artifact-local numeric IDs in the new source order.

## 6. Known coverage limits

- The test oracle is independent for canonical identity hashing, backend-symbol decoding and reachability, but it is not a second full ATOM parser/typechecker.
- The suite uses deterministic metamorphic fixtures and BFS reachability; it does not yet run Hypothesis-generated arbitrary ASTs/graphs.
- The current language has no module declarations, so real source-level cross-module namespace collision is not testable.
- Identity-specific function-count and edge-count exhaustion tests remain unimplemented; general MXBC resource checks and graph input limits remain separate regression domains.
- v0.9 currently provides Function and Call occurrence provenance, not a complete instruction-by-instruction source map for every emitted non-CALL instruction.
- Independent Gemini review and multi-provider AI review have not run; status remains NOT VERIFIED.
