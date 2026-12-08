# P0-004 Diagnostic Span Mapping

## AST representation
AST nodes now optionally carry immutable SourceSpan:
- start_offset / end_offset: UTF-8 byte offsets, half-open range.
- line / column: one-based source coordinates.
- end_line / end_column: one-based end coordinate, exclusive.

The lexer indexes Unicode code points. The parser converts character positions to UTF-8 byte offsets using the exact source prefix, preserving correct byte positions for non-ASCII identifiers.

## Semantic diagnostics
TypeCheckError carries:
- message
- category (including scope, name, type, and control-flow)
- SourceSpan where available
- filename, original source, and formatted diagnostic when raised by compile_source_mxbc_v2.

Rendered format:
`filename:line:column — message [category]`
followed by the source line and a caret span.

## Verified example
The invalid source case B is rejected at line 6, column 12:
`case_b.atom:6:12 — Unknown local 'secret' [scope]`

The exact line is derived from the checked-in file, not copied from the illustrative line in the mission request.
