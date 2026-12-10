"""Opt-in sacred-vocabulary lexer/AST and additive v0.4 compiler pipeline.

Sacred names are recognized as typed metadata references, never as runtime
operations. Reference-only lines are attached to the wrapper AST and removed
from executable source before the existing verified CFG/MXBC backend runs.
"""
from __future__ import annotations

from dataclasses import dataclass, replace, fields, is_dataclass
import hashlib
import json
import re
import unicodedata

from .sacred_vocabulary import load_registry, normalize_alias, validate_registry
from .native_grammar_v03 import (
    parse_native, compile_native, _translate, _const_source_lines,
    _check_immutable_bindings, lower_indentation_source,
)
from .parser_v2 import parse_v2, parse_v2_recovering
from .semantic_core_v04 import analyze_native, SemanticCoreError
from .bytecode_v2 import encode_mxbc_v2, decode_mxbc_v2
from .runtime_mxbc_v2 import run_mxbc_v2
from .source_map_v04 import SourceMapV04
from .diagnostics_v04 import DiagnosticBagV04
from .semantic_diagnostics_v04 import collect_semantic_diagnostics_v04


@dataclass(frozen=True)
class SourceLocation:
    line: int
    column: int
    end_column: int
    start_utf8: int
    end_utf8: int
    character_column: int = 1
    end_character_column: int = 1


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
    character_column: int = 1


@dataclass(frozen=True)
class NativeProgramV04:
    language: str
    executable_source: str
    canonical_program: object
    sacred_references: tuple[SacredVocabularyReference, ...]
    inferred_declarations: tuple[dict, ...] = ()
    source_map: object = None


@dataclass(frozen=True)
class PipelineResult:
    native_ast: NativeProgramV04
    semantic_result: object
    verified_cfg: object
    mxbc_v2: bytes
    source_sha256: str = ""
    canonical_ast_digest: str = ""
    semantic_digest: str = ""
    compiler_result: str = "SUCCESS"
    mxbc_artifact_sha256: str = ""
    verification_result: str = "NOT_VERIFIED"
    execution_result: object = None


class NativeV04Error(ValueError):
    def __init__(self, code, message, *, location=None, expected=None, actual=None,
                 hint=None, diagnostics=(), phase="frontend"):
        super().__init__(message)
        self.code = code
        self.location = location
        self.expected = expected
        self.actual = actual
        self.hint = hint
        self.phase = phase
        supplied = tuple(diagnostics)
        if supplied:
            self.diagnostics = supplied
        else:
            category = (
                "syntax" if code.startswith("V04-PARSE") else
                "inference" if code.startswith("V04-INFERENCE") else
                "control-flow" if code.startswith("V04-FLOW") else
                "type" if code.startswith("V04-TYPE") else
                "name" if code.startswith("V04-NAME") else
                "frontend"
            )
            canonical_location = (
                location if hasattr(location, "byte_column")
                and hasattr(location, "start_char") else None
            )
            collector = DiagnosticBagV04()
            collector.add(code, category, message,
                          location=canonical_location, phase=phase)
            self.diagnostics = collector.diagnostics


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
    line = column = character_column = 1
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
            character_column = 1
            in_comment = False
            i += 1
            continue
        if in_comment:
            i += 1
            column += len(ch.encode("utf-8"))
            character_column += 1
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
            character_column += 1
            continue
        if ch == "#":
            in_comment = True
            i += 1
            column += len(ch.encode("utf-8"))
            character_column += 1
            continue
        if ch == '"':
            in_string = True
            i += 1
            column += len(ch.encode("utf-8"))
            character_column += 1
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
                                      byte_offsets[i], byte_offsets[end], character_column))
            column += len(alias.encode("utf-8"))
            character_column += len(alias)
            i = end
            continue
        i += 1
        column += len(ch.encode("utf-8"))
        character_column += 1
    return tuple(tokens)


