# Parser Independence Report

Repository: cleanheart/mx-nexus-atom  
Branch: mission/atom-v0-9-adversarial-graph-invariants-001  
Audited implementation SHA: `624d430805d10ba4cc18f47f33d915fd14f89fec`

## Verdict: PARTIAL — parser independence NOT established

### Source evidence

`mx/frontends_v03.py` imports:
- `lex_v2` from `mx.lexer_v2`
- `Parser` from `mx.parser_v2`

Its `parse_multilingual()` function prepares the source, instantiates the production `Parser`, rewrites keyword token text, then calls `parser.parse()`.

`mx/parser_v2.py` itself imports and calls production `lex_v2`. It constructs the shared node classes from `mx/ast_v2.py`.

`mx/reference_interpreter_v09.py` imports `parse_multilingual` and the shared AST classes. Thus both the production compiler and reference interpreter share the same lexer, parser implementation, and AST node definitions.

### Risks

A defect in tokenization, precedence/associativity, grammar recognition, keyword normalization, or AST construction can affect both execution paths identically. The Reference Interpreter's independent evaluator does not remove this parser common-mode risk.

### What was verified

- Source imports and call path were inspected directly at the audited branch.
- The parser is recursive-descent for declarations/statements and Pratt-style for expressions.
- Expression precedence is encoded in `Parser._PRECEDENCE`; the Pratt loop recurses with `precedence + 1`, giving left associativity for equal-precedence binary operators.
- Existing full repository tests passed on the audited SHA, but this is not evidence of an independent parser.
- The AST dataclasses are immutable and shared by both paths.

### Not implemented / not verified

- No independent reference lexer/parser was added.
- No separately implemented grammar-based AST validator was added.
- No AST equivalence comparison between two independent parsers was executed.
- No dedicated malformed-source differential parser campaign was proven.
- Parser ambiguity, nested constructs, tuple/list AST parsing parity, and source-to-AST semantic equivalence remain unverified independently.

### Required closure

Implement a separately authored reference lexer/parser from the documented grammar (without importing `lex_v2`, `Parser`, or production AST construction helpers), or provide a genuinely independent grammar validator. Add differential AST shape tests for precedence, associativity, nested blocks, declaration order, malformed inputs, and Unicode/multilingual token handling. Run those tests on an exact current branch SHA.

Evidence references:
- `mx/frontends_v03.py` blob `0f6db67b571b662c0c901e138db20f6bc9162e67`
- `mx/lexer_v2.py` blob `6614915bf36d7d6ea5f70fc4a6884d443c395da4`
- `mx/parser_v2.py` blob `c2b413e06d5cddfeba881289c5b2d8c0bdc671e5`
- `mx/ast_v2.py` blob `8dead916eed634d22b61ff060387aea9698e2a7f`
- `mx/reference_interpreter_v09.py` blob `666165c6eb00b90b3d219771a8e1a44b84b58d53`

No parser code was changed in this evidence-closure pass.
