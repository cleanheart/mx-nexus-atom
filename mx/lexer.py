"""MX v0.1 token scanner; offsets refer to original Unicode code points."""
from dataclasses import dataclass
import re
import unicodedata

KEYWORDS = frozenset("جذر مدخل صيغة شرط نتيجة تحقيق حكم موقوف مقبول مردود".split())
TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_]*|[0-9]+|[\u0600-\u06ff]+|==|[:<>%]")
class LexError(ValueError): pass

@dataclass(frozen=True)
class Token:
    kind: str
    text: str
    start: int
    end: int
    line: int
    column: int

def lex(source: str) -> tuple[Token, ...]:
    if not isinstance(source, str) or not 1 <= len(source) <= 4096:
        raise LexError("Source must contain 1–4096 characters")
    if unicodedata.normalize("NFC", source) != source:
        raise LexError("Source must use NFC")
    for i, ch in enumerate(source):
        if ch in " \t\n" or (ch == "\r" and source[i:i+2] == "\r\n"):
            continue
        if unicodedata.category(ch)[0] in "CZ":
            raise LexError(f"Forbidden character at offset {i}")
    out = []
    i = 0
    line = column = 1
    at_start = True
    while i < len(source):
        ch = source[i]
        if ch in " \t":
            i += 1
            column += 1
            continue
        if ch in "\r\n":
            end = i + (2 if ch == "\r" else 1)
            out.append(Token("NEWLINE", source[i:end], i, end, line, column))
            i = end
            line += 1
            column = 1
            at_start = True
            continue
        if ch == "#" and at_start:
            while i < len(source) and source[i] not in "\r\n":
                i += 1
                column += 1
            continue
        match = TOKEN.match(source, i)
        if not match:
            raise LexError(f"Unexpected character at offset {i}")
        value = match.group()
        if value in KEYWORDS:
            kind = "KEYWORD"
        elif value[0].isascii() and value[0].isalpha():
            kind = "IDENT"
        elif value[0] in "0123456789":
            kind = "INT"
        elif value in (":", "<", ">", "%", "=="):
            kind = "SYMBOL"
        else:
            raise LexError(f"Unknown keyword at offset {i}")
        end = match.end()
        out.append(Token(kind, value, i, end, line, column))
        column += end - i
        i = end
        at_start = False
    out.append(Token("EOF", "", i, i, line, column))
    return tuple(out)
