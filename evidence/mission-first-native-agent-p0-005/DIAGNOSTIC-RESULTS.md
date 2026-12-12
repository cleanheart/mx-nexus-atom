# P0-005 Diagnostic Results

Structured diagnostics are unified for lexical, syntax, and semantic errors. The common diagnostic object includes category, SourceSpan (UTF-8 byte offsets and one-based code-point line/column), filename formatting, source fragment, and caret.

The first exact-SHA run passed negative tests for invalid token (lexical), malformed syntax (syntax), missing closing brace (zero-width EOF span), and semantic scope error (scope category). The final test revision adds explicit Unicode byte-offset and LF/CRLF/CR parser diagnostic regression tests; these await final exact-SHA CI.

Existing P0-004 AST source-span tests, including UTF-8 offsets and LF/CRLF/CR handling, passed in the 398-test full repository run.
