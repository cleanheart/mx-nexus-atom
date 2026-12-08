# MX-ATOM LANGUAGE ADVANCEMENT P0-004

Status: PARTIAL — source scope and AST diagnostic-span implementation committed; exact-SHA regression rerun and independent review pending.

## Baseline
- P0-003 base: `6b8d46cc1c19c039ff34b31bfc9bceff84d43ced`
- P0-003 CI: `47971089148`, success.
- New development branch: `mission/atom-source-lifetime-p0-004`
- Frozen contract blob verified on main: `c01268d49cda864254cd70cc012f9d88e3df7fac`

## Capability added
AST nodes carry immutable source spans with UTF-8 byte offsets and line/column coordinates. The source type checker enforces child lexical environments and reports source-located scope/type diagnostics. CFG lowering emits KILL_LOCAL at normally completing scope exits and does not append dead cleanup after RETURN.

## Demonstration
Six checked-in ATOM programs cover nested scope, escape, sibling isolation, independent branch locals, nested lifetime, and nested escape. Valid source is compiled to MXBC v2.0 and runtime results are asserted. Invalid scope uses are rejected with exact source coordinates.

## Remaining gates
- Exact-SHA CI rerun pending.
- Independent review of P0-003 and P0-004 pending.
- Owner acceptance pending.
- No merge, release, deployment, or canonical promotion.
