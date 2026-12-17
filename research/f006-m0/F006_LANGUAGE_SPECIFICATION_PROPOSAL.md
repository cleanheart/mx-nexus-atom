# F-006 Language Specification Proposal

Specification: MX-ATOM-LANG-F006, proposed version 0.9-M0
Status: OWNER REVIEW REQUIRED — NOT FROZEN
Baseline: mission/atom-v0-9-adversarial-graph-invariants-001 @ 460425f47aa12450b7ba7a7dd9260e55ff5b26b2
Compatibility: frozen MXBC v2.0 contract unchanged.

## Purpose and conformance
This proposal defines the experimental ATOM v0.9 Int/Bool source subset for F-006. It is not a claim that every rule is implemented. A feature is supported only when lexical, parse, static-semantic, IR/CFG, MXBC, VM, negative, boundary, resource and independent-oracle checks exist. F-006 reference execution must not import/call production lexer/parser, type checker, CFG lowerer, bytecode codec, verifier, identity helper or VM to calculate expected semantics. Current reference execution shares production front-end and AST classes; parser independence is a blocker.

Positive: a typed Int function returning a+b is in the proposed core.
Negative: silently compiling an unknown statement as a no-op is forbidden.

## Version/profile
ATOM-LANG 0.9-M0 is the proposed experimental language profile. MXBC v2.0 remains frozen and is not amended. Compiler provenance declares language profile and Unicode database version. Unknown syntax, type, opcode, encoding or feature is rejected. v0.1 SUM_EVEN and MXBC v1 remain isolated.

Positive: compiler declares 0.9-M0 and rejects unsupported constructs.
Negative: silently falling back to a permissive parser is non-conforming.

## Lexical and Unicode rules
LEX-001 — Source encoding and normalization. Source is UTF-8 Unicode scalar text, already NFC; reject non-NFC rather than rewriting bytes. Preserve original bytes for hashing/provenance. LF and CRLF are accepted; CRLF is one logical newline. Reject NUL, surrogates, bidi formatting controls and disallowed control/format characters. Join-control allowlist is unresolved.
Positive: NFC café is accepted if otherwise valid.
Negative: decomposed non-NFC spelling is rejected, not normalized silently.

LEX-002 — Identifiers. Start with underscore or Unicode General Category Letter (L); continue with underscore or Letter, Mark or Number (L/M/N). Case-sensitive; NFC required. Original spelling/source span are provenance. Mixed-script confusables remain distinct code-point sequences.
Positive: Bengali identifier beginning with a letter and containing vowel marks.
Negative: leading combining mark or bidi override is rejected.

LEX-003 — Keywords/numerals. Canonical keywords: fn, let, return, if, else, while, for, true, false. Bengali/Arabic spellings only through explicit versioned aliases mapping one-to-one to canonical token kinds. Natural-language paraphrase is never syntax. M0 numeral proposal is ASCII decimal digits only; localized digits unresolved.
Positive: registered Bengali alias for return maps to canonical RETURN token.
Negative: unregistered Arabic synonym or Arabic-Indic numeral is rejected, not guessed.

## Expressions and operators
EXPR-001 — Precedence/associativity. Low to high: comparisons (== != < <= > >=); addition/subtraction (+ -); multiplication/division/remainder (* / %); unary (+ -). All binary operators are left-associative; unary binds more tightly. Chained comparisons parse left-associatively and are rejected by typing if second comparison receives Bool where Int is required. No precedence for unlisted operators.
Positive: 20-6-2 means (20-6)-2; 2+3*4 means 2+(3*4).
Negative: true+1 is type error; a&&b is unsupported.

EXPR-002 — Operator typing. Unary arithmetic and + - * / % require Int and return Int. Ordering requires Int and returns Bool. Equality requires same supported type (Int/Int or Bool/Bool) and returns Bool. Bool is never Int; no implicit conversion. String concatenation excluded pending Owner decision.
Positive: (5<8)==true is valid Bool equality.
Negative: 1==false, 1+true and "a"+"b" reject in M0.

EXPR-003 — Integer domain. Proposed Int is signed two's-complement i64: MIN=-9223372036854775808, MAX=9223372036854775807. Every Int-producing operation is checked. Overflow/underflow trap; wrap, saturation, arbitrary-precision promotion and silent truncation forbidden. MIN literal spelling unresolved because positive magnitude is outside Int before unary negation; Owner chooses special unary-minus literal handling or explicit MIN constant form.
Positive: MAX-1 evaluates to 9223372036854775806.
Negative: MAX+1 traps INTEGER_OVERFLOW; below MIN traps INTEGER_UNDERFLOW.

EXPR-004 — Division/remainder. Division truncates toward zero. Zero divisor traps DIVISION_BY_ZERO. MIN/-1 traps signed overflow. Remainder is a-trunc_div(a,b)*b; for nonzero b its sign follows dividend or is zero. MIN%-1 behavior needs Owner decision and parity test.
Positive: -7/3 == -2 and -7%3 == -1.
Negative: dynamic divisor evaluating to zero traps at runtime.

