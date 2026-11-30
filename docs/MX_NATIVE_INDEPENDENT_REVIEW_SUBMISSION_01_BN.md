بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# External researcher submission: MX Native Language access-blocked assessment
Date: 2026-11-30
Provenance: user-pasted report; model/provider identity not declared or authenticated.
Track: MX Native Language code audit, **NOT** a 2025 Basmala expected-E70 research answer.

## External researcher's actual observation
The reviewer tried public unauthenticated access to https://github.com/cleanheart/mx-nexus-atom and received a 404/access error; no source files or CI logs were inspected by that reviewer. All 29 proposed scenarios were NOT EXECUTED by that reviewer. This does **not** prove the repo does not exist or that the software lacks tests.

The repository is private. Keep it private; don't ask for pasted access tokens and don't publish to facilitate external inspection. Authorized GitHub integration can access it.

## Independent inspection performed by MX through authorized GitHub integration
Actually fetched:
- `README.md`: only '# mx-nexus-atom', minimal.
- `mx/lexer.py`: NFC requirement; forbidden Unicode controls/formats including U+200B, capped 4096 source characters; Arabic keywords/ASCII identifiers.
- `mx/native.py`: strict **seven-declaration, one-operation SUM_EVEN** parse. Does not support a general `let` language, user functions, recursion, string literals, or exceptions. Parse to a `MXProgram` immutable record; execute through IR and semantics.
- `mx/ir.py`: typed `AtomIR` with `SUM_EVEN`, List<Int> -> Int only, structural validation; no IR serializer.
- `mx/semantics.py`: max 10,000 integers; per integer |x|<=10^15; no eval/exec, only even-filter and sum; result is deterministic.
- `tests/test_native.py`: test example, unknown operations rejected, non-NFC rejected, bool rejected, size checks, source validation; explicit U+200B rejection.
- `tests/test_lexer.py`: token spans, CRLF, invalid input, determinism, bounds.

## Review mapping for original 29 proposed scenarios
Status terms: COVERED = existing specific code/test inspected; PARTIAL = related facility exists but no exact requested test; UNSUPPORTED = not part of the published v0.1 grammar; NOT VERIFIED = no evidence for the proposed cross-tool verification.
| ID | Proposed case | Actual status | Notes |
|---|---|---|---|
| T01 | empty source -> empty AST | UNSUPPORTED | design rejects blank source |
| T02 | U+200B ignored | COVERED, OPPOSITE EXPECTED | explicitly rejected as invisible format character |
| T03 | invalid Unicode | PARTIAL | non-NFC and forbidden categories rejected, bytes decoder behavior untested |
| T04 | `let x=` syntax error | UNSUPPORTED | no let syntax; rejects unsupported syntax |
| T05 | undeclared variable | UNSUPPORTED | fixed SUM_EVEN seven declaration DSL |
| T06 | annotated String to Int | UNSUPPORTED | no general variable declaration |
| T07 | recursive function | UNSUPPORTED | no user-defined function |
| T08 | unbounded recursion | NOT APPLICABLE | user recursion impossible in v0.1 |
| T09 | IR serialization | UNSUPPORTED | no IR serialization API |
| T10 | constant folding | UNSUPPORTED | no expression optimizer |
| T11 | deterministic random seed | NOT APPLICABLE | no randomness or RNG in executed operation |
| T12 | concurrent mutation | PARTIAL | immutable IR and pure bounded evaluate, no concurrency stress evidence |
| T13 | malicious string injection | COVERED | arbitrary code and unsupported root rejected; no general strings |
| T14 | too-large integer | COVERED | runtime int abs bound explicitly tested; literal grammar is restrictive |
| T15 | nested scopes | UNSUPPORTED | no nested blocks |
| T16 | invalid token | COVERED | lexical errors tested |
| T17 | malformed IR | PARTIAL | validate() checks dataclass fields, but no dedicated exhaustive malformed-IR suite inspected |
| T18 | arity mismatch | UNSUPPORTED | no user functions |
| T19 | return type mismatch | UNSUPPORTED | one fixed operation |
| T20 | pure function side effects | PARTIAL | code path is pure computation; no formal effect proof |
| T21 | Bengali identifier and numerals | UNSUPPORTED | identifiers ASCII only |
| T22 | multiline string | UNSUPPORTED | no strings |
| T23 | catch custom exception | UNSUPPORTED | no language-level exception handling |
| T24 | memory cap | PARTIAL | list-length/int and source bound exist; no measured memory exhaustion test |
| T25 | docs generator | NOT VERIFIED | not inspected |
| T26 | Coq, Isabelle, TLA+ formal proof | NOT VERIFIED | no proof artifact inspected |
| T27 | CI executed | COVERED AT PROJECT LEVEL | authorized GitHub Actions shows passing Python suite; not equivalent to executing these 29 |
| T28 | Windows/Linux equivalence | NOT VERIFIED | no cross-platform result inspected |
| T29 | unknown keyword | COVERED | lexical rejection test present |

## Important distinction
- Existing working executable = narrow v0.1 `SUM_EVEN` prototype.
- Full language grammar, general functions, compiler optimization, Bengali identifiers and formal verification are **not implemented in the inspected code**.
- Existing CI passing is evidence for tests it actually runs, not proof of arbitrary soundness/security.
- U+200B rejection is a safer policy than silently skipping invisible characters; reviewer T02's expected result should be corrected.

## Security findings
- Good controls inspected: no eval/exec in this code path, restrictive syntax, NFC, forbidden invisible controls, bounded source and numeric inputs, typed IR.
- Still to review: network permissions/capabilities across all modules, end-to-end taint tracking, confusable Unicode policy if identifiers later expanded, global runtime memory and CPU quotas, cross-platform determinism.
- Claim of formal correctness or production security remains UNVERIFIED.

## Privacy-preserving review workflow
Owner can grant repository-specific, time-limited, least-privilege, read-only GitHub collaborator/team access to approved auditors, or export a **sanitized audited source snapshot**; never publish private tokens into AI chat. The private repository needs no public visibility for authorized peer review. A detailed `README.md` with v0.1 scope and test commands would reduce confusion.

## Next steps
1. Track this external report as code audit, separate from seven Basmala E70 answer slots.
2. Create a scope matrix where tests are either applicable, unsupported, or not tested; do not claim all 29 ran.
3. Add conformance tests for exact lexer behaviors and malformed IR; extend language only after a formal design.
4. Distribute sanitized snapshot to an authorized auditor only with project owner approval.

**العلمُ بالأمانة، والتحليلُ بالدقة، والحكمُ بالبرهان.**
