# MX-ATOM LANGUAGE ADVANCEMENT P0-004

Status: PARTIAL — source scope enforcement, source spans, six demonstrations and final exact-SHA CI PASS; independent review and Owner acceptance pending.

## Verified base and final candidate
- Parent P0-003 SHA: `6b8d46cc1c19c039ff34b31bfc9bceff84d43ced`
- New branch: `mission/atom-source-lifetime-p0-004`
- Final exact tested SHA: `793e0e508fa00d3c57131024e21524780ed4c389`
- P0-003 branch remains at its original SHA.
- Frozen MXBC contract blob on main, P0-003 and P0-004: `c01268d49cda864254cd70cc012f9d88e3df7fac`.

## New compiler capabilities
- AST nodes carry immutable source spans with UTF-8 byte offsets and one-based line/column ranges.
- Type checker uses child lexical environments; branch and nested locals cannot escape.
- Source semantic errors carry category and render filename, exact line/column, source fragment and caret.
- Lowerer emits KILL_LOCAL at normally completing scope exits; no post-RETURN dead cleanup is emitted.
- P0-003's CFG definite-initialization verifier remains in the pipeline.

## Demonstrations
- Six checked-in source programs A-F cover all required accept/reject cases.
- Valid A, D and E compile to MXBC v2.0, strict-decode/verify and execute with asserted outputs.
- Invalid B, C and F are rejected before CFG lowering with source-located scope diagnostics.
- CI stdout includes AST, typed CFG and diagnostic snapshots; snapshots are also recorded in SOURCE-AST-CFG-SNAPSHOTS.md.

## CI
- Run 47972732670, job 147162654137.
- Exact SHA `793e0e508fa00d3c57131024e21524780ed4c389`.
- Full repository suite: 386/386 PASS.
- URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47972732670

## Safety and remaining gates
- main, PR #11, PR #13 and P0-003 branch remain unchanged.
- Frozen MXBC v2.0 contract unchanged.
- No merge, release, deployment or canonical promotion.
- Independent review pending; no independent agents/reviewer claimed.
- Owner acceptance pending.
