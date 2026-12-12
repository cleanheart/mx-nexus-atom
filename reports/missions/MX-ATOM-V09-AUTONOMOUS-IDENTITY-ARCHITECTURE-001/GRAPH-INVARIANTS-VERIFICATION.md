# Graph Invariants Verification — MX-ATOM v0.9

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Base SHA: 3814d5ad8ba09a09c1d7814316f5dce37f2cb52e
Implementation/test snapshot: a089821d964f45a9217fb052e82c239a656ac3be

## 1. Graph model

V is the set of stable Function Identity strings. E is the set of unique directed pairs (caller identity, callee identity). The AST call-occurrence ledger is a multiset, not E.

SCC computation uses temporary dense integers for sorted stable identities only as algorithm inputs. Results are immediately converted back to stable identity strings. Temporary integers are not semantic identity or proof keys.

## 2. Invariants and evidence

| Invariant | Method | Result |
|---|---|---|
| Identity independent of declaration order | Two source permutations + independent canonical-hash oracle | PASS |
| AST Function Node Identity independent of declaration order | Compare AST Function IDs by source name | PASS |
| Call Edge order independent of SCC | Reverse expression Call order in equivalent graph | PASS |
| SCC members mutually reachable | Independent BFS for every pair | PASS |
| Different SCCs not mutually reachable | Independent BFS across component pairs | PASS |
| Self-loop forms one-node recursive SCC | Direct recursion fixture | PASS |
| Multiple SCCs remain separate | {alpha,beta} and {cycle_x,cycle_y,cycle_z} | PASS |
| One-way cross-SCC edge does not merge SCCs | beta -> cycle_x; no reverse path | PASS |
| Disconnected function remains singleton | isolated fixture | PASS |
| Non-recursive helper remains non-recursive | helper reachable from main, no return path | PASS |
| Duplicate calls preserve occurrence count | helper called twice from main | PASS |
| Duplicate calls do not create extra graph edge | AST=2; decoded CALL=2; unique edge=1 | PASS |
| Semantic and decoded CALL identity parity | Source+artifact+manifest verifier and independent oracle | PASS |
| Raw backend reorder violating v2.0 order | Reordered artifact with updated locator | PASS (rejected) |
| Recompiled declaration permutation | Identity/symbol fixed; local numeric IDs reassigned | PASS |

## 3. Exact multi-SCC execution

Source: examples/v09_multi_scc/multi_scc.atom
- Actual VM output: 31
- Instructions executed: 59
- AST Call occurrences: 8
- Decoded CALL occurrences: 8
- Unique semantic graph edges: 8
- Recursive SCCs: {alpha,beta}; {cycle_x,cycle_y,cycle_z}
- One-way edge: beta -> cycle_x
- Disconnected singleton: isolated
- Non-recursive singleton components: helper and main
- Identity binding verifier: true

## 4. Regression evidence

Focused tests: 57/57 PASS.
Full repository suite: 824/824 PASS.
Skip: 0. Failure: 0.

Adversarial coverage includes declaration and Call order permutations, duplicate calls, direct recursion, multiple SCCs, reachability, identity duplicate injection/swap, missing/forged/unknown provenance, wrong decoded CALL target after rehash, raw Function Record reorder rejection, unknown manifest version, truncation, encode/decode/re-encode, call-depth and instruction budget.

## 5. Limits

- Oracle is independent for canonical identity fixtures, backend-symbol reconstruction and reachability, but is not a second full ATOM parser.
- No Hypothesis-generated arbitrary AST/graph campaign yet.
- No source-level module namespace collision test because modules do not exist.
- Identity-specific function/edge exhaustion tests remain open.
- Full instruction-by-instruction provenance for non-CALL instructions remains incomplete.
- Gemini and multi-provider AI review have not run: NOT VERIFIED.