def _infer_unannotated_declarations(source, language, source_map=None, diagnostic_bag=None):
    """Infer primitive declaration types for literals/simple local expressions."""
    lines = source.splitlines(keepends=True)
    scopes = [(-1, {})]
    output = []
    inferred = []
    has_string = False
    signatures = {}
    inference_errors = []
    invalid_inference_names = set()
    UNKNOWN_DEPENDENCY = object()
    for raw_signature in lines:
        translated_signature = _translate(raw_signature.rstrip("\r\n"), language)
        signature_match = re.match(
            r"^\s*fn\s+([A-Za-z_][A-Za-z0-9_]*)\s*\((.*?)\)\s*->\s*(Int|Bool|String)\s*:",
            translated_signature,
        )
        if signature_match:
            fn_name, raw_params, return_type = signature_match.groups()
            param_types = []
            valid = True
            for raw_param in filter(None, (part.strip() for part in raw_params.split(","))):
                param_match = re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*\s*:\s*(Int|Bool|String)", raw_param)
                if not param_match:
                    valid = False
                    break
                param_types.append(param_match.group(1))
            if valid:
                signatures[fn_name] = (tuple(param_types), return_type)

    def infer(expr, visible):
        expr = expr.strip()
        if expr.startswith('"') and expr.endswith('"') and len(expr) >= 2:
            return "String"
        if expr in ("true", "false"):
            return "Bool"
        if re.fullmatch(r"-?[0-9]+", expr):
            return "Int"
        call = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)\s*\((.*)\)", expr)
        if call:
            signature = signatures.get(call.group(1))
            if signature is None:
                return None
            raw_args = call.group(2).strip()
            args = [] if not raw_args else [part.strip() for part in raw_args.split(",")]
            actual = tuple(infer(arg, visible) for arg in args)
            if UNKNOWN_DEPENDENCY in actual:
                return UNKNOWN_DEPENDENCY
            return signature[1] if actual == signature[0] else None
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", expr):
            resolved = visible.get(expr)
            return UNKNOWN_DEPENDENCY if resolved is UNKNOWN_DEPENDENCY else resolved
        comparison = re.search(r"(==|!=|<=|>=|<|>)", expr)
        if comparison:
            left, right = expr[:comparison.start()].strip(), expr[comparison.end():].strip()
            lt, rt = infer(left, visible), infer(right, visible)
            if lt is UNKNOWN_DEPENDENCY or rt is UNKNOWN_DEPENDENCY:
                return UNKNOWN_DEPENDENCY
            return "Bool" if lt and lt == rt else None
        parts = re.split(r"([+*/%()-])", expr)
        operands = [p.strip() for p in parts if p.strip() and p.strip() not in ("+", "-", "*", "/", "%", "(", ")")]
        kinds = [infer(part, visible) for part in operands]
        if UNKNOWN_DEPENDENCY in kinds:
            return UNKNOWN_DEPENDENCY
        if kinds and all(kind == "Int" for kind in kinds):
            return "Int"
        if len(kinds) == 2 and kinds == ["String", "String"] and "+" in parts:
            return "String"
        return None

    for line_no, raw in enumerate(lines, 1):
        ending = "\r\n" if raw.endswith("\r\n") else ("\n" if raw.endswith("\n") else "")
        visible_raw = raw[:-len(ending)] if ending else raw
        translated = _translate(visible_raw, language)
        indent = len(visible_raw) - len(visible_raw.lstrip(" "))
        while len(scopes) > 1 and indent <= scopes[-1][0]:
            scopes.pop()
        if translated.lstrip().startswith("fn "):
            scopes = [(-1, {})]
        for_match = re.match(
            r"^(\s*)for\s*\(\s*(let|const)\s+([^\s:=;]+)\s*(?::\s*(Int|Bool|String))?\s*=\s*([^;]+);",
            translated,
        )
        if for_match:
            _, keyword, name, declared_type, expression = for_match.groups()
            visible = {}
            for _, scope in scopes:
                visible.update(scope)
            inferred_type = declared_type or infer(expression, visible)
            if inferred_type is None:
                inference_errors.append(("V04-INFERENCE-001", f"Cannot infer type of For initializer {name!r}", line_no, name))
                invalid_inference_names.add(name)
                output.append(raw)
                scopes.append((indent, {name: UNKNOWN_DEPENDENCY}))
                continue
            if inferred_type is UNKNOWN_DEPENDENCY:
                invalid_inference_names.add(name)
                output.append(raw)
                scopes.append((indent, {name: UNKNOWN_DEPENDENCY}))
                continue
            if declared_type is None:
                insert_at = visible_raw.find(name) + len(name)
                rewritten = visible_raw[:insert_at] + ": " + inferred_type + visible_raw[insert_at:]
                output.append(rewritten + ending)
                inferred.append({"name": name, "type": inferred_type, "line": line_no,
                                 "inference": "for_initializer"})
            else:
                output.append(raw)
            scopes.append((indent, {name: inferred_type}))
            continue
        match = re.match(r"^(\s*)(let|const)\s+([^\s:=]+)\s*:\s*(Int|Bool|String)\s*=\s*(.+)$", translated)
        untyped = False
        if not match:
            match = re.match(r"^(\s*)(let|const)\s+([^\s:=]+)\s*=\s*(.+)$", translated)
            untyped = bool(match)
        if match:
            if untyped:
                prefix, keyword, name, expression = match.groups()
                visible = {}
                for _, scope in scopes:
                    visible.update(scope)
                inferred_type = infer(expression, visible)
                if inferred_type is None:
                    inference_errors.append(("V04-INFERENCE-001", f"Cannot infer type of unannotated declaration {name!r}", line_no, name))
                    invalid_inference_names.add(name)
                    output.append(raw)
                    scopes[-1][1][name] = UNKNOWN_DEPENDENCY
                    continue
                if inferred_type is UNKNOWN_DEPENDENCY:
                    invalid_inference_names.add(name)
                    output.append(raw)
                    scopes[-1][1][name] = UNKNOWN_DEPENDENCY
                    continue
                if inferred_type == "String":
                    has_string = True
                insert_at = visible_raw.find(name) + len(name)
                rewritten = visible_raw[:insert_at] + ": " + inferred_type + visible_raw[insert_at:]
                output.append(rewritten + ending)
                inferred.append({"name": name, "type": inferred_type, "line": line_no,
                                 "inference": "literal_or_local_expression"})
                scopes[-1][1][name] = inferred_type
            else:
                _, _, name, declared_type, _ = match.groups()
                scopes[-1][1][name] = declared_type
                output.append(raw)
        else:
            if translated.strip() and not translated.lstrip().startswith("#") and indent > scopes[-1][0]:
                scopes.append((indent, {}))
            output.append(raw)
    if inference_errors:
        from .diagnostics_v04 import DiagnosticBagV04
        from .source_map_v04 import SourceMapV04
        bag = diagnostic_bag or DiagnosticBagV04(source_map or SourceMapV04.identity(source))
        for code, message, line_no, name in inference_errors:
            line_start = sum(len(item) for item in lines[:line_no - 1])
            line_end = line_start + len(lines[line_no - 1].rstrip("\r\n"))
            bag.add(code, "inference", message,
                    transformed_span=(line_start, line_end), symbol=name, phase="inference")
        diagnostics = bag.diagnostics
        first = diagnostics[0]
        raise NativeV04Error(first.code, first.message, location=first.location,
                             diagnostics=diagnostics, phase="inference",
                             hint="Annotate unresolved declarations; dependent declarations are suppressed.")
    return "".join(output), tuple(inferred), has_string



