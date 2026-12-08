# MX-ATOM LANGUAGE ADVANCEMENT P0-004

Status: PARTIAL — source scope enforcement, diagnostic spans, six source demonstrations and final exact-SHA CI PASS; independent review and Owner acceptance pending.

## Verified base and final candidate
- Parent P0-003 SHA: `6b8d46cc1c19c039ff34b31bfc9bceff84d43ced`
- New branch: `mission/atom-source-lifetime-p0-004`
- Final exact tested SHA: `f496c07abe4d2ea2a5b6d1794e4f9dfa53f7be16`
- P0-003 branch remains at its original SHA.
- Frozen MXBC contract blob on main, P0-003 and P0-004: `c01268d49cda864254cd70cc012f9d88e3df7fac`.

## New compiler capabilities
- AST nodes carry immutable source spans with UTF-8 byte offsets and one-based line/column ranges.
- LF, CRLF and CR source line endings map consistently.
- Type checker uses child lexical environments; branch and nested locals cannot escape.
- Source semantic errors carry category and render filename, exact line/column, source fragment and caret.
- Lowerer emits KILL_LOCAL at normally completing scope exits; no post-RETURN dead cleanup is emitted.
- P0-003's CFG definite-initialization verifier remains in the pipeline.

## Demonstrations
- Six checked-in source programs A-F cover all required accept/reject cases.
- Valid A, D and E compile to MXBC v2.0, strict-decode/verify and execute with asserted outputs.
- Invalid B, C and F are rejected before CFG lowering with source-located scope diagnostics.
- CI stdout includes AST snapshots for all six inputs, typed CFG snapshots for valid inputs and diagnostics for rejected inputs. A concise transcription is in SOURCE-AST-CFG-SNAPSHOTS.md.

## CI
- Run 47973361769, job 147164744063.
- Exact SHA `f496c07abe4d2ea2a5b6d1794e4f9dfa53f7be16`.
- Full repository suite: 387/387 PASS.
- URL: https://github.com/cleanheart/mx-nexus-atom/actions/runs/47973361769

## Safety and remaining gates
- main, PR #11, PR #13 and P0-003 branch remain unchanged.
- Frozen MXBC v2.0 contract unchanged.
- No merge, release, deployment or canonical promotion.
- Independent review pending; no independent agents/reviewer claimed.
- Owner acceptance pending.
