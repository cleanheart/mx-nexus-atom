# ATOM Four-Language Front-End Architecture — Draft v0.1

Status: architecture proposal, Mirror only. No complete Bangla, English, Arabic, or Mixed grammar is implemented.

## 1. Non-negotiable semantic invariant

All supported surface languages must lower into one canonical ATOM Core AST and one typed IR. A surface language may change spelling, word order, punctuation conventions, or syntactic sugar only where its grammar explicitly defines the mapping. It must not create a second type system, runtime, bytecode meaning, or native ABI.

Bangla source, English source, Arabic source, and mixed source that express the same program must produce equivalent canonical typed IR and identical observable behavior under the language's defined equivalence rules.

## 2. Architecture

Source text
  -> Unicode validation and source map
  -> language-mode identification (explicit mode first; no guesswork)
  -> language-specific lexer/parser adapter
  -> canonical AST
  -> shared name resolution and type checking
  -> canonical typed IR
  -> MXBC / Runtime / Native Backend

Adapters are syntax front-ends only. Shared semantic analysis is the authority.

## 3. Four modes

- Bangla: Bengali script keywords and documented grammar; localized identifiers and diagnostics.
- English: English keywords and documented grammar.
- Arabic: Arabic script keywords and documented grammar; RTL display must not reverse semantic token order.
- Mixed: explicitly documented token-level mixing rules. Mixing must not permit ambiguous keyword shadowing or change operator precedence.

The initial design should allow a program to declare its mode explicitly. Automatic mode detection may be a convenience later, but must never silently reinterpret ambiguous source.

## 4. Unicode and security

- Require NFC normalization at the source boundary; preserve original source bytes and a mapping for diagnostics.
- Define a policy for Arabic combining marks, Bengali vowel signs, ZWJ/ZWNJ, bidi controls, and presentation forms; do not blanket-accept invisible controls.
- Reject bidi override/isolate controls in executable source unless a narrowly scoped, reviewed display-only rule is adopted.
- Detect mixed-script confusables for identifiers and reserved words.
- Normalize identifiers consistently, but do not collapse distinct letters or scripts merely because they look alike.
- Token positions must use a documented coordinate model (UTF-8 byte offsets plus Unicode scalar line/column mapping).
- Directionality is a presentation concern; parser token order follows source order.

## 5. Equivalence conformance corpus

For each semantic example, maintain four source fixtures: Bangla, English, Arabic, and Mixed. Each fixture must:
1. Parse without diagnostics.
2. Produce the expected canonical AST.
3. Produce the same typed IR digest as its equivalent fixtures.
4. Compile to equivalent bytecode behavior.
5. Match VM result, trace semantics, and error class.
6. Reject intentionally ambiguous or malformed variants.

Test arithmetic, function calls, scope, types, booleans, control flow, recursion, errors, and resource limits as those features are introduced.

## 6. Implementation sequence

1. Freeze canonical AST node meanings and source-span contract.
2. Finish the shared English/internal grammar and type checker as a reference adapter.
3. Add Bangla adapter and paired equivalence fixtures.
4. Add Arabic adapter, RTL tooling, and Unicode security corpus.
5. Define Mixed mode after the first three adapters reveal actual ambiguity cases.
6. Run differential/property-based tests across all four adapters.
7. Only then declare the four-language feature complete.

## 7. Current status

The current v0.2 front-end accepts Unicode identifiers after NFC validation, but uses one experimental keyword/syntax set. It is not a four-language compiler. No complete localized grammar, mode declaration, adapter, or equivalence corpus exists yet.
