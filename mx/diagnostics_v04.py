"""Deterministic, deduplicating diagnostic collection for ATOM v0.4."""
from __future__ import annotations

from dataclasses import dataclass
from .source_map_v04 import SourceMapV04, SourceLocationV04


@dataclass(frozen=True)
class DiagnosticV04:
    code: str
    category: str
    message: str
    location: SourceLocationV04 | None = None
    severity: str = "error"
    symbol: str | None = None
    phase: str = "semantic"


class DiagnosticBagV04:
    """Collect independent diagnostics and suppress known cascades.

    A binding marked invalid after its primary declaration error suppresses
    follow-on unresolved-name errors for that binding. Other diagnostics remain.
    """

    def __init__(self, source_map: SourceMapV04 | None = None):
        self.source_map = source_map
        self._items = {}
        self._invalid_symbols = set()

    def mark_invalid_symbol(self, name: str):
        self._invalid_symbols.add(name)

    def add(self, code: str, category: str, message: str, *,
            transformed_span=None, location=None, severity="error",
            symbol=None, cascade=False, phase="semantic"):
        if cascade and symbol in self._invalid_symbols:
            return None
        if location is None and transformed_span is not None:
            if self.source_map is None:
                raise ValueError("a source map is required for transformed spans")
            location = self.source_map.map_span(*transformed_span)
        item = DiagnosticV04(code, category, message, location, severity, symbol, phase)
        loc_key = None if location is None else (
            location.start_utf8, location.end_utf8
        )
        key = (code, category, message, loc_key, severity, symbol, phase)
        self._items.setdefault(key, item)
        return self._items[key]

    def extend(self, diagnostics):
        for diagnostic in diagnostics:
            self.add(diagnostic.code, diagnostic.category, diagnostic.message,
                     location=diagnostic.location, severity=diagnostic.severity,
                     symbol=diagnostic.symbol, phase=diagnostic.phase)

    @property
    def diagnostics(self):
        def ordering(item):
            if item.location is None:
                position = (2**63 - 1, 2**63 - 1)
            else:
                position = (item.location.start_utf8, item.location.end_utf8)
            return position + (item.code, item.category, item.message, item.severity)
        return tuple(sorted(self._items.values(), key=ordering))

    @property
    def has_errors(self):
        return any(item.severity == "error" for item in self._items.values())

    def as_dicts(self):
        return tuple({
            "code": item.code,
            "category": item.category,
            "message": item.message,
            "severity": item.severity,
            "phase": item.phase,
            "location": None if item.location is None else {
                "line": item.location.line,
                "character_column": item.location.character_column,
                "byte_column": item.location.byte_column,
                "start_char": item.location.start_char,
                "end_char": item.location.end_char,
                "start_utf8": item.location.start_utf8,
                "end_utf8": item.location.end_utf8,
            },
        } for item in self.diagnostics)