## Static semantics, scope and flow
TYPE-001 — Types/signatures. M0 executable types exactly Int and Bool. Functions declare parameter/result types. Calls require exact arity and positional type equality. No casts, overloads, generics or user-defined types.
Positive: inc(4) for fn inc(x:Int)->Int.
Negative: inc(true), missing/extra args and unknown types are compile errors.

SCOPE-001 — Lexical scope. Parameters visible throughout function. Each block creates child scope. Branch/loop declarations do not escape. For initializer binding visible in condition/update/body, not after loop. Shadowing a visible ancestor is rejected. Assignment resolves an existing binding and preserves type.
Positive: local declared inside an if arm is usable later in that arm.
Negative: use after if, unknown assignment target or ancestor redeclaration is compile error.

FLOW-001 — Branches/returns. If condition is Bool; M0 requires explicit then/else blocks. Branch scopes independent. Every reachable function path returns declared result type. Statements after definite return are rejected; no implicit fallthrough.
Positive: both branches returning Int satisfy definite return.
Negative: missing else, Int condition or reachable path without return rejects.

FLOW-002 — Loops. Experimental v0.9 supports while and counted for. Conditions Bool. For has one initializer (declaration or assignment), Bool condition, one assignment update and scoped body. Loop is not assumed to execute and cannot alone prove return. Resource exhaustion traps deterministically.
Positive: bounded counter loop sums 0 through 3.
Negative: Int condition, invalid update target or loop-local use after loop rejects.

FLOW-003 — Break/continue. break and continue are outside M0 and must be rejected, not ignored. Later inclusion requires explicit CFG targets, nesting, scope-unwind and verifier rules.
Positive: loop controlled by condition/update only.
Negative: break; or continue; inside loop rejects.

## Calls, recursion and identity
CALL-001 — Calls. Arguments evaluate left-to-right; exact signature checked; return transfers one declared result. No host/dynamic call, closure, function pointer or implicit entry point.
Positive: sum2(2,3) invokes declared function.
Negative: undeclared target or Bool for Int parameter rejects.

CALL-002 — Recursion/resources. Direct and mutual recursion allowed in experimental v0.9 subject to deterministic call-depth and total-step budgets. Exceeding a budget traps with stable resource category. Exact budgets are profile parameters unless Owner makes them normative constants.
Positive: terminating mutual recursion within budget.
Negative: recursion beyond budget traps, never hangs.

ID-001 — Stable function identity. Existing v0.9 schema uses NFC qualified function name plus ordered parameter Type IDs and versioned module ID. Return type is ABI metadata, not identity key. Body, declaration ordinal, source offset and local names excluded. Function rename changes identity. Preserve schema for compatibility, pending Owner approval.
Positive: declaration permutation preserves each stable function ID.
Negative: renaming function with same signature changes ID under schema v1.

ID-002 — Ordering/alpha-normalization. Semantic serialization sorts functions by Stable Function Identity and uses structural binding/scope ordinals; excludes source spans/local spelling. Call occurrence order within function remains source evaluation order. MXBC v2 Function Record order and numeric IDs remain source declaration order. Semantic canonical order and artifact serialization order are distinct.
Positive: declaration permutation preserves canonical semantic digest while artifact ordinals follow source order.
Negative: sorting MXBC records by stable ID violates frozen v2 contract.

## Compile errors versus runtime traps
Compile-time rejection: malformed UTF-8/Unicode policy, non-NFC, lexical/syntax errors, unsupported syntax/types, unknown names/functions, duplicates, arity/type mismatch, invalid flow/definite return, statically invalid operands and unsupported String/break/continue.
Runtime traps: checked overflow/underflow, division by zero, dynamic resource-budget exhaustion and dynamic invalid state not statically decidable. Traps have stable categories and must match reference/VM. Statically decidable errors must not be deferred into runtime traps.
Positive: x/y with dynamic y compiles when typed; y=0 traps.
Negative: 1/true rejects before artifact creation.

## Explicit exclusions
No executable String, collections, modules/imports, exceptions, I/O, filesystem/network/process access, concurrency, closures, generics, overloads, user-defined operators, floating point, arbitrary-precision Int, break/continue or natural-language parsing.
Positive: pure Int/Bool function with supported control flow.
Negative: file/network operation is outside language and rejected.

## Owner decisions required
1. Exact Bengali/Arabic keyword aliases.
2. Bengali/Arabic-Indic numerals and mixed-script numeral policy.
3. INT64_MIN literal spelling.
4. MIN%-1 returns zero or traps.
5. Function rename identity versus explicit stable logical function IDs for multilingual equivalence.
6. String unsupported boundary versus future literal-only profile.
7. Keep break/continue unsupported in M0?
8. Normative resource budgets versus profile limits.
9. Unicode join-control allowlist and confusable policy.

No freeze until Owner decisions are recorded.