def _split_conditional_expression(expression):
    """Split one non-nested condition ? yes : no expression, ignoring strings/parens."""
    quote = None
    escaped = False
    depth = 0
    question = None
    colon = None
    for index, char in enumerate(expression):
        if quote:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
            continue
        if char in ("'", '"'):
            quote = char
        elif char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1
        elif depth == 0 and char == "?" and question is None:
            question = index
        elif depth == 0 and char == ":" and question is not None:
            colon = index
            break
    if question is None or colon is None:
        return None
    condition = expression[:question].strip()
    when_true = expression[question + 1:colon].strip()
    when_false = expression[colon + 1:].strip()
    if not condition or not when_true or not when_false:
        return None
    return condition, when_true, when_false


def _lower_conditional_expressions(source, language):
    """Lower v0.4 ternary initializers into branch assignments for typed-AST analysis."""
    output = []
    changed = False
    for raw in source.splitlines(keepends=True):
        ending = "\r\n" if raw.endswith("\r\n") else ("\n" if raw.endswith("\n") else "")
        visible = raw[:-len(ending)] if ending else raw
        translated = _translate(visible, language)
        match = re.match(
            r"^(\s*)let\s+([A-Za-z_][A-Za-z0-9_]*)(?:\s*:\s*(Int|Bool|String))?\s*=\s*(.+)$",
            translated,
        )
        if not match:
            output.append(raw)
            continue
        indent, name, declared_type, expression = match.groups()
        parts = _split_conditional_expression(expression)
        if parts is None:
            output.append(raw)
            continue
        condition, when_true, when_false = parts
        annotation = f": {declared_type}" if declared_type else ""
        body_indent = indent + "    "
        output.extend((
            f"{indent}let {name}{annotation}{ending}",
            f"{indent}if {condition}:{ending}",
            f"{body_indent}{name} = {when_true}{ending}",
            f"{indent}else:{ending}",
            f"{body_indent}{name} = {when_false}{ending}",
        ))
        changed = True
    transformed = "".join(output)
    return transformed, SourceMapV04.from_text_diff(source, transformed) if changed else SourceMapV04.identity(source)

