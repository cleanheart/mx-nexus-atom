# MX-ATOM P0-010 — Runtime Outputs

## Requested program

```atom
fn main() -> Int {
  let total: Int = 0
  for (let index: Int = 0; index < 5; index = index + 1) {
    total = total + index
  }
  return total
}
```

## Actual VM result from GitHub Actions

- GitHub Actions Run: #225 / 47994489160
- Tested SHA: `ddd9d82ced55a8c801822be0f18da05f0c41e040`
- Runtime value: `10`
- Instructions executed: `82`
- Pipeline: ATOM source → AST → type check → CFG verification → MXBC v2.0 encode/decode → VM execution

The test's runtime result was printed by the CI runner and then asserted by the test. The trace contains repeated condition/body/update/back-edge cycles, followed by `KILL_LOCAL` and `RETURN`.

Selected raw log prefix:

```text
P0-010 VM RESULT: {'value': 10, 'instructions_executed': 82,
```

The VM result is observed output, not a manually calculated expected value.
