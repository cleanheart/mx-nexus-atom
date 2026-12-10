"""ATOM v0.5 additive semantic core: multilingual source -> canonical semantics -> verified MXBC.

This module is intentionally layered over the existing v0.2 AST, CFG verifier,
MXBC v2 encoder and VM. It does not change the v0.1 compiler/VM or MXBC v2.
"""
from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass, replace
import hashlib
import json
import unicodedata

from .frontends_v03 import parse_multilingual, canonical_ast as canonical_ast_v03
from .ast_v2 import Assign, Binary, Call, ForStatement, IfStatement, Let, Name, Return, Unary, WhileStatement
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
    english_reserved = (set() if language == "en" else
                        {"fn", "let", "const", "return", "if", "else", "while", "for", "Int", "Bool", "true", "false"})
    foreign = (english_reserved | {
        word for mode, table in _KEYWORDS.items() if mode != language
        for word in table
    }) - set(_KEYWORDS[language])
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
        if ch == "_" or ch.isalpha() or unicodedata.category(ch).startswith("M"):
            start = i
            i += 1
            while i < len(source):
                c = source[i]
                if c == "_" or c.isalnum() or unicodedata.category(c).startswith("M"):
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


def _normalize_program_names(program, selected_entry):
    """Rename declarations and references to canonical IDs before typed lowering."""
    function_names = {fn.name: f"$fn{i}" for i, fn in enumerate(program.functions)}
    if selected_entry not in function_names:
        raise SemanticCoreV05Error(f"Unknown entry function {selected_entry!r}", category="entry")

    def expr(node, scope):
        if isinstance(node, Name):
            return replace(node, identifier=scope.get(node.identifier, node.identifier))
        if isinstance(node, Unary):
            return replace(node, operand=expr(node.operand, scope))
        if isinstance(node, Binary):
            return replace(node, left=expr(node.left, scope), right=expr(node.right, scope))
        if isinstance(node, Call):
            return replace(node, function=function_names.get(node.function, node.function),
                           arguments=tuple(expr(arg, scope) for arg in node.arguments))
        return node

    normalized_functions = []
    for index, fn in enumerate(program.functions):
        parameter_scope = {
            param.name: f"$p{index}_{pindex}"
            for pindex, param in enumerate(fn.parameters)
        }
        counter = [0]

        def block(statements, inherited):
            scope = dict(inherited)
            output = []
            for node in statements:
                if isinstance(node, Let):
                    value = expr(node.value, scope) if node.value is not None else None
                    canonical_name = f"$v{index}_{counter[0]}"
                    counter[0] += 1
                    output.append(replace(node, name=canonical_name, value=value))
                    scope[node.name] = canonical_name
                elif isinstance(node, Assign):
                    output.append(replace(node, name=scope.get(node.name, node.name),
                                          value=expr(node.value, scope)))
                elif isinstance(node, Return):
                    output.append(replace(node, value=expr(node.value, scope)))
                elif isinstance(node, IfStatement):
                    output.append(replace(
                        node, condition=expr(node.condition, scope),
                        then_block=replace(node.then_block, statements=tuple(block(node.then_block.statements, scope))),
                        else_block=replace(node.else_block, statements=tuple(block(node.else_block.statements, scope))),
                    ))
                elif isinstance(node, WhileStatement):
                    output.append(replace(
                        node, condition=expr(node.condition, scope),
                        body=replace(node.body, statements=tuple(block(node.body.statements, scope))),
                    ))
                elif isinstance(node, ForStatement):
                    loop_scope = dict(scope)
                    init = node.initializer
                    if isinstance(init, Let):
                        init_value = expr(init.value, scope)
                        canonical_name = f"$v{index}_{counter[0]}"
                        counter[0] += 1
                        normalized_init = replace(init, name=canonical_name, value=init_value)
                        loop_scope[init.name] = canonical_name
                    elif isinstance(init, Assign):
                        normalized_init = replace(init, name=scope.get(init.name, init.name),
                                                   value=expr(init.value, scope))
                    else:
                        normalized_init = init
                    update = replace(node.update, name=loop_scope.get(node.update.name, node.update.name),
                                     value=expr(node.update.value, loop_scope))
                    body = replace(node.body, statements=tuple(block(node.body.statements, loop_scope)))
                    output.append(replace(node, initializer=normalized_init,
                                          condition=expr(node.condition, loop_scope),
                                          update=update, body=body))
                else:
                    output.append(node)
            return output

        normalized_body = tuple(block(fn.body, parameter_scope))
        normalized_params = tuple(
            replace(param, name=parameter_scope[param.name]) for param in fn.parameters
        )
        normalized_functions.append(replace(
            fn, name=function_names[fn.name], parameters=normalized_params,
            body=normalized_body,
        ))
    normalized_program = replace(program, functions=tuple(normalized_functions))
    return normalized_program, function_names[selected_entry]


def compile_source(source: str, language: str = "en", entry: str | None = None) -> NativeSemanticBuild:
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
        raise SemanticCoreV05Error(str(exc), category="parse",
                                   span=getattr(exc, "span", None)) from exc

    canonical = canonicalize_program(program)
    semantic_digest = semantic_identity(canonical)
    selected_entry = entry or program.functions[-1].name
    try:
        normalized_program, normalized_entry = _normalize_program_names(program, selected_entry)
        cfg = compile_cfg_v2(normalized_program, entry=normalized_entry)
        typed_ir = {"schema": "ATOM-TYPED-CFG-0.5", "program": _primitive(cfg)}
        typed_ir_digest = hashlib.sha256(_canonical_json(typed_ir)).hexdigest()
        artifact = encode_mxbc_v2(cfg)
        decode_mxbc_v2(artifact)
    except Exception as exc:
        raise SemanticCoreV05Error(str(exc), category="verification",
                                   span=getattr(exc, "span", None)) from exc
    return NativeSemanticBuild(
        language, canonical, semantic_digest, typed_ir, typed_ir_digest,
        artifact, hashlib.sha256(artifact).hexdigest(), "MXBC_V2_VERIFIED",
    )


def execute_source(source: str, language: str = "en", entry: str | None = None):
    build = compile_source(source, language, entry)
    execution = run_mxbc_v2(build.mxbc)
    return build, execution