def _lower_uninitialized_declarations(source, language, source_map=None):
    """Infer typed mutable late declarations from all assignments in their lexical scope."""
    lines = source.splitlines(keepends=True)
    scopes = [(-1, {})]
    signatures = {}
    late_declarations = {}
    assignment_errors = []
    offsets = []
    cursor = 0

    for raw_signature in lines:
        translated_signature = _translate(raw_signature.rstrip("\r\n"), language)
        signature_match = re.match(
            r"^\s*fn\s+([A-Za-z_][A-Za-z0-9_]*)\s*\((.*?)\)\s*->\s*(Int|Bool|String)\s*:",
            translated_signature,
        )
        if signature_match:
            fn_name, raw_params, return_type = signature_match.groups()
            param_types = []
            valid = True
            for raw_param in filter(None, (part.strip() for part in raw_params.split(","))):
                param_match = re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*\s*:\s*(Int|Bool|String)", raw_param)
                if not param_match:
                    valid = False
                    break
                param_types.append(param_match.group(1))
            if valid:
                signatures[fn_name] = (tuple(param_types), return_type)

    for line_no, raw in enumerate(lines, 1):
        offsets.append(cursor)
        ending = "\r\n" if raw.endswith("\r\n") else ("\n" if raw.endswith("\n") else "")
        visible = raw[:-len(ending)] if ending else raw
        translated = _translate(visible, language)
        indent = len(visible) - len(visible.lstrip(" "))
        while len(scopes) > 1 and indent <= scopes[-1][0]:
            scopes.pop()

        signature = re.match(
            r"^\s*fn\s+([A-Za-z_][A-Za-z0-9_]*)\s*\((.*?)\)\s*->\s*(Int|Bool|String)\s*:",
            translated,
        )
        if signature:
            fn_name, raw_params, return_type = signature.groups()
            param_types = []
            valid = True
            for raw_param in filter(None, (part.strip() for part in raw_params.split(","))):
                param_match = re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*\s*:\s*(Int|Bool|String)", raw_param)
                if not param_match:
                    valid = False
                    break
                param_types.append(param_match.group(1))
            if valid:
                signatures[fn_name] = (tuple(param_types), return_type)

        def lookup(name):
            return next((scope[name] for _, scope in reversed(scopes) if name in scope), None)

        def infer_expression(expr):
            expr = expr.strip()
            if expr.startswith('"') and expr.endswith('"') and len(expr) >= 2:
                return "String"
            if expr in ("true", "false"):
                return "Bool"
            if re.fullmatch(r"-?[0-9]+", expr):
                return "Int"
            call = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_]*)\s*\((.*)\)", expr)
            if call:
                signature = signatures.get(call.group(1))
                if signature is None:
                    return None
                args_text = call.group(2).strip()
                args = [] if not args_text else [part.strip() for part in args_text.split(",")]
                actual = tuple(infer_expression(item) for item in args)
                return signature[1] if actual == signature[0] else None
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", expr):
                binding = lookup(expr)
                return binding.get("type") if binding else None
            comparison = re.search(r"(==|!=|<=|>=|<|>)", expr)
            if comparison:
                left = infer_expression(expr[:comparison.start()])
                right = infer_expression(expr[comparison.end():])
                return "Bool" if left is not None and left == right else None
            parts = re.split(r"([+*/%()-])", expr)
            operands = [part.strip() for part in parts
                        if part.strip() and part.strip() not in ("+", "-", "*", "/", "%", "(", ")")]
            kinds = [infer_expression(part) for part in operands]
            if kinds and all(kind == "Int" for kind in kinds):
                return "Int"
            if len(kinds) == 2 and kinds == ["String", "String"] and "+" in parts:
                return "String"
            return None

        declaration = re.match(
            r"^(\s*)(let|const)\s+([^\s:=]+)(?:\s*:\s*(Int|Bool|String))?\s*(?:#.*)?$",
            translated,
        )
        if declaration:
            _, keyword, name, declared_type = declaration.groups()
            if keyword == "const":
                location = (source_map or SourceMapV04.identity(source)).map_span(
                    cursor, cursor + len(visible)
                )
                raise NativeV04Error(
                    "V04-FLOW-CONST-UNINITIALIZED-001",
                    f"Constant {name!r} requires an initializer",
                    location=location, phase="semantic",
                )
            record = {
                "name": name, "line": line_no, "type": declared_type,
                "declared_type": declared_type,
                "assignments": [], "start": cursor, "end": cursor + len(visible),
            }
            scopes[-1][1][name] = record
            late_declarations[line_no] = record
        else:
            initialized = re.match(
                r"^\s*(?:let|const)\s+([^\s:=]+)\s*:\s*(Int|Bool|String)\s*=\s*(.+)$",
                translated,
            )
            if initialized:
                name, declared_type, expression = initialized.groups()
                scopes[-1][1][name] = {
                    "type": declared_type,
                    "constant_value": None,
                }
            else:
                assignment = re.match(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)$", translated)
                if assignment:
                    name, expression = assignment.groups()
                    target = lookup(name)
                    if target is not None:
                        inferred_type = infer_expression(expression)
                        if "assignments" in target:
                            target["assignments"].append(
                                (inferred_type, line_no,
                                 cursor + assignment.start(2),
                                 cursor + assignment.end(2))
                            )
                            if target.get("type") is None and inferred_type is not None:
                                target["type"] = inferred_type

        if translated.strip().endswith(":"):
            scopes.append((indent, {}))
        cursor += len(raw)

    diagnostics = DiagnosticBagV04()
    inferred_late = []
    has_string_late = False
    for line_no, record in late_declarations.items():
        declared_type = record["declared_type"]
        if declared_type is not None:
            if declared_type not in ("Int", "Bool", "String"):
                location = (source_map or SourceMapV04.identity(source)).map_span(
                    record["start"], record["end"]
                )
                diagnostics.add("V04-FLOW-TYPE-ANNOTATION-001", "type",
                                f"Uninitialized variable {record['name']!r} requires Int, Bool, or String",
                                location=location, phase="inference")
            continue
        known = [item for item in record["assignments"] if item[0] is not None]
        if not known:
            location = (source_map or SourceMapV04.identity(source)).map_span(
                record["start"], record["end"]
            )
            diagnostics.add("V04-INFERENCE-002", "inference",
                            f"Cannot infer late declaration {record['name']!r} from its assignments",
                            location=location, phase="inference")
            continue
        inferred_types = {item[0] for item in known}
        if len(inferred_types) > 1:
            first_type = known[0][0]
            for inferred_type, assignment_line, start, end in known[1:]:
                if inferred_type != first_type:
                    location = (source_map or SourceMapV04.identity(source)).map_span(start, end)
                    diagnostics.add(
                        "V04-INFERENCE-BRANCH-CONFLICT-001", "inference",
                        f"Conflicting branch assignments for {record['name']!r}: {first_type} vs {inferred_type}",
                        location=location, symbol=record["name"], phase="inference",
                    )
            continue
        inferred_type = next(iter(inferred_types))
        record["type"] = inferred_type
        if inferred_type == "String":
            has_string_late = True
        inferred_late.append({
            "name": record["name"], "type": inferred_type,
            "line": line_no, "inference": "branch_assignments",
        })

    if diagnostics.has_errors:
        items = diagnostics.diagnostics
        first = items[0]
        raise NativeV04Error(first.code, first.message, location=first.location,
                             diagnostics=items, phase="inference",
                             hint="Give late declarations one consistent inferable assignment type.")

    output = []
    declarations = []
    for line_no, raw in enumerate(lines, 1):
        record = late_declarations.get(line_no)
        if record is None:
            output.append(raw)
            continue
        declared_type = record["type"]
        if declared_type not in ("Int", "Bool", "String"):
            location = (source_map or SourceMapV04.identity(source)).map_span(
                record["start"], record["end"]
            )
            raise NativeV04Error(
                "V04-FLOW-TYPE-ANNOTATION-001",
                f"Uninitialized variable {record['name']!r} requires an inferable Int, Bool, or String assignment",
                location=location, phase="semantic",
            )
        ending = "\r\n" if raw.endswith("\r\n") else ("\n" if raw.endswith("\n") else "")
        visible = raw[:-len(ending)] if ending else raw
        indent = visible[:len(visible) - len(visible.lstrip())]
        placeholder = "0" if declared_type == "Int" else ("false" if declared_type == "Bool" else '""')
        output.append(f"{indent}let {record['name']}: {declared_type} = {placeholder}{ending}")
        declarations.append((record["name"], line_no, declared_type))

    return "".join(output), tuple(declarations), tuple(inferred_late), has_string_late

