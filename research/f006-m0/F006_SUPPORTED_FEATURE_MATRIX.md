# F-006 Supported Feature Matrix

Specification: MX-ATOM-LANG-F006 0.9-M0
Status: PROPOSAL — OWNER REVIEW REQUIRED
Source snapshot: 460425f47aa12450b7ba7a7dd9260e55ff5b26b2

Legend: S=proposed supported; U=unsupported/reject; P=partial/profile-dependent; NV=not independently verified. Tokens/AST nodes alone do not prove end-to-end support.

| Area | M0 proposal | Existing evidence | Boundary / negative case | Status |
|---|---|---|---|---|
| UTF-8 | Unicode scalar UTF-8 | lexer validates text/length | malformed bytes/surrogates reject | P |
| NFC | require already NFC; preserve bytes | lexer rejects non-NFC; reference identity checks NFC | decomposed spelling rejects | S; parser independence NV |
| Identifiers | Unicode L start, L/M/N continuation, underscore | lexer category predicates | leading mark/bidi controls reject | P |
| Bangla/Arabic keywords | explicit aliases only | multilingual frontend exists; exact alias table not established in reviewed evidence | unregistered alias rejects | P; Owner decision |
| Numerals | ASCII decimal only | lexer scans ASCII digits | Bengali/Arabic-Indic digits reject | proposal; Owner decision |
| Int | signed checked i64 | v0.9 reference uses INT_MIN/MAX checks | out-of-range operation traps | S; VM parity NV |
| Bool | true/false; distinct from Int | type checker/reference evaluator | Bool-as-Int rejects | S |
| Unary +/- | Int only | Pratt parser/reference evaluator | Bool unary rejects | S |
| + - * | checked Int | reference evaluator checked arithmetic | overflow/underflow trap | S; VM parity NV |
| / % | truncating division; remainder a-q*b | reference evaluator trunc_div; zero traps | zero and MIN/-1 edges | P; Owner decision |
| Comparisons | Int ordering; same-type equality | parser/type checker/reference evaluator | Int/Bool equality rejects | S |
| Precedence | comparison < add/sub < mul/div/mod < unary | parser precedence map; left-associative Pratt loop | 2+3*4; chained comparison type reject | S; independent parser NV |
| let/assignment | typed lexical bindings; no shadowing | type checker/reference evaluator | unknown target/type mismatch/shadowing reject | S; scope oracle NV |
| Functions/calls | named, typed, exact arity | type checker/reference interpreter | unknown function/wrong arity rejects | S |
| Recursion | direct/mutual bounded | v0.9 fixtures/reference interpreter | depth/step budget trap | S; exact profile budget open |
| if/else | Bool, explicit arms | AST/type checker/CFG/VM fixtures | missing else or Int condition rejects | S |
| while | Bool, bounded | parser/type checker/reference interpreter | non-Bool or budget exhaustion | S; full parity NV |
| counted for | init/Bool/update/body, scoped | parser/type checker/reference interpreter | invalid update/local escape rejects | S; full parity NV |
| break/continue | reject | not in accepted profile | statement must reject | U; Owner decision |
| String | reject executable values/types in M0 | lexer tokenizes strings; checker has partial String branch; v0.9 reference rejects unsupported nodes | String param/local/return/concat reject | U; Owner decision |
| Stable function ID | NFC name + ordered param Type IDs | v0.9 identity spec/test oracle | rename changes ID | P; Owner decision |
| Local alpha-renaming | semantic digest invariant if structure/types same | v0.6 excludes local spelling; v0.9 structural model | rename local only: digest stable | P |
| Declaration order | semantic identity invariant; MXBC order source order | permutation/identity fixtures | artifact local IDs may change | S |
| Modules/imports | reject | no module syntax | module declaration rejects | U |
| I/O/network/process | reject | no capability semantics | host effect rejects | U |
| Exceptions/concurrency | reject | outside profile | syntax rejects | U |
| Independent parser | required for F-006; not established | shared production lexer/parser/AST | malformed source parity absent | NV; blocker |
| Independent evaluator | AST tree walker exists; front-end shared | v0.9 report/parser audit | common parser risk remains | P |
| MXBC v2 | frozen unchanged | exact blob SHA verified | no format/opcode/section changes | S invariant |

## Conformance rule
A feature moves to S only after independent grammar/parser evidence, positive and negative fixtures, compiler/IR/MXBC/VM parity, boundary/resource tests, independent oracle comparison and exact-head CI evidence. One feature PASS is not whole-language conformance.
