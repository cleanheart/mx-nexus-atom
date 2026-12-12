# ATOM V0.9 — Bounded Recursive Function Calls

**Status:** Initial executable mission implementation; not frozen as a language or MXBC contract.
**Mission branch:** `mission/atom-v0-9-bounded-recursion-001`
**Base:** `mission/atom-v0-7-core-001` at `0f8480e309cf039101b019483f678a9455980a23`

## Feature selection

V0.8 already has function declarations, type-checked calls, MXBC v2 `CALL`, and a VM call-depth/instruction budget. Its compiler entry rejects direct and indirect recursion. V0.9 adds a versioned compiler entry that accepts recursive strongly connected components while preserving the existing VM limits.

This feature does not add an opcode, alter the MXBC v2 binary contract, change the V0.8 entry point, or modify Main/Contract. Semantic call edges are checked against decoded MXBC CALL targets before the build is accepted.

## Semantics

- A function may call itself directly or participate in a mutually recursive call cycle.
- Every call target and argument is still checked by the existing typed compiler.
- The semantic call graph is validated with the iterative SCC implementation.
- The compiler compares semantic call edges with the actual emitted MXBC `CALL` instructions.
- Runtime execution remains bounded by `MAX_CALL_DEPTH=64` and `MAX_EXECUTED_INSTRUCTIONS`.
- A user may lower the call-depth or instruction budget for one execution; limits cannot be raised above the VM constants.
- Exceeding either budget raises a deterministic runtime error. There is no unbounded execution guarantee.
- V0.8 keeps its previous policy and continues to reject recursive source.

## Executable example

```atom
fn factorial(n: Int) -> Int {
  if (n <= 1) { return 1 } else {
    return n * factorial(n - 1)
  }
}
fn main() -> Int { return factorial(5) }
```

Expected and intended VM result: `120`.

Run:

```bash
python tools/atomc_v09.py examples/v09_bounded_recursion/factorial.atom --run
```

The CLI reports semantic/provenance digests, call edges, SCCs, MXBC SHA-256, actual VM output, instruction count and trace.

## Failure case

`unbounded_recursion.atom` intentionally recurses without a base case. It compiles, but execution must stop with `Maximum call depth exceeded` before the host stack is exhausted.

```bash
python tools/atomc_v09.py examples/v09_bounded_recursion/unbounded_recursion.atom --run --max-call-depth 4
```

## Previous limitation and new capability

Before V0.9, recursive call graphs were rejected before MXBC emission. V0.9 accepts well-typed recursive functions and executes them through the existing CALL opcode and bounded VM. It does not promise termination; the depth and instruction budgets are the safety boundary.

## Explicit non-goals

Native String values, ownership/borrow checking, modules, self-hosting compiler replacement, new MXBC sections/opcodes, changes to the frozen MXBC v2 contract, and changes to V0.1/V0.8 behavior are outside this feature.
