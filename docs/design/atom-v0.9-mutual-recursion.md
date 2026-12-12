# ATOM V0.9 — Mutual Recursion

**Status:** Mission implementation; not frozen as a language or MXBC contract.
**Mission:** `MX-ATOM-V09-MUTUAL-RECURSION-001`
**Base verified commit:** `398aaad9ef90df4f04a02b88027e210747fda77b`

## Capability

Two or more functions may call one another in a cycle. The existing V0.9 compiler builds a semantic call graph, finds strongly connected components (SCCs), verifies that emitted MXBC v2 CALL targets match the semantic graph, and relies on the VM's bounded call-depth and instruction budgets.

No opcode or MXBC v2 binary contract change is introduced. V0.8 remains unchanged.

## Source example

```atom
fn is_even(n: Int) -> Int {
  if (n == 0) {
    return 1
  } else {
    return is_odd(n - 1)
  }
}

fn is_odd(n: Int) -> Int {
  if (n == 0) {
    return 0
  } else {
    return is_even(n - 1)
  }
}

fn main() -> Int {
  return is_even(10)
}
```

Expected and actual acceptance target: `vm_output: 1`.

Run:

```bash
python tools/atomc_v09.py examples/v09_mutual_recursion/is_even_odd.atom --run --json
python -m unittest tests.test_v09_mutual_recursion -v
```

Expected call graph (source function ordinals): `0 -> 1`, `1 -> 0`, `2 -> 0`.
Expected recursive SCC: `[[0, 1]]`.
The decoded MXBC function labels are canonical backend names `$fn0`, `$fn1`, `$fn2`; CALL parity maps those labels back to source ordinals.

## Negative and regression behavior

- Wrong argument type: compile-time rejection.
- Wrong return type: compile-time rejection.
- Infinite mutual cycle: runtime rejects at configured maximum call depth.
- Tiny instruction budget: runtime rejects with `Instruction budget exceeded`.
- Direct factorial recursion remains `120`.
- Non-recursive calls remain supported.

## Prior limitation removed

Previously the V0.8 policy rejected recursive call graphs. V0.9 accepts indirect cycles (mutual recursion) while preserving static type checks and runtime resource bounds. This does not guarantee termination.
