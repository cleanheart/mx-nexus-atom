"""ATOM v0.5 additive semantic core: multilingual source -> canonical semantics -> verified MXBC.

This module is intentionally layered over the existing v0.2 AST, CFG verifier,
MXBC v2 encoder and VM. It does not change the v0.1 compiler/VM or MXBC v2.
"""
from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
import hashlib
import json
import re

from .frontends_v03 import parse_multilingual, canonical_ast as canonical_ast_v03
from .typecheck_v2 import check_program, TypeCheckError
from .control_flow_compiler_v2 import compile_cfg_v2
from .bytecode_v2 import encode_mxbc_v2, decode_mxbc_v2
from .runtime_mxbc_v2 import run_mxbc_v2


@dataclass(frozen=True)
class NativeSemanticBuild:
    language: str
    canonical_ast: dict
    semantic_digest: str
    typed_ir: dict
    typed_ir_digest: str
    mxbc: bytes
    artifact_digest: str
    verification: str


class SemanticCoreV05Error(ValueError):
    def __init__(self, message: str, *, category: str = "semantic", span=None):
        super().__init__(message)
        self.category = category
        self.span = span


def _reject_foreign_reserved_words(source: str, language: str) -> None:
    """A language mode is explicit: reserved words from another mode are not guessed."""
    from .frontends_v03 import _KEYWORDS
    foreign = {
        word for mode, table in _KEYWORDS.items() if mode != language
        for word in table
    } - set(_KEYWORDS[language])
    i = 0
    in_string = False
    escaped = False
    while i < len(source):
        ch = source[i]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            i += 1
            continue
        if ch == "#":
            end = source.find("\\n", i)
            i = len(source) if end < 0 else end + 1
            continue
        if ch == "_" or ch.isalpha() or __import__("unicodedata").category(ch).startswith("M"):
            start = i
            i += 1
            while i < len(source):
                c = source[i]
                if c == "_" or c.isalnum() or __import__("unicodedata").category(c).startswith("M"):
                    i += 1
                else:
                    break
            word = source[start:i]
            if word in foreign:
                raise SemanticCoreV05Error(
                    f"Reserved word {word!r} belongs to a different language mode",
                    category="ambiguous-language-mode",
                )
            continue
        i += 1


def _canonical_json(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _primitive(value):
    if is_dataclass(value):
        return {field.name: _primitive(getattr(value, field.name))
                for field in fields(value)}
    if isinstance(value, (tuple, list)):
        return [_primitive(item) for item in value]
    if isinstance(value, bytes):
        return value.hex()
    if isinstance(value, dict):
        return {str(key): _primitive(item) for key, item in sorted(value.items())}
    if value is None or type(value) in (str, int, bool, float):
        return value
    raise TypeError(f"Unsupported typed IR value: {type(value).__name__}")


def canonicalize_program(program) -> dict:
    """Span-free alpha-normal form; surface identifiers do not define meaning."""
    try:
        return canonical_ast_v03(program)
    except (TypeError, KeyError, AttributeError) as exc:
        raise SemanticCoreV05Error(str(exc), category="unsupported-ast") from exc


def semantic_identity(canonical: dict) -> str:
    """Stable identity of the normalized program, independent of source spans/spelling."""
    return "ATOM.SEM.V1:" + hashlib.sha256(_canonical_json(canonical)).hexdigest()


def compile_source(source: str, language: str = "en", entry: str = "main") -> NativeSemanticBuild:
    if language not in ("bn", "ar", "en"):
        raise SemanticCoreV05Error("language must be explicitly set to bn, ar, or en",
                                   category="language-mode")
    if not isinstance(source, str) or not source.strip():
        raise SemanticCoreV05Error("source must be non-empty text", category="source")
    _reject_foreign_reserved_words(source, language)
    try:
        program = parse_multilingual(source, language)
        check_program(program)
    except TypeCheckError as exc:
        raise SemanticCoreV05Error(str(exc), category=getattr(exc, "category", "type"),
                                   span=getattr(exc, "span", None)) from exc
    except Exception as exc:
        # Parser and lexer failures retain their original exception as the cause.
        raise SemanticCoreV05Error(str(exc), category="parse",
                                   span=getattr(exc, "span", None)) from exc

    canonical = canonicalize_program(program)
    semantic_digest = semantic_identity(canonical)
    try:
        cfg = compile_cfg_v2(program, entry=entry)
        typed_ir = {"schema": "ATOM-TYPED-CFG-0.5", "program": _primitive(cfg)}
        typed_ir_digest = hashlib.sha256(_canonical_json(typed_ir)).hexdigest()
        artifact = encode_mxbc_v2(cfg)
        decode_mxbc_v2(artifact)  # independent decode/structural verification gate
    except Exception as exc:
        raise SemanticCoreV05Error(str(exc), category="verification",
                                   span=getattr(exc, "span", None)) from exc
    return NativeSemanticBuild(
        language, canonical, semantic_digest, typed_ir, typed_ir_digest,
        artifact, hashlib.sha256(artifact).hexdigest(), "MXBC_V2_VERIFIED",
    )


def execute_source(source: str, language: str = "en", entry: str = "main"):
    build = compile_source(source, language, entry)
    execution = run_mxbc_v2(build.mxbc)
    return build, execution
