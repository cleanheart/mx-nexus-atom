# P0-010-R1 — Diagnostic Before / After Evidence

## Duplicate initializer declaration

Reproduction source:

```atom
fn main() -> Int {
  let index: Int = 9
  for (let index: Int = 0; index < 1; index = index + 1) { }
  return index
}
```

### Before correction

The old parser assigned the initializer AST span from the enclosing statement's `start`, which is the `for` keyword. The following is a baseline reconstruction from the parent-branch parser logic (not a separately captured pre-fix CI log):

```text
<source>:3:3 — Variable 'index' already declared [scope]
  for (let index: Int = 0; index < 1; index = index + 1) { }
  ^^^^^^^^^^^^^^^^^^^^^^^
```

### After correction — actual Run #231 output

```text
<source>:3:8 — Variable 'index' already declared [scope]
  for (let index: Int = 0; index < 1; index = index + 1) { }
       ^^^^^^^^^^^^^^^^^^
```

The start position is now column 8, the `let` token. The regression test also verifies the UTF-8 byte offset and line/column fields.

## Unknown assignment initializer

Reproduction:

```atom
fn main() -> Int {
  for (missing = 0; true; missing = missing + 1) { }
  return 0
}
```

Actual Run #231 output:

```text
<source>:2:8 — Unknown local 'missing' [scope]
  for (missing = 0; true; missing = missing + 1) { }
       ^^^^^^^^^^^
```

The error now points to the initializer target identifier at column 8.

## Provenance

Both after-correction diagnostics were printed by GitHub Actions Run #231, Job ID 147242585326, on exact tested SHA `a3f2ca382c31e10b2793b927e277d8729c82476f`.

Run: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47996965928
