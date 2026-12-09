# ATOM v0.3 — Multilingual Grammar & Semantic Core (Draft)

**Status:** Experimental vertical slice; not a language-standard freeze.

## Audited v0.2 grammar

The existing parser is recursive-descent for declarations/statements and Pratt-style for expressions. It accepts:
- `fn name(params: Type) -> Type { ... }`
- `let name: Type = expression`, assignments, and `return expression`
- `if (condition) { ... } else { ... }`, `while`, and C-style `for`
- calls, names, literals, unary +/- and binary comparison/arithmetic operators
- NEWLINE and semicolon separators, but separators are consumed when present and not mandatory between adjacent simple statements
- precedence: comparisons (1), addition/subtraction (2), multiplication/division/modulo (3), unary (4); binary operators are left-associative
- function return on every path; typed parameters and local declarations

The indentation/colon examples in the mission prompt are not accepted by the current parser. This prototype retains the braced grammar rather than inventing an untested indentation grammar. The existing parser has no immutable constant declaration.

## Frontend lexicons

| Meaning | English | Bengali prototype | Arabic prototype |
|---|---|---|---|
| Function | fn | কাজ | دالة |
| Local declaration | let | ধরি | متغير |
| Return | return | ফেরত | أرجع |
| Int | Int | পূর্ণসংখ্যা | عدد_صحيح |
| If / else | if / else | যদি / নাহলে | إذا / وإلا |
| While / for | while / for | যতক্ষণ / প্রতিবার | طالما / لكل |
| True / false | true / false | সত্য / মিথ্যা | صحيح / خطأ |

The lexicons are experimental vocabulary, not a frozen linguistic standard. Arabic token order remains logical source order; no RTL reversal is applied.

## Unicode and source mapping

- NFC source validation remains in the existing lexer.
- Identifier start: underscore or Unicode Letter; continuation: Letter/Mark/Number.
- Bidi control/format characters remain rejected.
- Decimal digits and Arabic comma are normalized one code point at a time in the v0.3 adapter; v0.2 lexer source is unchanged, and parser spans are calculated against the original source.
- Arabic comma U+060C is accepted as a parameter/argument separator by the v0.3 adapter.
- AST source spans are computed against the original source; identifier spelling is retained.

## Canonical semantic representation

The prototype alpha-normalizes function, parameter, and local declaration names by declaration order, removes source spans, and preserves operators, literals, types, parameter positions, calls, and statement structure. SHA-256 of canonical JSON is a comparison aid, not independent proof of semantic correctness.

## Explicit limits

- No indentation-sensitive syntax or `const` immutability in this slice.
- No print builtin/opcode; the verified result is the reference VM's returned value 42.
- No mixed-language mode.
- Diagnostics remain fail-fast; multi-error recovery is not implemented.
- Reserved-word collision/confusable analysis and RTL editor diagnostic rendering need later tests.
