# P0-003 Test Results

## Final exact-SHA CI
- Tested commit: `6b8d46cc1c19c039ff34b31bfc9bceff84d43ced`
- Full repository suite: **375/375 PASS**
- Failures: 0
- Errors: 0
- Skips: 0
- Workflow: [Run 47971089148](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47971089148)

## Required demonstration matrix
| Case | Demonstration | Expected | CI outcome |
|---|---|---|---|
| A | Both branch predecessors STORE_LOCAL | ACCEPT | PASS |
| B | One branch KILL_LOCAL, join LOAD_LOCAL | REJECT | PASS |
| C | STORE_LOCAL after join then LOAD_LOCAL | ACCEPT | PASS |
| D | Nested branch joins, every path initializes | ACCEPT | PASS |
| E | Loop back-edge with lifetime restored | ACCEPT / converge | PASS |
| E-negative | Back-edge must not mask unsafe exit LOAD | REJECT | PASS |

## Executable source artifacts
- `examples/branch_join_lifetime.atom`: compiled from checked-in file; parsed, semantically checked, lowered to typed CFG, encoded as MXBC v2.0, strict-decoded/verified, and executed. Both Bool inputs returned 42.
- `examples/invalid_branch_condition.atom`: compiled from checked-in file and rejected with a semantic TypeCheckError because Int is not a valid if-condition; Bool is required.

## Additional CI matrix
- ATOM v0.2: 17 tests, PASS.
- Integrated v0.2 compiler/runtime: 11 tests, PASS.
- Compiler vertical slice: 13 tests, PASS.
- Structured compiler + CFG verifier: 31 tests, PASS.
- Explicit v0.1 compatibility: 14 tests, PASS.
- Frozen MXBC v2 contract: 4 tests, PASS.

Dedicated workflow steps overlap the full suite and are not additive to 375.

## Preserved failed diagnostic runs
- [Run 47970619855](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47970619855): 375 discovered; 3 failures, 1 error. Root cause: entry-block back-edge policy and transient join validation.
- [Run 47970781469](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47970781469): 375 discovered; 3 failures. Root cause: stale test expectations and a cycle fixture targeting the entry block.
- Both failures were corrected before the final successful run; neither is erased.

## Diagnostic limitation
The invalid source receives a semantic TypeCheckError. Exact source byte offsets and line/column spans are not yet carried through the AST/type-checker and remain a follow-up enhancement.
