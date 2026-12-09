"""Experimental ATOM v0.2 Unicode-aware lexer with source locations.

This front-end is additive: legacy v0.1 lexing remains unchanged.
"""
from dataclasses import dataclass
import unicodedata
from .diagnostics_v2 import DiagnosticError


class LexError(DiagnosticError):
    def __init__(self, message, source="", start=0, end=None):
        super().__init__(message, category="lexical", source=source, start=start, end=end)


@dataclass(frozen=True)
class Token:
    kind: str
    text: str
    start: int
    end: int
    line: int
    column: int


_TWO = {"->", "==", "!=", "<=", ">="}
_ONE = set("+-*/%=():,{};<>،")


def _ident_start(ch: str) -> bool:
    return ch == "_" or unicodedata.category(ch).startswith("L")


def _ident_continue(ch: str) -> bool:
    category = unicodedata.category(ch)
    return ch == "_" or category.startswith(("L", "M", "N"))


def lex_v2(source: str) -> tuple[Token, ...]:
    if type(source) is not str or not 1 <= len(source) <= 65536:
        raise LexError("Source must contain 1–65536 Unicode characters", source if type(source) is str else "", 0, 0)
    if unicodedata.normalize("NFC", source) != source:
        raise LexError("Source must use NFC", source, 0, len(source))
    for offset, ch in enumerate(source):
        category = unicodedata.category(ch)
        if category[0] in "CZ" and ch not in " \t\n\r":
            raise LexError(f"Forbidden Unicode character at offset {offset}", source, offset, offset + 1)

    tokens = []
    i = 0
    line = column = 1
    while i < len(source):
        ch = source[i]
        if ch in " \t":
            i += 1
            column += 1
            continue
        if ch in "\r\n":
            end = i + 2 if source.startswith("\r\n", i) else i + 1
            tokens.append(Token("NEWLINE", source[i:end], i, end, line, column))
            i = end
            line += 1
            column = 1
            continue
        if ch == "#":
            while i < len(source) and source[i] not in "\r\n":
                i += 1
                column += 1
            continue
        start, start_line, start_column = i, line, column
        pair = source[i:i + 2]
        if pair in _TWO:
            i += 2
            column += 2
            tokens.append(Token("SYMBOL", pair, start, i, start_line, start_column))
            continue
        if ch in _ONE:
            i += 1
            column += 1
            tokens.append(Token("SYMBOL", ch, start, i, start_line, start_column))
            continue
        if ch == '"':
            i += 1
            value = []
            escapes = {'"': '"', '\\': '\\', 'n': '\n', 'r': '\r', 't': '\t'}
            closed = False
            while i < len(source):
                current = source[i]
                if current == '"':
                    i += 1
                    closed = True
                    break
                if current in "\r\n" or ord(current) < 0x20:
                    raise LexError("Raw control character in string literal", source, start, i + 1)
                if current == '\\':
                    if i + 1 >= len(source) or source[i + 1] not in escapes:
                        raise LexError("Invalid string escape", source, i, min(i + 2, len(source)))
                    value.append(escapes[source[i + 1]])
                    i += 2
                    continue
                value.append(current)
                i += 1
            if not closed:
                raise LexError("Unterminated string literal", source, start, len(source))
            decoded = "".join(value)
            if len(decoded.encode("utf-8")) > 65536:
                raise LexError("String literal exceeds 65536 UTF-8 bytes", source, start, i)
            column += i - start
            tokens.append(Token("STRING", decoded, start, i, start_line, start_column))
            continue
        if ch.isdecimal():
            i += 1
            while i < len(source) and source[i].isdecimal():
                i += 1
            value = "".join(str(unicodedata.decimal(digit)) for digit in source[start:i])
            column += i - start
            tokens.append(Token("INT", value, start, i, start_line, start_column))
            continue
        if _ident_start(ch):
            i += 1
            while i < len(source) and _ident_continue(source[i]):
                i += 1
            value = source[start:i]
            column += i - start
            tokens.append(Token("IDENT", value, start, i, start_line, start_column))
            continue
        raise LexError(f"Unexpected character {ch!r} at line {line}, column {column}", source, i, i + 1)
    tokens.append(Token("EOF", "", len(source), len(source), line, column))
    return tuple(tokens)
