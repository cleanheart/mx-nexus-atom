# P0-004 Diagnostic Span Mapping

## AST representation
AST nodes carry immutable SourceSpan:
- start_offset / end_offset: UTF-8 byte offsets, half-open range.
- line / column: one-based source coordinates.
- end_line / end_column: one-based end coordinate, exclusive.

The lexer indexes Unicode code points. The parser converts character positions to UTF-8 byte offsets using the exact source prefix, preserving correct byte positions for non-ASCII identifiers. LF, CRLF and CR are all handled as line separators in the span mapper and covered by tests.

## Semantic diagnostics
TypeCheckError carries message, category (scope/name/type/control-flow), and SourceSpan where available. The source compiler attaches the filename and original source, then exposes a formatted diagnostic.

Rendered format:
`filename:line:column — message [category]`
followed by the source line and a caret span.

## Verified examples
- `b_scope_escape_invalid.atom:6:12 — Unknown local 'secret' [scope]`
- `c_branch_isolation_invalid.atom:6:12 — Unknown local 'left' [scope]`
- `f_nested_escape_invalid.atom:8:12 — Unknown local 'nested' [scope]`

The exact coordinates are derived from the checked-in source files, not from the illustrative line in the mission request.
