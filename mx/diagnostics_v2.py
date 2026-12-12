"""Shared source diagnostics for the ATOM v0.2 front end."""
from .ast_v2 import SourceSpan


def _line_column(source, offset):
    prefix = source[:offset]
    line = 1
    column = 1
    i = 0
    while i < len(prefix):
        if prefix.startswith("\r\n", i):
            line += 1
            column = 1
            i += 2
        elif prefix[i] in "\r\n":
            line += 1
            column = 1
            i += 1
        else:
            column += 1
            i += 1
    return line, column


class DiagnosticError(ValueError):
    def __init__(self, message, *, category, source="", start=0, end=None):
        super().__init__(message)
        self.message = message
        self.category = category
        self.source = source if type(source) is str else ""
        start = max(0, min(start, len(self.source)))
        end = start if end is None else max(start, min(end, len(self.source)))
        line, column = _line_column(self.source, start)
        end_line, end_column = _line_column(self.source, end)
        self.span = SourceSpan(
            len(self.source[:start].encode("utf-8")),
            len(self.source[:end].encode("utf-8")),
            line, column, end_line, end_column,
        )

    def format_diagnostic(self, source=None, filename="<source>"):
        source = self.source if source is None else source
        lines = source.splitlines()
        span = self.span
        fragment = lines[span.line - 1] if 0 < span.line <= len(lines) else ""
        width = max(1, span.end_column - span.column) if span.end_line == span.line else 1
        return (f"{filename}:{span.line}:{span.column} — {self.message} [{self.category}]\n"
                f"{fragment}\n{' ' * (span.column - 1)}{'^' * width}")
