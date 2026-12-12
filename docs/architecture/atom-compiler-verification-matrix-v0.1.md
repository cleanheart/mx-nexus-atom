# ATOM Compiler Verification Matrix v0.1 (Mirror)

This matrix defines required evidence. A test file existing is not proof that it passed. A green CI job is scoped only to the commit and test command shown in its logs.

| ID | Layer | Required positive cases | Required rejection / boundary cases | Evidence |
|---|---|---|---|---|
| LEX-01 | Lexer | Arabic keywords, ASCII identifiers, integers, operators, LF/CRLF, comments | unknown keywords, invalid symbols, controls, bidi, non-NFC, size limit | tokens + source spans |
| PAR-01 | Parser | canonical 7-line program, comments, CRLF | missing/extra/reordered/duplicate declarations, spacing violations, unknown fields | parsed structure + diagnostic |
| IR-01 | Typed IR | supported operation and exact types | forged objects, invalid identifiers, unsupported op/type, bool confusion | canonical IR snapshot |
| SEM-01 | Semantics | empty, positive/negative, zero, mixed, max bounds | bool, str, wrong container, >10k values, integer overflow | expected/actual |
| BC-01 | Emitter | deterministic canonical MXBC v1 | wrong IR, unsupported operation, invalid type | artifact bytes + SHA-256 |
| BC-02 | Decoder | canonical header/payload/digest | truncation, trailing bytes, wrong magic/version/flags/length/digest/opcode/HALT | error code |
| VM-01 | Runtime | empty, signed values, stable order | wrong input type, bool, size/int limits, malformed artifact | result + trace |
| INT-01 | Integration | source -> bytecode -> VM | malformed source never emits runnable artifact | end-to-end evidence |
| DET-01 | Determinism | repeated compilation yields identical bytes | altered source/compiler version changes build identity | SHA-256 comparison |
| SEC-01 | Safety | pure deterministic execution | no host I/O, imports, eval/exec, dynamic code, unbounded work | static scan + negative tests |
| SELF-01 | Self-hosting | bootstrap and ATOM compiler agree | divergent output, hidden unsupported syntax | two-stage build + reproducibility report |

## Required test record

Each test record must contain: test ID, layer, source commit SHA, file SHA(s), input fixture, expected outcome, actual outcome, status (PASS/FAIL/BLOCKED/NOT VERIFIED), CI run/job URL, artifact digest if applicable, and reviewer.

## Status semantics

- PASS: executed in the identified environment and all assertions passed.
- FAIL: executed and one or more assertions failed.
- BLOCKED: execution could not proceed because a named dependency/permission/tool was unavailable.
- NOT VERIFIED: source was inspected or test was authored, but no execution evidence exists.

No inferred PASS. No aggregation may hide a failed or blocked sub-suite.
