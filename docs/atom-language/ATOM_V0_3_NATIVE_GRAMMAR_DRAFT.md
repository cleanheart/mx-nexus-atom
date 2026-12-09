# ATOM v0.3 Native Grammar Completion — Experimental Draft

**Status:** Prototype; not a language-standard freeze. The grammar is additive and uses the v0.2 AST, type checker, CFG compiler, MXBC v2 encoder/verifier and MXBC v2 runtime.

## Shared surface grammar

All three languages use newline-delimited statements and four-space indentation. A block header ends with a colon. Tabs and indentation widths other than multiples of four are rejected. The prototype currently requires explicit type annotations and a final return on every function path.

## English reference

```atom
fn main() -> Int:
    const answer: Int = 20 + 22
    if answer == 42:
        return answer
    else:
        return 0
```

## Bengali draft

```atom
কাজ main() -> পূর্ণসংখ্যা:
    ধ্রুব answer: পূর্ণসংখ্যা = ২০ + ২২
    যদি answer == ৪২:
        ফেরত answer
    নাহলে:
        ফেরত ০
```

## Arabic draft

```atom
دالة main() -> عدد_صحيح:
    ثابت answer: عدد_صحيح = ٢٠ + ٢٢
    إذا answer == ٤٢:
        أرجع answer
    وإلا:
        أرجع ٠
```

## Experimental vocabulary

| Meaning | English | Bengali | Arabic |
|---|---|---|---|
| Function | fn | কাজ | دالة |
| Mutable local | let | ধরি | متغير |
| Immutable local | const | ধ্রুব | ثابت |
| Return | return | ফেরত | أرجع |
| If | if | যদি | إذا |
| Else | else | নাহলে | وإلا |
| While | while | যতক্ষণ | طالما |
| Int | Int | পূর্ণসংখ্যা | عدد_صحيح |
| Bool | Bool | বুলিয়ান | منطقي |
| true / false | true / false | সত্য / মিথ্যা | صحيح / خطأ |

## Expression grammar (draft)

- Comparison: `== != < <= > >=`
- Additive: `+ -`
- Multiplicative: `* / %`
- Unary: `+ -`
- Parenthesized expressions and function calls.
- Comparison binds less tightly than additive; additive binds less tightly than multiplicative; unary binds most tightly. Binary operators are left-associative, matching the audited v0.2 Pratt parser.

## Semantic and compatibility boundary

- All languages lower to existing immutable v0.2 AST node types.
- The existing type checker and structured CFG compiler are reused.
- The verified CFG is encoded as MXBC v2 and executed by the existing bounded MXBC v2 runtime.
- `const`/localized equivalents lower to the existing `Let` AST node, with an additional v0.3 source-level immutability check before type checking and compilation.
- Arabic comma and decimal digits are normalized in code outside strings/comments. The v0.2 lexer/parser/compiler and bytecode contracts are not edited.
- Source mapping records generated line to original line. Exact generated-to-original column mapping and RTL-aware editor rendering remain incomplete.
- The current core requires typed declarations; type inference is not implemented.
- Scope shadowing is not allowed by the current type checker. Separate sibling branch scopes are tested; same-name nested shadowing remains a future semantic-core change.
- Parser recovery is fail-fast. Multi-diagnostic recovery remains future work.
- Arabic token order remains logical source order. The UI must not reverse token storage for RTL rendering.

This document is an experimental grammar proposal, not a contract freeze.
