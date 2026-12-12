"""Stable v0.9 source-function identity and MXBC v2 provenance binding.

MXBC v2 numeric Function IDs remain artifact-local ordinals. Stable semantic
identity is carried by a deterministic backend symbol and a source/artifact-
bound sidecar manifest; the frozen v2.0 wire layout is not changed.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, fields, is_dataclass, replace
import hashlib
import json
import unicodedata

from .ast_v2 import Call, Function
from .frontends_v03 import parse_multilingual
from .typecheck_v2 import check_program, TypeCheckError
from .semantic_core_v05 import _reject_foreign_reserved_words
from .control_flow_compiler_v2 import compile_cfg_v2
from .bytecode_v2 import encode_mxbc_v2, decode_mxbc_v2
from .runtime_mxbc_v2 import run_mxbc_v2
from .graph_hardening_v08 import strongly_connected_components, GraphValidationError
from .opcodes_v2 import MAX_CALL_DEPTH, MAX_EXECUTED_INSTRUCTIONS

IDENTITY_SCHEMA = "ATOM.FUNCTION.IDENTITY"
IDENTITY_VERSION = 1
MODULE_ID = "ATOM.MODULE.ROOT.V1"
MANIFEST_SCHEMA = "ATOM.MXBC.IDENTITY-BINDING"
MANIFEST_VERSION = 2
BACKEND_PREFIX = "$atom$fn$v1$"
TYPE_IDS = {
    "Int": "ATOM.TYPE.V1:" + hashlib.sha256(b"Int").hexdigest(),
    "Bool": "ATOM.TYPE.V1:" + hashlib.sha256(b"Bool").hexdigest(),
}


class IdentityBindingError(ValueError):
    pass


def _canonical(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _span(span):
    if span is None:
        return None
    return {
        "start_utf8": span.start_offset, "end_utf8": span.end_offset,
        "line": span.line, "column": span.column,
        "end_line": span.end_line, "end_column": span.end_column,
    }


def _function_identity(name, parameters):
    normalized = unicodedata.normalize("NFC", name)
    if normalized != name or not normalized:
        raise IdentityBindingError("Function name must be non-empty NFC text")
    key = {
        "schema": IDENTITY_SCHEMA,
        "version": IDENTITY_VERSION,
        "module_id": MODULE_ID,
        "qualified_name": normalized,
        "parameter_type_ids": [TYPE_IDS[p.type_name.name] for p in parameters],
    }
    digest = _sha(_canonical(key))
    return "ATOM.FN.V1:" + digest


def _backend_symbol(function_id):
    prefix = "ATOM.FN.V1:"
    if type(function_id) is not str or not function_id.startswith(prefix):
        raise IdentityBindingError("Malformed stable function identity")
    digest = function_id[len(prefix):]
    if len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
        raise IdentityBindingError("Malformed stable function identity digest")
    return BACKEND_PREFIX + digest


def _canonical_executable_semantics(program, stable_by_backend_symbol):
    """Canonicalize every executable CFG field by stable function identity."""
    try:
        functions = []
        seen = set()
        for fn in program.functions:
            identity = stable_by_backend_symbol.get(fn.name)
            if identity is None or identity in seen:
                raise IdentityBindingError("Unknown or duplicate executable Function identity")
            seen.add(identity)
            blocks = []
            block_ids = set()
            for block in sorted(fn.blocks, key=lambda item: item.block_id):
                if block.block_id in block_ids:
                    raise IdentityBindingError("Duplicate executable BasicBlock identity")
                block_ids.add(block.block_id)
                instructions = []
                for ins in block.instructions:
                    operand = ins.operand
                    if ins.opcode == "CALL":
                        if (type(operand) is not tuple or len(operand) != 2
                                or operand[0] not in stable_by_backend_symbol):
                            raise IdentityBindingError("Unknown executable CALL target")
                        operand = {"target_function_id": stable_by_backend_symbol[operand[0]],
                                   "argument_count": operand[1]}
                    instructions.append({"opcode": ins.opcode, "operand": operand})
                term = block.terminator
                term_operand = term.operand
                if term.opcode == "CALL":
                    if (type(term_operand) is not tuple or len(term_operand) != 2
                            or term_operand[0] not in stable_by_backend_symbol):
                        raise IdentityBindingError("Unknown executable terminator CALL target")
                    term_operand = {"target_function_id": stable_by_backend_symbol[term_operand[0]],
                                    "argument_count": term_operand[1]}
                blocks.append({
                    "block_id": block.block_id,
                    "instructions": instructions,
                    "terminator": {"opcode": term.opcode, "operand": term_operand},
                })
            functions.append({
                "stable_function_id": identity,
                "parameter_types": list(fn.parameter_types),
                "return_type": fn.return_type,
                "local_types": list(fn.local_types),
                "entry_block": fn.entry_block,
                "blocks": blocks,
            })
        if len(seen) != len(stable_by_backend_symbol):
            raise IdentityBindingError("Executable Function set is incomplete")
        entry_identity = stable_by_backend_symbol.get(program.entry)
        if entry_identity is None:
            raise IdentityBindingError("Executable entry Function has no stable identity")
        return _canonical({
            "schema": "ATOM.EXECUTABLE-SEMANTICS.V1",
            "version": 1,
            "program_version": program.version,
            "entry_function_id": entry_identity,
            "functions": sorted(functions, key=lambda item: item["stable_function_id"]),
        })
    except IdentityBindingError:
        raise
    except Exception as exc:
        raise IdentityBindingError(f"Malformed executable semantics: {exc}") from exc


def _walk_calls(value, path=()):
    """Yield (Call, local structural path) without depending on program order."""
    if isinstance(value, Call):
        yield value, path
        for index, arg in enumerate(value.arguments):
            yield from _walk_calls(arg, path + ("arguments", index))
        return
    if is_dataclass(value):
        for field in fields(value):
            if field.name == "span":
                continue
            child = getattr(value, field.name)
            if isinstance(child, (tuple, list)):
                for index, item in enumerate(child):
                    yield from _walk_calls(item, path + (field.name, index))
            elif is_dataclass(child):
                yield from _walk_calls(child, path + (field.name,))
    elif isinstance(value, (tuple, list)):
        for index, item in enumerate(value):
            yield from _walk_calls(item, path + (index,))


def analyze_source_identity(source: str, language: str = "en"):
    if language not in ("bn", "ar", "en"):
        raise IdentityBindingError("language must be explicitly bn, ar, or en")
    if type(source) is not str or not source.strip():
        raise IdentityBindingError("source must be non-empty text")
    try:
        _reject_foreign_reserved_words(source, language)
        program = parse_multilingual(source, language)
        check_program(program)
    except TypeCheckError as exc:
        raise IdentityBindingError(str(exc)) from exc
    except IdentityBindingError:
        raise
    except Exception as exc:
        raise IdentityBindingError(f"Source analysis failed: {exc}") from exc

    function_records = []
    id_by_name = {}
    seen_ids = set()
    for fn in program.functions:
        function_id = _function_identity(fn.name, fn.parameters)
        if fn.name in id_by_name or function_id in seen_ids:
            raise IdentityBindingError("Duplicate or colliding stable function identity")
        id_by_name[fn.name] = function_id
        seen_ids.add(function_id)
        function_records.append({
            "stable_function_id": function_id,
            "ast_function_node_id": "ATOM.AST.FN.V1:" + _sha(_canonical([function_id, "FunctionDeclaration"])),
            "source_qualified_name": fn.name,
            "backend_symbol": _backend_symbol(function_id),
            "parameter_type_ids": [TYPE_IDS[p.type_name.name] for p in fn.parameters],
            "return_type_id": TYPE_IDS[fn.return_type.name],
            "source_span": _span(fn.span),
        })

    occurrences = []
    for fn in program.functions:
        caller_id = id_by_name[fn.name]
        for call, path in _walk_calls(fn.body, ("body",)):
            target_id = id_by_name.get(call.function)
            if target_id is None:
                raise IdentityBindingError(f"Unknown call target {call.function!r}")
            occurrence_key = [caller_id, "Call", list(path)]
            occurrences.append({
                "occurrence_id": "ATOM.CALL.V1:" + _sha(_canonical(occurrence_key)),
                "caller_function_id": caller_id,
                "target_function_id": target_id,
                "argument_count": len(call.arguments),
                "structural_path": list(path),
                "source_span": _span(call.span),
            })
    occurrences.sort(key=lambda item: item["occurrence_id"])
    unique_edges = sorted({
        (item["caller_function_id"], item["target_function_id"])
        for item in occurrences
    })
    # Numeric graph vertices are temporary algorithm inputs only. The public
    # graph and every SCC result are converted back to stable string identities.
    stable_ids = sorted(seen_ids)
    graph_index = {identity: index for index, identity in enumerate(stable_ids)}
    indexed_edges = {
        (graph_index[a], graph_index[b]) for a, b in unique_edges
    }
    try:
        indexed_components = strongly_connected_components(len(stable_ids), indexed_edges)
    except GraphValidationError as exc:
        raise IdentityBindingError(str(exc)) from exc
    components = tuple(sorted(
        (tuple(sorted(stable_ids[index] for index in component))
         for component in indexed_components),
        key=lambda component: component,
    ))
    self_loops = {(a, b) for a, b in unique_edges if a == b}
    recursive = tuple(
        component for component in components
        if len(component) > 1 or any((node, node) in self_loops for node in component)
    )
    canonical_record = {
        "identity_schema": IDENTITY_SCHEMA,
        "identity_version": IDENTITY_VERSION,
        "module_id": MODULE_ID,
        "functions": [
            {key: value for key, value in item.items() if key != "source_span"}
            for item in sorted(function_records, key=lambda item: item["stable_function_id"])
        ],
        "call_occurrences": [
            {key: value for key, value in item.items() if key != "source_span"}
            for item in occurrences
        ],
        "unique_call_edges": [list(edge) for edge in unique_edges],
        "graph_components": [list(part) for part in components],
        "recursive_components": [list(part) for part in recursive],
    }
    canonical = _canonical(canonical_record)
    return {
        "program": program,
        "module_id": MODULE_ID,
        "functions": tuple(function_records),
        "function_names": tuple(fn.name for fn in program.functions),
        "id_by_name": id_by_name,
        "call_occurrences": tuple(occurrences),
        "call_edges": tuple(unique_edges),
        "graph_components": components,
        "recursive_components": recursive,
        "canonical": canonical,
        "semantic_digest": "ATOM.SEMANTIC.V09:" + _sha(canonical),
        "source_sha256": _sha(source.encode("utf-8")),
        "language": language,
    }


def rewrite_program_to_backend_symbols(program, id_by_name):
    """Rewrite only Function declarations and Call targets, never local names."""
    symbol_by_name = {
        name: _backend_symbol(identity) for name, identity in id_by_name.items()
    }

    def visit(value):
        if isinstance(value, Call):
            if value.function not in symbol_by_name:
                raise IdentityBindingError(f"Unknown call target {value.function!r}")
            return replace(value, function=symbol_by_name[value.function],
                           arguments=tuple(visit(arg) for arg in value.arguments))
        if is_dataclass(value):
            updates = {}
            for field in fields(value):
                if field.name == "span":
                    continue
                child = getattr(value, field.name)
                if isinstance(value, Function) and field.name == "name":
                    updates[field.name] = symbol_by_name[value.name]
                elif isinstance(child, tuple):
                    updates[field.name] = tuple(visit(item) for item in child)
                elif isinstance(child, list):
                    updates[field.name] = [visit(item) for item in child]
                elif is_dataclass(child):
                    updates[field.name] = visit(child)
            return replace(value, **updates) if updates else value
        return value

    return visit(program)


def _manifest_digest(manifest):
    payload = dict(manifest)
    payload.pop("manifest_sha256", None)
    return _sha(_canonical(payload))


def build_identity_manifest(analysis, cfg, mxbc: bytes, entry_function_id: str):
    by_symbol = {fn.name: index for index, fn in enumerate(cfg.functions)}
    if len(by_symbol) != len(cfg.functions):
        raise IdentityBindingError("Duplicate backend symbol in compiler CFG")
    functions = []
    for source_record in analysis["functions"]:
        record = dict(source_record)
        symbol = record["backend_symbol"]
        if symbol not in by_symbol:
            raise IdentityBindingError("Compiler CFG lost a stable backend symbol")
        record["backend_function_id"] = by_symbol[symbol]
        functions.append(record)
    stable_by_backend_symbol = {
        item["backend_symbol"]: item["stable_function_id"]
        for item in analysis["functions"]
    }
    executable_semantics = _canonical_executable_semantics(cfg, stable_by_backend_symbol)
    manifest = {
        "schema": MANIFEST_SCHEMA,
        "version": MANIFEST_VERSION,
        "identity_schema": IDENTITY_SCHEMA,
        "identity_version": IDENTITY_VERSION,
        "module_id": MODULE_ID,
        "entry_function_id": entry_function_id,
        "language": analysis["language"],
        "source_sha256": analysis["source_sha256"],
        "mxbc_sha256": _sha(mxbc),
        "executable_semantics_sha256": _sha(executable_semantics),
        "functions": sorted(functions, key=lambda item: item["stable_function_id"]),
        "call_occurrences": list(analysis["call_occurrences"]),
        "unique_call_edges": [list(edge) for edge in analysis["call_edges"]],
    }
    manifest["manifest_sha256"] = _manifest_digest(manifest)
    return manifest


def _strict_json_object(raw):
    def no_duplicates(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise IdentityBindingError("Duplicate JSON object key")
            result[key] = value
        return result
    try:
        value = json.loads(raw, object_pairs_hook=no_duplicates,
                           parse_constant=lambda token: (_ for _ in ()).throw(
                               IdentityBindingError("Non-finite JSON value")))
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError) as exc:
        raise IdentityBindingError("Malformed identity manifest JSON") from exc
    if type(value) is not dict:
        raise IdentityBindingError("Identity manifest must be an object")
    return value


def verify_identity_binding_v09(source: str, mxbc: bytes, manifest, *, language: str = "en", entry: str | None = None):
    """Independently decode MXBC and verify source->stable-ID->backend->CALL links."""
    raw_manifest = None
    if type(manifest) is bytes:
        raw_manifest = manifest
        manifest = _strict_json_object(manifest)
    elif type(manifest) is str:
        raw_manifest = manifest.encode("utf-8")
        manifest = _strict_json_object(raw_manifest)
    if type(manifest) is not dict:
        raise IdentityBindingError("Missing identity manifest")
    required = {
        "schema", "version", "identity_schema", "identity_version", "module_id",
        "entry_function_id", "language", "source_sha256", "mxbc_sha256",
        "executable_semantics_sha256", "functions", "call_occurrences",
        "unique_call_edges", "manifest_sha256",
    }
    if set(manifest) != required:
        raise IdentityBindingError("Unknown or missing identity manifest fields")
    if (manifest["schema"] != MANIFEST_SCHEMA or manifest["version"] != MANIFEST_VERSION
            or manifest["identity_schema"] != IDENTITY_SCHEMA
            or manifest["identity_version"] != IDENTITY_VERSION
            or manifest["module_id"] != MODULE_ID):
        raise IdentityBindingError("Unknown identity manifest schema/version/module")
    if raw_manifest is not None and raw_manifest != _canonical(manifest):
        raise IdentityBindingError("Identity manifest is not canonical JSON")
    if manifest["manifest_sha256"] != _manifest_digest(manifest):
        raise IdentityBindingError("Identity manifest digest mismatch")
    if manifest["language"] != language:
        raise IdentityBindingError("Build language context mismatch")
    analysis = analyze_source_identity(source, language)
    expected_entry_name = entry or analysis["function_names"][-1]
    if expected_entry_name not in analysis["id_by_name"]:
        raise IdentityBindingError("Unknown expected entry function")
    if manifest["entry_function_id"] != analysis["id_by_name"][expected_entry_name]:
        raise IdentityBindingError("Entry Function Identity differs from trusted build context")
    if manifest["source_sha256"] != _sha(source.encode("utf-8")):
        raise IdentityBindingError("Source digest mismatch")
    if type(mxbc) is not bytes or manifest["mxbc_sha256"] != _sha(mxbc):
        raise IdentityBindingError("MXBC artifact digest mismatch")
    try:
        decoded, _debug = decode_mxbc_v2(mxbc)
        canonical_reencoding = encode_mxbc_v2(decoded, debug_records=_debug)
        if canonical_reencoding != mxbc:
            raise IdentityBindingError("MXBC artifact is not its canonical re-encoding")
    except IdentityBindingError:
        raise
    except Exception as exc:
        raise IdentityBindingError(f"MXBC decode/verification failed: {exc}") from exc

    # Source AST lowering produces the expected executable form. The decoder
    # independently reconstructs the actual form from binary records.
    stable_by_backend_symbol = {
        item["backend_symbol"]: item["stable_function_id"]
        for item in analysis["functions"]
    }
    expected_backend_program = rewrite_program_to_backend_symbols(
        analysis["program"], analysis["id_by_name"]
    )
    expected_entry_symbol = _backend_symbol(manifest["entry_function_id"])
    try:
        expected_cfg = compile_cfg_v2(expected_backend_program, entry=expected_entry_symbol)
    except Exception as exc:
        raise IdentityBindingError(f"Source executable reconstruction failed: {exc}") from exc
    expected_executable = _canonical_executable_semantics(
        expected_cfg, stable_by_backend_symbol
    )
    actual_executable = _canonical_executable_semantics(
        decoded, stable_by_backend_symbol
    )
    expected_executable_digest = _sha(expected_executable)
    if manifest["executable_semantics_sha256"] != expected_executable_digest:
        raise IdentityBindingError("Manifest executable semantics digest mismatch")
    if actual_executable != expected_executable:
        raise IdentityBindingError("Decoded executable semantics differ from Source")

    expected_by_id = {item["stable_function_id"]: item for item in analysis["functions"]}
    if manifest["entry_function_id"] not in expected_by_id:
        raise IdentityBindingError("Unknown entry Function Identity")
    source_order_ids = [
        analysis["id_by_name"][fn.name] for fn in analysis["program"].functions
    ]
    source_order_index = {identity: index for index, identity in enumerate(source_order_ids)}
    manifest_functions = manifest["functions"]
    if type(manifest_functions) is not list or len(manifest_functions) != len(expected_by_id):
        raise IdentityBindingError("Function binding cardinality mismatch")
    if any(type(item) is not dict for item in manifest_functions):
        raise IdentityBindingError("Malformed function binding record")
    if manifest_functions != sorted(manifest_functions, key=lambda item: item.get("stable_function_id", "")):
        raise IdentityBindingError("Function binding records are not canonically sorted")
    ids, symbols, backend_ids = set(), set(), set()
    decoded_by_symbol = {fn.name: (index, fn) for index, fn in enumerate(decoded.functions)}
    if len(decoded_by_symbol) != len(decoded.functions):
        raise IdentityBindingError("Duplicate decoded backend symbol")
    bound_ids = {}
    for item in manifest_functions:
        if type(item) is not dict:
            raise IdentityBindingError("Malformed function binding record")
        if set(item) != {
            "stable_function_id", "ast_function_node_id", "source_qualified_name",
            "backend_symbol", "parameter_type_ids", "return_type_id", "source_span",
            "backend_function_id",
        }:
            raise IdentityBindingError("Unknown or missing function binding fields")
        identity = item.get("stable_function_id")
        if identity in ids or identity not in expected_by_id:
            raise IdentityBindingError("Duplicate or unknown stable function identity")
        ids.add(identity)
        expected = expected_by_id[identity]
        for key in ("ast_function_node_id", "source_qualified_name", "backend_symbol",
                    "parameter_type_ids", "return_type_id", "source_span"):
            if item.get(key) != expected[key]:
                raise IdentityBindingError(f"Function provenance mismatch: {key}")
        if item["backend_symbol"] != _backend_symbol(identity):
            raise IdentityBindingError("Backend symbol does not encode stable identity")
        symbol = item["backend_symbol"]
        if symbol in symbols or symbol not in decoded_by_symbol:
            raise IdentityBindingError("Duplicate or missing decoded backend symbol")
        symbols.add(symbol)
        backend_id = item.get("backend_function_id")
        if type(backend_id) is not int or not 0 <= backend_id < len(decoded.functions):
            raise IdentityBindingError("Invalid backend Function ID locator")
        if backend_id in backend_ids:
            raise IdentityBindingError("Duplicate backend Function ID locator")
        backend_ids.add(backend_id)
        if backend_id != source_order_index[identity]:
            raise IdentityBindingError("MXBC Function ID violates frozen source declaration order")
        decoded_index, fn = decoded_by_symbol[symbol]
        if decoded_index != backend_id:
            raise IdentityBindingError("Backend locator does not point to bound symbol")
        if (tuple(fn.parameter_types) != tuple(
                "Int" if typ == TYPE_IDS["Int"] else "Bool" for typ in item["parameter_type_ids"])
                or fn.return_type != ("Int" if item["return_type_id"] == TYPE_IDS["Int"] else "Bool")):
            raise IdentityBindingError("Decoded function ABI signature mismatch")
        bound_ids[symbol] = identity
    if ids != set(expected_by_id) or symbols != set(decoded_by_symbol):
        raise IdentityBindingError("Missing or unbound source/decoded function")
    if len(decoded.functions) != len(expected_by_id):
        raise IdentityBindingError("Decoded function cardinality mismatch")
    if decoded.entry != _backend_symbol(manifest["entry_function_id"]):
        raise IdentityBindingError("Decoded entry Function binding mismatch")

    expected_occurrences = Counter(
        (item["caller_function_id"], item["target_function_id"], item["argument_count"])
        for item in analysis["call_occurrences"]
    )
    decoded_occurrences = Counter()
    for caller in decoded.functions:
        caller_id = bound_ids.get(caller.name)
        if caller_id is None:
            raise IdentityBindingError("Unknown decoded caller identity")
        for block in caller.blocks:
            for ins in (*block.instructions, block.terminator):
                if ins.opcode != "CALL":
                    continue
                target_symbol, argc = ins.operand
                target_id = bound_ids.get(target_symbol)
                if target_id is None:
                    raise IdentityBindingError("CALL target has no stable identity binding")
                decoded_occurrences[(caller_id, target_id, argc)] += 1
    if decoded_occurrences != expected_occurrences:
        raise IdentityBindingError("Decoded CALL occurrence multiset differs from source")
    expected_edges = {
        (item["caller_function_id"], item["target_function_id"])
        for item in analysis["call_occurrences"]
    }
    manifest_edges = manifest["unique_call_edges"]
    try:
        normalized_manifest_edges = {tuple(edge) for edge in manifest_edges}
    except TypeError as exc:
        raise IdentityBindingError("Malformed unique call edge list") from exc
    expected_edge_list = [list(edge) for edge in sorted(expected_edges)]
    if (normalized_manifest_edges != expected_edges
            or len(manifest_edges) != len(expected_edges)
            or manifest_edges != expected_edge_list):
        raise IdentityBindingError("Unique graph edge set mismatch")
    if manifest["call_occurrences"] != list(analysis["call_occurrences"]):
        raise IdentityBindingError("Call occurrence provenance mismatch")
    return {
        "verified": True,
        "source_function_count": len(expected_by_id),
        "ast_call_occurrence_count": sum(expected_occurrences.values()),
        "decoded_call_occurrence_count": sum(decoded_occurrences.values()),
        "unique_graph_edge_count": len(expected_edges),
        "decoded_function_identities": tuple(sorted(bound_ids.values())),
        "decoded_call_edges": tuple(sorted(expected_edges)),
    }


@dataclass(frozen=True)
class V09CoreBuild:
    language: str
    semantic_model: dict
    semantic_digest: str
    typed_ir: dict
    typed_ir_digest: str
    source_sha256: str
    provenance: tuple
    provenance_digest: str
    verified_cfg: object
    source_map: tuple
    source_map_digest: str
    mxbc: bytes
    artifact_digest: str
    verification: str


@dataclass(frozen=True)
class SemanticIdentityV09:
    canonical: bytes
    semantic_digest: str
    provenance_digest: str
    identities: tuple
    call_edges: tuple
    function_names: tuple
    graph_components: tuple
    recursive_components: tuple
    call_occurrences: tuple


@dataclass(frozen=True)
class SemanticBuildV09:
    core_build: V09CoreBuild
    identity: SemanticIdentityV09
    recursion_policy: str
    graph_components: tuple
    recursive_components: tuple
    provenance_chain_digest: str
    identity_manifest: dict
    identity_manifest_bytes: bytes
    identity_manifest_sha256: str
    identity_binding_verified: bool


V09_RECURSION_POLICY = "ALLOW_BOUNDED_RECURSION_MXBC_V2"


def compile_source_v09(source: str, language: str = "en", entry: str | None = None):
    analysis = analyze_source_identity(source, language)
    selected_entry = entry or analysis["function_names"][-1]
    if selected_entry not in analysis["id_by_name"]:
        raise IdentityBindingError(f"Unknown entry function {selected_entry!r}")
    try:
        backend_program = rewrite_program_to_backend_symbols(
            analysis["program"], analysis["id_by_name"]
        )
        backend_entry = _backend_symbol(analysis["id_by_name"][selected_entry])
        cfg = compile_cfg_v2(backend_program, entry=backend_entry)
        mxbc = encode_mxbc_v2(cfg)
        decoded, _debug = decode_mxbc_v2(mxbc)
    except Exception as exc:
        raise IdentityBindingError(f"v0.9 backend compilation rejected: {exc}") from exc

    entry_function_id = analysis["id_by_name"][selected_entry]
    manifest = build_identity_manifest(analysis, cfg, mxbc, entry_function_id)
    manifest_bytes = _canonical(manifest)
    verification = verify_identity_binding_v09(source, mxbc, manifest_bytes, language=language, entry=selected_entry)
    function_records = list(analysis["functions"])
    nodes = [{
        "kind": "Call",
        "node_id": item["occurrence_id"],
        "path": item["structural_path"],
        "semantic": {"target_function_id": item["target_function_id"],
                     "caller_function_id": item["caller_function_id"]},
    } for item in analysis["call_occurrences"]]
    semantic_model = {
        "schema": "ATOM-SEMANTIC-MODEL-0.9",
        "module_id": MODULE_ID,
        "functions": function_records,
        "nodes": nodes,
        "call_occurrences": list(analysis["call_occurrences"]),
        "unique_call_edges": [list(edge) for edge in analysis["call_edges"]],
        "graph_components": [list(part) for part in analysis["graph_components"]],
    }
    typed_ir = {
        "schema": "ATOM-TYPED-CFG-0.9",
        "semantic_digest": analysis["semantic_digest"],
        "backend_symbols": sorted(fn.name for fn in cfg.functions),
    }
    typed_ir_digest = _sha(_canonical(typed_ir))
    core_build = V09CoreBuild(
        language=language,
        semantic_model=semantic_model,
        semantic_digest=analysis["semantic_digest"],
        typed_ir=typed_ir,
        typed_ir_digest=typed_ir_digest,
        source_sha256=analysis["source_sha256"],
        provenance=tuple(analysis["call_occurrences"]),
        provenance_digest=manifest["manifest_sha256"],
        verified_cfg=decoded,
        source_map=tuple(),
        source_map_digest=manifest["manifest_sha256"],
        mxbc=mxbc,
        artifact_digest=_sha(mxbc),
        verification="MXBC_V2_VERIFIED",
    )
    identities = tuple(
        ("Function", item["stable_function_id"])
        for item in sorted(analysis["functions"], key=lambda x: x["stable_function_id"])
    )
    identity = SemanticIdentityV09(
        canonical=analysis["canonical"],
        semantic_digest=analysis["semantic_digest"],
        provenance_digest=manifest["manifest_sha256"],
        identities=identities,
        call_edges=analysis["call_edges"],
        function_names=analysis["function_names"],
        graph_components=analysis["graph_components"],
        recursive_components=analysis["recursive_components"],
        call_occurrences=analysis["call_occurrences"],
    )
    return SemanticBuildV09(
        core_build=core_build,
        identity=identity,
        recursion_policy=V09_RECURSION_POLICY,
        graph_components=analysis["graph_components"],
        recursive_components=analysis["recursive_components"],
        provenance_chain_digest=manifest["manifest_sha256"],
        identity_manifest=manifest,
        identity_manifest_bytes=manifest_bytes,
        identity_manifest_sha256=manifest["manifest_sha256"],
        identity_binding_verified=verification["verified"],
    )


def execute_source_v09(source: str, language: str = "en",
                       entry: str | None = None, args=(), *,
                       max_call_depth: int = MAX_CALL_DEPTH,
                       max_steps: int = MAX_EXECUTED_INSTRUCTIONS):
    build = compile_source_v09(source, language, entry)
    result = run_mxbc_v2(
        build.core_build.mxbc, args=args,
        max_call_depth=max_call_depth, max_steps=max_steps,
    )
    return build, result
