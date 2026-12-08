# P0-003 Test Results

## Exact-SHA CI
- Tested commit: `47ebf1fbad0760a71ccde89fd6543ee53fff19a2`
- Full repository suite: **375/375 PASS**
- Failures: 0
- Errors: 0
- Skips: 0 reported by the full-suite summary.
- Workflow: [Run 47970882403](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47970882403)

## Focused CFG/IR cases
- Case A — both branches STORE_LOCAL: ACCEPT.
- Case B — one branch KILL_LOCAL, join LOAD_LOCAL: REJECT.
- Case C — STORE_LOCAL after join then LOAD_LOCAL: ACCEPT.
- Case D — nested branch joins with all-path initialization: ACCEPT.
- Case E — loop back-edge with reinitialization: ACCEPT and converges.
- Adversarial loop — back-edge initialization cannot make unsafe exit LOAD valid: REJECT.
- Source artifact compile/verify/runtime: both inputs return 42.
- Invalid source artifact: Int if-condition rejected; Bool required.

## Additional CI matrix
- ATOM v0.2: 17 tests, PASS.
- Integrated v0.2 compiler/runtime: 11 tests, PASS.
- Compiler vertical slice: 13 tests, PASS.
- Structured compiler + CFG verifier: 31 tests, PASS.
- Explicit v0.1 compatibility: 14 tests, PASS.
- Frozen MXBC v2 contract: 4 tests, PASS.

Dedicated workflow steps overlap the full suite and are not additive to the 375 count.

## Preserved failed diagnostic runs
- [Run 47970619855](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47970619855): 375 discovered; 3 failures, 1 error. Root cause: Entry-block back-edge policy and transient join validation.
- [Run 47970781469](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47970781469): 375 discovered; 3 failures. Root cause: test expectations and a cycle fixture that looped directly to the entry block.
- Corrections were committed before the successful run. These failures are retained, not overwritten.

## Diagnostic limitation
The invalid source receives a semantic TypeCheckError, but the current AST/type-checker does not yet attach exact source byte offsets or line/column spans. This acceptance item is therefore only partially satisfied.
