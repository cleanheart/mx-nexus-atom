# P0-005 Diagnostic Results

Structured diagnostics are unified for lexical, syntax, and semantic errors. The common diagnostic object includes category, SourceSpan (UTF-8 byte offsets and one-based code-point line/column), filename formatting, source fragment, and caret.

P0-005 CI passed negative tests for:
- Invalid token: lexical category and one-character span.
- Malformed syntax: syntax category and offending-token span.
- Missing closing brace: syntax category and zero-width EOF span.
- Semantic scope error: scope category and AST-derived span.

Regression coverage also verifies UTF-8 byte offsets after a multibyte identifier and parser diagnostic line mapping for LF, CRLF, and CR. Existing P0-004 source-span tests passed in the full suite.
