"""Opt-in sacred-vocabulary lexer/AST and additive v0.4 compiler pipeline.

Sacred names are recognized as typed metadata references, never as runtime
operations. Reference-only lines are attached to the wrapper AST and removed
from executable source before the existing verified CFG/MXBC backend runs.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import hashlib
import json
import unicodedata

from .sacred_vocabulary import load_registry, normalize_alias, validate_registry
from .native_grammar_v03 import parse_native, compile_native
from .semantic_core_v04 import analyze_native, SemanticCoreError
from .bytecode_v2 import encode_mxbc_v2
from .runtime_mxbc_v2 import run_mxbc_v2


@dataclass(frozen=True)
class SourceLocation:
    line: int
    column: int
    end_column: int
    start_utf8: int
    end_utf8: int


@dataclass(frozen=True)
class SacredVocabularyReference:
    stable_id: str
    keyword_identifier: str
    category: str
    spelling: str
    language: str
    location: SourceLocation


@dataclass(frozen=True)
class SacredToken:
    kind: str
    text: str
    stable_id: str
    category: str
    line: int
    column: int
    start_utf8: int
    end_utf8: int


@dataclass(frozen=True)
class NativeProgramV04:
    language: str
    executable_source: str
    canonical_program: object
    sacred_references: tuple[SacredVocabularyReference, ...]


@dataclass(frozen=True)
class PipelineResult:
    native_ast: NativeProgramV04
    semantic_result: object
    verified_cfg: object
    mxbc_v2: bytes


class NativeV04Error(ValueError):
    def __init__(self, code, message, *, location=None, expected=None, actual=None, hint=None):
        super().__init__(message)
        self.code = code
        self.location = location
        self.expected = expected
        self.actual = actual
        self.hint = hint


def validate_alias_collisions(registry=None):
    """Reject aliases that collide after NFC across languages or with native reserved words."""
    from .native_grammar_v03 import KEYWORDS
    registry = registry or load_registry()
    seen = {}
    reserved = {normalize_alias(word) for table in KEYWORDS.values() for word in table}
    errors = []
    for entry in registry.get("entries", []):
        for language in ("ar", "bn", "en"):
            for alias in entry.get("aliases", {}).get(language, []):
                key = normalize_alias(alias)
                previous = seen.get(key)
                if previous and previous[0] != entry.get("stable_id"):
                    errors.append(f"cross-language alias collision {alias!r}: {previous[0]} vs {entry.get('stable_id')}")
                else:
                    seen[key] = (entry.get("stable_id"), language)
                if key in reserved:
                    errors.append(f"alias {alias!r} collides with a reserved {language} keyword")
    return errors


def _alias_index(language):
    if language not in ("ar", "bn", "en"):
        raise NativeV04Error("V04-LANG-001", "language must be ar, bn, or en")
    index = {}
    for entry in load_registry()["entries"]:
        for alias in entry["aliases"].get(language, []):
            key = normalize_alias(alias)
            previous = index.get(key)
            if previous and previous["stable_id"] != entry["stable_id"]:
                raise NativeV04Error("V04-COLLISION-001", f"Ambiguous {language} alias {alias!r}")
            index[key] = entry
    return index


def _is_word(ch):
    return bool(ch) and (ch == "_" or unicodedata.category(ch)[0] in ("L", "M", "N"))


def lex_sacred_v04(source, language):
    """Classify all registered aliases outside strings/comments, preserving UTF-8 spans."""
    if not isinstance(source, str):
        raise NativeV04Error("V04-SOURCE-001", "source must be text")
    if unicodedata.normalize("NFC", source) != source:
        raise NativeV04Error("V04-UNICODE-001", "source must be NFC-normalized")
    if any(unicodedata.bidirectional(ch) in ("RLO", "LRO", "RLE", "LRE", "PDF", "RLI", "LRI", "FSI", "PDI") for ch in source):
        raise NativeV04Error("V04-UNICODE-002", "bidirectional control characters are forbidden")
    index = _alias_index(language)
    aliases = sorted(index, key=len, reverse=True)
    tokens = []
    line = column = 1
    byte_offsets = [0]
    for ch in source:
        byte_offsets.append(byte_offsets[-1] + len(ch.encode("utf-8")))
    i = 0
    in_string = False
    escaped = False
    in_comment = False
    while i < len(source):
        ch = source[i]
        if ch in "\r\n":
            if ch == "\r" and i + 1 < len(source) and source[i + 1] == "\n":
                i += 1
            line += 1
            column = 1
            in_comment = False
            i += 1
            continue
        if in_comment:
            i += 1
            column += len(ch.encode("utf-8"))
            continue
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            column += len(ch.encode("utf-8"))
            continue
        if ch == "#":
            in_comment = True
            i += 1
            column += len(ch.encode("utf-8"))
            continue
        if ch == '"':
            in_string = True
            i += 1
            column += len(ch.encode("utf-8"))
            continue
        matched = None
        for alias in aliases:
            end = i + len(alias)
            if source.startswith(alias, i):
                before = source[i - 1] if i else ""
                after = source[end] if end < len(source) else ""
                if not _is_word(before) and not _is_word(after):
                    matched = (alias, end, index[alias])
                    break
        if matched:
            alias, end, entry = matched
            tokens.append(SacredToken("SACRED_KEYWORD", alias, entry["stable_id"],
                                      entry["category"], line, column,
                                      byte_offsets[i], byte_offsets[end]))
            column += len(alias.encode("utf-8"))
            i = end
            continue
        i += 1
        column += len(ch.encode("utf-8"))
    return tuple(tokens)


def parse_native_v04(source, language="en"):
    """Parse ordinary syntax and attach standalone sacred aliases as AST references."""
    errors = validate_registry() + validate_alias_collisions()
    if errors:
        raise NativeV04Error("V04-REGISTRY-001", "; ".join(errors))
    tokens = lex_sacred_v04(source, language)
    lines = source.splitlines(keepends=True)
    refs = []
    token_by_line = {}
    for token in tokens:
        token_by_line.setdefault(token.line, []).append(token)
    byte_line_start = 0
    cleaned = []
    for line_no, raw in enumerate(lines, 1):
        visible = raw.rstrip("\r\n")
        line_tokens = token_by_line.get(line_no, [])
        if line_tokens:
            # A vocabulary reference is a first-class statement only when the
            # entire non-comment line is exactly one registered alias.
            stripped = visible.strip()
            if len(line_tokens) != 1 or stripped != line_tokens[0].text:
                token = line_tokens[0]
                raise NativeV04Error(
                    "V04-SACRED-POSITION-001",
                    "Sacred vocabulary references must occupy a standalone statement line",
                    location=SourceLocation(line_no, token.column,
                                            token.column + len(token.text.encode("utf-8")),
                                            token.start_utf8, token.end_utf8),
                    hint="Move the sacred alias to its own line; it has no implicit runtime effect.",
                )
            token = line_tokens[0]
            entry = next(e for e in load_registry()["entries"] if e["stable_id"] == token.stable_id)
            refs.append(SacredVocabularyReference(
                token.stable_id, entry["atom_keyword_identifier"], token.category,
                token.text, language,
                SourceLocation(line_no, token.column, token.column + len(token.text),
                               token.start_utf8, token.end_utf8),
            ))
            newline = "\r\n" if raw.endswith("\r\n") else ("\n" if raw.endswith("\n") else "")
            indent = visible[:len(visible) - len(visible.lstrip())]
            cleaned.append(indent + "# ATOM sacred reference metadata" + newline)
        else:
            cleaned.append(raw)
        byte_line_start += len(raw.encode("utf-8"))
    executable_source = "".join(cleaned)
    if not executable_source.strip():
        raise NativeV04Error("V04-PARSE-001", "program requires executable declarations; vocabulary references alone are metadata")
    try:
        canonical, _ = parse_native(executable_source, language)
    except Exception as exc:
        raise NativeV04Error("V04-PARSE-002", str(exc)) from exc
    return NativeProgramV04(language, executable_source, canonical, tuple(refs))


def compile_native_v04(source, language="en", entry=None):
    """Run frontend -> canonical AST -> semantic core -> verified CFG -> MXBC v2."""
    native_ast = parse_native_v04(source, language)
    try:
        semantic = analyze_native(native_ast.executable_source, language)
        semantic_ir = dict(semantic.semantic_ir)
        semantic_ir["sacred_vocabulary_references"] = [
            {
                "kind": "SacredVocabularyReference",
                "stable_id": ref.stable_id,
                "keyword_identifier": ref.keyword_identifier,
                "category": ref.category,
                "source_location": {
                    "line": ref.location.line,
                    "utf8_column": ref.location.column,
                    "start_utf8": ref.location.start_utf8,
                    "end_utf8": ref.location.end_utf8,
                },
            }
            for ref in native_ast.sacred_references
        ]
        encoded = json.dumps(semantic_ir, ensure_ascii=False, sort_keys=True,
                             separators=(",", ":")).encode("utf-8")
        semantic = replace(semantic, semantic_ir=semantic_ir,
                           semantic_digest=hashlib.sha256(encoded).hexdigest())
    except SemanticCoreError as exc:
        raise NativeV04Error("V04-SEMANTIC-UNSUPPORTED" if exc.category == "unsupported" else "V04-SEMANTIC-001",
                             exc.message, location=exc.span,
                             hint="Resolve the semantic diagnostic before compilation.") from exc
    try:
        cfg, _ = compile_native(native_ast.executable_source, language, entry=entry)
        artifact = encode_mxbc_v2(cfg)
    except Exception as exc:
        raise NativeV04Error("V04-BACKEND-UNSUPPORTED", str(exc),
                             hint="This construct is not supported by the verified CFG/MXBC v2 backend.") from exc
    return PipelineResult(native_ast, semantic, cfg, artifact)


def execute_native_v04(source, language="en", entry=None):
    result = compile_native_v04(source, language, entry)
    return result, run_mxbc_v2(result.mxbc_v2)