def _mark_uninitialized_ast(program, declarations, generated_to_original_line=()):
    """Restore uninitialized declaration semantics after parser placeholder lowering."""
    from .ast_v2 import Let, IfStatement, WhileStatement, ForStatement

    targets = {(name, line) for name, line, _ in declarations}

    def map_block(value):
        return replace(value, statements=tuple(map_statement(item) for item in value.statements))

    def map_statement(node):
        if isinstance(node, Let):
            generated_line = node.span.line if node.span else -1
            original_line = (generated_to_original_line[generated_line - 1]
                             if 0 < generated_line <= len(generated_to_original_line)
                             else generated_line)
            key = (node.name, original_line)
            if key in targets:
                return replace(node, value=None)
            return node
        if isinstance(node, IfStatement):
            return replace(node, then_block=map_block(node.then_block),
                           else_block=map_block(node.else_block))
        if isinstance(node, WhileStatement):
            return replace(node, body=map_block(node.body))
        if isinstance(node, ForStatement):
            return replace(node, initializer=map_statement(node.initializer),
                           body=map_block(node.body))
        return node

    return replace(program, functions=tuple(
        replace(fn, body=tuple(map_statement(item) for item in fn.body))
        for fn in program.functions
    ))

def parse_native_v04(source, language="en"):
    """Parse ordinary syntax and attach standalone sacred aliases as AST references."""
    errors = validate_registry() + validate_alias_collisions()
    if errors:
        raise NativeV04Error("V04-REGISTRY-001", "; ".join(errors))
    if not isinstance(source, str):
        raise NativeV04Error("V04-SOURCE-001", "source must be text")
    normalized_source, normalization_map = SourceMapV04.normalize_nfc(source)
    tokens = lex_sacred_v04(normalized_source, language)
    lines = normalized_source.splitlines(keepends=True)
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
                token_origin = normalization_map.map_utf8_span(token.start_utf8, token.end_utf8)
                raise NativeV04Error(
                    "V04-SACRED-POSITION-001",
                    "Sacred vocabulary references must occupy a standalone statement line",
                    location=SourceLocation(token_origin.line, token_origin.byte_column,
                                            token_origin.end_byte_column,
                                            token_origin.start_utf8, token_origin.end_utf8,
                                            token_origin.character_column,
                                            token_origin.end_character_column),
                    hint="Move the sacred alias to its own line; it has no implicit runtime effect.",
                )
            token = line_tokens[0]
            entry = next(e for e in load_registry()["entries"] if e["stable_id"] == token.stable_id)
            token_origin = normalization_map.map_utf8_span(token.start_utf8, token.end_utf8)
            refs.append(SacredVocabularyReference(
                token.stable_id, entry["atom_keyword_identifier"], token.category,
                token.text, language,
                SourceLocation(token_origin.line, token_origin.byte_column,
                               token_origin.end_byte_column,
                               token_origin.start_utf8, token_origin.end_utf8,
                               token_origin.character_column,
                               token_origin.end_character_column),
            ))
            newline = "\r\n" if raw.endswith("\r\n") else ("\n" if raw.endswith("\n") else "")
            indent = visible[:len(visible) - len(visible.lstrip())]
            cleaned.append(indent + "# ATOM sacred reference metadata" + newline)
        else:
            cleaned.append(raw)
        byte_line_start += len(raw.encode("utf-8"))
    executable_source = "".join(cleaned)
    cleaned_map = SourceMapV04.from_text_diff(normalized_source, executable_source)
    original_map = SourceMapV04.compose(normalization_map, cleaned_map)

    before_conditional_lowering = executable_source
    executable_source, conditional_map = _lower_conditional_expressions(
        executable_source, language
    )
    original_map = SourceMapV04.compose(original_map, conditional_map)

    before_uninitialized_lowering = executable_source
    executable_source, uninitialized_declarations, inferred_late_declarations, has_string_late = _lower_uninitialized_declarations(
        executable_source, language, source_map=original_map
    )
    uninitialized_map = SourceMapV04.from_text_diff(
        before_uninitialized_lowering, executable_source
    )
    original_map = SourceMapV04.compose(original_map, uninitialized_map)

    diagnostic_bag = DiagnosticBagV04(original_map)
    before_inference = executable_source
    executable_source, inferred_declarations, has_string_inference = _infer_unannotated_declarations(
        executable_source, language, source_map=original_map, diagnostic_bag=diagnostic_bag
    )
    inference_map = SourceMapV04.from_text_diff(before_inference, executable_source)
    original_map = SourceMapV04.compose(original_map, inference_map)
    inferred_declarations = tuple(inferred_late_declarations) + tuple(inferred_declarations)
    has_string_inference = has_string_inference or has_string_late
    if not executable_source.strip():
        raise NativeV04Error("V04-PARSE-001", "program requires executable declarations; vocabulary references alone are metadata")
    try:
        lowered = lower_indentation_source(executable_source, language)
        lowering_map = SourceMapV04.from_generated_line_map(
            executable_source, lowered.text, lowered.generated_to_original_line
        )
        original_source_map = SourceMapV04.compose(original_map, lowering_map)
        canonical, parser_errors = parse_v2_recovering(lowered.text)
        canonical = _mark_uninitialized_ast(canonical, uninitialized_declarations, lowered.generated_to_original_line)
        for parser_error in parser_errors:
            try:
                if getattr(parser_error, "span", None) is not None:
                    mapped = original_source_map.map_utf8_span(
                        parser_error.span.start_offset,
                        parser_error.span.end_offset,
                    )
                else:
                    mapped = original_source_map.map_span(
                        parser_error.start, parser_error.end
                    )
                canonical_location = SourceMapV04.identity(source).map_utf8_span(
                    mapped.start_utf8, mapped.end_utf8
                )
            except (ValueError, AttributeError):
                canonical_location = None
            diagnostic_bag.add(
                "V04-PARSE-002", "syntax", str(parser_error),
                location=canonical_location, phase="parser",
            )
    except Exception as exc:
        location = None
        error_map = original_map
        error_text = executable_source
        if "lowered" in locals() and "original_source_map" in locals():
            error_map = original_source_map
            error_text = lowered.text
        try:
            if getattr(exc, "span", None) is not None:
                location = error_map.map_utf8_span(
                    exc.span.start_offset, exc.span.end_offset
                )
            elif hasattr(exc, "start") and hasattr(exc, "end"):
                location = error_map.map_span(exc.start, exc.end)
            elif hasattr(exc, "line") and hasattr(exc, "column"):
                error_lines = error_text.splitlines(keepends=True)
                line_index = max(0, min(len(error_lines), exc.line - 1))
                offset = sum(len(item) for item in error_lines[:line_index])
                start = min(len(error_text), offset + max(0, exc.column - 1))
                end = min(len(error_text), start + 1)
                location = error_map.map_span(start, end)
        except (ValueError, IndexError, AttributeError):
            location = None
        canonical_location = None
        if location is not None and hasattr(location, "start_utf8") and hasattr(location, "end_utf8"):
            try:
                canonical_location = SourceMapV04.identity(source).map_utf8_span(
                    location.start_utf8, location.end_utf8
                )
            except (ValueError, AttributeError):
                canonical_location = None
        diagnostic_bag.add("V04-PARSE-002", "syntax", str(exc),
                           location=canonical_location, phase="parser")
        raise NativeV04Error("V04-PARSE-002", str(exc), location=canonical_location,
                             diagnostics=diagnostic_bag.diagnostics, phase="parser") from exc
    diagnostics = collect_semantic_diagnostics_v04(
        canonical, original_source_map, diagnostic_bag=diagnostic_bag
    )
    if diagnostics:
        first = diagnostics[0]
        raise NativeV04Error(first.code, first.message, location=first.location,
                             diagnostics=diagnostics, phase=first.phase,
                             hint="Resolve all listed parser, inference, and semantic diagnostics before compilation.")
    return NativeProgramV04(language, executable_source, canonical, tuple(refs),
                            inferred_declarations, original_source_map)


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
                    "character_column": ref.location.character_column,
                    "utf8_end_column": ref.location.end_column,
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
        location = exc.span
        if exc.span is not None and native_ast.source_map is not None:
            try:
                location = native_ast.source_map.map_utf8_span(
                    exc.span.start_offset, exc.span.end_offset
                )
            except (ValueError, AttributeError):
                location = None
        raise NativeV04Error("V04-SEMANTIC-UNSUPPORTED" if exc.category == "unsupported" else "V04-SEMANTIC-001",
                             exc.message, location=location,
                             hint="Resolve the semantic diagnostic before compilation.",
                             phase="semantic") from exc
    try:
        cfg, _ = compile_native(native_ast.executable_source, language, entry=entry)
        artifact = encode_mxbc_v2(cfg)
    except Exception as exc:
        raise NativeV04Error("V04-BACKEND-UNSUPPORTED", str(exc),
                             hint="This construct is not supported by the verified CFG/MXBC v2 backend.") from exc
    # Decode through the frozen v2 verifier before exposing a successful result.
    decode_mxbc_v2(artifact)

    def canonical(value):
        if is_dataclass(value):
            return {"node": type(value).__name__, **{
                field.name: canonical(getattr(value, field.name))
                for field in fields(value) if field.name != "span"
            }}
        if isinstance(value, tuple):
            return [canonical(item) for item in value]
        if isinstance(value, list):
            return [canonical(item) for item in value]
        if isinstance(value, dict):
            return {str(key): canonical(value[key]) for key in sorted(value)}
        if value is None or type(value) in (str, int, bool):
            return value
        raise NativeV04Error("V04-AST-DIGEST-001", f"Unsupported AST digest value {type(value).__name__}")

    ast_payload = json.dumps(canonical(native_ast.canonical_program), ensure_ascii=False,
                             sort_keys=True, separators=(",", ":")).encode("utf-8")
    return PipelineResult(
        native_ast, semantic, cfg, artifact,
        source_sha256=hashlib.sha256(source.encode("utf-8")).hexdigest(),
        canonical_ast_digest=hashlib.sha256(ast_payload).hexdigest(),
        semantic_digest=semantic.semantic_digest,
        compiler_result="SUCCESS",
        mxbc_artifact_sha256=hashlib.sha256(artifact).hexdigest(),
        verification_result="MXBC_V2_VERIFIED",
    )


def execute_native_v04(source, language="en", entry=None):
    result = compile_native_v04(source, language, entry)
    execution = run_mxbc_v2(result.mxbc_v2)
    return replace(result, execution_result=execution), execution
