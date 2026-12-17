# F-006 Specification Acceptance Criteria

Status: PROPOSED — NOT EXECUTED / NOT PASS
Specification: MX-ATOM-LANG-F006 0.9-M0
Baseline: 460425f47aa12450b7ba7a7dd9260e55ff5b26b2

## A. Specification completeness
| ID | Criterion | Measurement | Status |
|---|---|---|---|
| AC-SPEC-01 | Every supported node has lexical, grammar, typing, operational and rejection semantics | 100% node-family mapping | NOT VERIFIED |
| AC-SPEC-02 | Every normative rule has positive and negative example | 100% rule coverage | proposal authored; review pending |
| AC-SPEC-03 | Unsupported features fail closed | negative fixture per unsupported family | NOT VERIFIED |
| AC-SPEC-04 | Every unresolved decision is registered | zero unregistered open choices | OPEN |
| AC-SPEC-05 | MXBC v2 blob unchanged | exact blob SHA match | VERIFIED on inspected source branch |

## B. Independent parser/oracle
| ID | Criterion | Threshold | Status |
|---|---|---:|---|
| AC-ORACLE-01 | Independent parser/grammar validator has no production lexer/parser/AST-builder imports | 0 forbidden imports | NOT VERIFIED |
| AC-ORACLE-02 | Parser corpus: precedence, associativity, nesting, declarations, malformed syntax, Unicode | 100% required fixture coverage | NOT VERIFIED |
| AC-ORACLE-03 | Valid generated differential programs | >=10,000 | proposed; NOT VERIFIED |
| AC-ORACLE-04 | Unexpected value/type/branch/call/identity mismatches | 0 | proposed; NOT VERIFIED |
| AC-ORACLE-05 | Runtime trap-category parity | 100% defined trap corpus | proposed; NOT VERIFIED |
| AC-ORACLE-06 | Cross-language approved fixtures | 100% semantic identity/result parity | denominator needs Owner approval |
| AC-ORACLE-07 | Graph/SCC oracle parity | 100% defined corpus | bounds need definition |
| AC-ORACLE-08 | Mutation testing | >=90% defined semantic mutants detected | catalogue not frozen |
| AC-ORACLE-09 | Exact-head CI | 3 green runs on same full commit SHA | proposed; no qualifying current evidence |

## C. Numeric/trap matrix
Test MIN, MIN+1, -1, 0, 1, MAX-1, MAX; each arithmetic operator at overflow/underflow boundaries; MIN/-1 and MIN%-1; positive/negative division/remainder sign combinations; zero and dynamic-zero divisors; one beyond each boundary.
Accept only if representable results match exactly, no wrap/saturation/promotion occurs, zero divisor has stable category, static errors reject before artifact creation, runtime traps match reference/VM, and each row records source/compiler/artifact digests plus both results/traps.
Status: NOT VERIFIED. Existing differential closure leaves i64 boundary and arithmetic trap parity unverified.

## D. Multilingual/Unicode matrix
For English canonical keywords and Owner-approved Bengali/Arabic aliases, test NFC/non-NFC, aliases, ASCII and approved localized numerals, combining marks, mixed-script confusables, bidi/join controls, source spans and source digests.
Accept only if approved translations yield identical typed semantic identity/results, provenance remains distinct where bytes differ, unsupported aliases/numerals reject, and normalization never silently rewrites source bytes.
Status: NOT VERIFIED; alias/numeral/join-control decisions open.

## E. Identity/alpha-normalization
Transformations: function declaration permutation; local rename; function rename; permitted local declaration reorder; comments/line endings/source spans; parameter order/type; return type; body change with same signature.
Expected: declaration permutation preserves stable IDs/semantic digest while MXBC IDs follow source order; local rename preserves semantic digest but changes provenance; function rename changes identity under schema v1; parameter order/type changes identity; return type is ABI metadata and checked; body change preserves function identity but changes semantic digest; no identity from source ordinal/span.
Status: PARTIAL historical evidence; complete exact-head matrix NOT VERIFIED. Function-name multilingual behavior needs Owner decision.

## F. Control flow/resources
Test direct/mutual/three-node recursion, disconnected functions, cross-SCC edges; while/for zero/one/many iterations; nested branches/loops; call-depth and step-budget exact/one-over; missing return, unreachable statement, invalid condition/update, scope escape, break/continue rejection.
Accept only 100% reference/VM parity for defined supported cases, deterministic rejection/traps for invalid cases, no hang or host exhaustion.
Status: PARTIAL; complete matrix NOT VERIFIED.

## G. Reproducibility
Each run retains full SHA/branch, compiler/runtime/Unicode versions, command/exit/counts/skips, raw output/artifact digests, source/MXBC digests, oracle import audit and manifest verification output. Green run on another SHA does not count.
Fresh-clone procedure: (1) clone research branch into clean temp directory; (2) verify checkout SHA; (3) run SHA-256 manifest verification; (4) verify all five deliverables/hashes; (5) retain output and exit code.
Status: NOT EXECUTED. GitHub API read-back is not a fresh clone.

## H. F-006 M0 gate
Owner decisions recorded; spec/matrix aligned; unsupported constructs fail closed; independent parser boundary documented/accepted; acceptance denominators frozen; MXBC v2 blob unchanged; exact-head CI and fresh-clone manifest verification complete.
No criterion is PASS merely because it is documented.
