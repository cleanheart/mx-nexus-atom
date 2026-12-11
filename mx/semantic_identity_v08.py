"""Versioned semantic identity and source provenance domains for ATOM v0.8.

This module is additive: v0.6 remains the authoritative parser/typechecker/backend.

Public error contract (frozen for v0.8):

* analyze_identity_v08 and compile_source_v08 raise SemanticIdentityError for
  every rejection, including recursion and malformed graph input.
* The graph module (mx.graph_hardening_v08) raises GraphValidationError for
  every malformed graph input. It never raises a built-in TypeError.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import unicodedata

from .semantic_core_v06 import analyze_source_v06

SCHEMA = "ATOM.SEMANTIC.IDENTITY"
VERSION = 1
DOMAINS = ("Program", "Function", "ASTNode", "Binding", "Scope", "Type", "CallEdge")
V08_RECURSION_POLICY = "REJECT_DIRECT_AND_INDIRECT_RECURSION_V08"


class SemanticIdentityError(ValueError):
    """Declared public error type of the v0.8 semantic identity entry points."""


def _validate_json(value, path="$"):
    if value is None or type(value) in (bool, int, str):
        if type(value) is str:
            if unicodedata.normalize("NFC", value) != value:
                raise SemanticIdentityError(f"non-NFC string at {path}")
            if any(0xD800 <= ord(ch) <= 0xDFFF for ch in value):
                raise SemanticIdentityError(f"surrogate code point at {path}")
        return
    if type(value) is list:
        for index, item in enumerate(value):
            _validate_json(item, f"{path}[{index}]")
        return
    if type(value) is dict:
        if any(type(key) is not str for key in value):
            raise SemanticIdentityError(f"non-string object key at {path}")
        for key in sorted(value):
            _validate_json(key, f"{path}.<key>")
            _validate_json(value[key], f"{path}.{key}")
        return
    raise SemanticIdentityError(f"unsupported canonical value {type(value).__name__} at {path}")


def canonical_serialize(record: dict, *, domain: str) -> bytes:
    if domain not in DOMAINS:
        raise SemanticIdentityError("unknown identity domain")
    if type(record) is not dict:
        raise SemanticIdentityError("canonical record must be an object")
    _validate_json(record)
    envelope = {"schema": SCHEMA, "version": VERSION, "domain": domain, "record": record}
    return json.dumps(envelope, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def canonical_deserialize(raw: bytes, *, domain: str) -> dict:
    if type(raw) is not bytes:
        raise SemanticIdentityError("canonical input must be bytes")
    def no_duplicates(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise SemanticIdentityError("duplicate JSON key")
            out[key] = value
        return out
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=no_duplicates,
                           parse_constant=lambda token: (_ for _ in ()).throw(
                               SemanticIdentityError("non-finite JSON number")))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SemanticIdentityError("invalid canonical JSON") from exc
    if type(value) is not dict or set(value) != {"schema", "version", "domain", "record"}:
        raise SemanticIdentityError("invalid canonical envelope")
    if value["schema"] != SCHEMA or value["version"] != VERSION or value["domain"] != domain:
        raise SemanticIdentityError("schema/version/domain mismatch")
    canonical = canonical_serialize(value["record"], domain=domain)
    if canonical != raw:
        raise SemanticIdentityError("record is valid JSON but not canonical serialization")
    return value["record"]


def domain_digest(domain: str, record: dict) -> str:
    raw = canonical_serialize(record, domain=domain)
    return "ATOM.ID.V1." + domain.upper() + ":" + hashlib.sha256(raw).hexdigest()


def enforce_recursion_policy_v08(vertex_count: int, edges):
    """Apply the v0.8 recursion policy to a call graph.

    Returns the strongly connected components of an accepted (acyclic) graph.
    Direct and indirect recursion are rejected. Malformed graph input is
    rejected as well; both cases raise the declared public error type
    SemanticIdentityError, so the entry points keep one deterministic contract.
    """
    from .graph_hardening_v08 import reject_recursive_graph, GraphValidationError
    try:
        return reject_recursive_graph(vertex_count, edges)
    except GraphValidationError as exc:
        raise SemanticIdentityError(str(exc)) from exc


@dataclass(frozen=True)
class SemanticIdentityV08:
    canonical: bytes
    semantic_digest: str
    provenance_digest: str
    identities: tuple[tuple[str, str], ...]
    call_edges: tuple[tuple[int, int], ...]
    function_count: int = 0


def analyze_identity_v08(source: str, language: str = "en") -> SemanticIdentityV08:
    core = analyze_source_v06(source, language)
    model = core["semantic_model"]
    names = tuple(fn.name for fn in core["program"].functions)
    ordinal = {name: index for index, name in enumerate(names)}
    edges = set()
    def walk(value):
        from .ast_v2 import Call
        if isinstance(value, Call):
            if value.function in ordinal:
                edges.add((current_function[0], ordinal[value.function]))
            for argument in value.arguments:
                walk(argument)
        elif hasattr(value, "__dataclass_fields__"):
            for field in value.__dataclass_fields__:
                walk(getattr(value, field))
        elif isinstance(value, (tuple, list)):
            for item in value:
                walk(item)
    for index, function in enumerate(core["program"].functions):
        current_function = [index]
        walk(function.body)
    enforce_recursion_policy_v08(len(names), edges)
    edge_records = [{"caller": a, "callee": b} for a, b in sorted(edges)]
    entities = []
    function_ids = [item["function_id"] for item in model["functions"]]
    entities.append(("Program", domain_digest("Program", {"functions": function_ids})))
    entities.extend(("Function", domain_digest("Function", item)) for item in model["functions"])
    entities.extend(("ASTNode", domain_digest("ASTNode", item)) for item in model["nodes"])
    entities.extend(("Binding", domain_digest("Binding", item)) for item in model["bindings"])
    entities.extend(("Scope", domain_digest("Scope", item)) for item in model["scopes"])
    entities.extend(("Type", domain_digest("Type", item)) for item in model["types"])
    entities.extend(("CallEdge", domain_digest("CallEdge", item)) for item in edge_records)
    semantic_record = {
        "semantic_model": model,
        "call_edges": edge_records,
        "identity_domains": [{"domain": domain, "identity": identity}
                             for domain, identity in entities],
    }
    canonical = canonical_serialize(semantic_record, domain="Program")
    semantic_digest = "ATOM.SEMANTIC.V1:" + hashlib.sha256(canonical).hexdigest()
    provenance_record = {
        "source_sha256": core["source_sha256"],
        "language": language,
        "provenance": list(core["provenance"]),
    }
    provenance_digest = "ATOM.PROVENANCE.V1:" + hashlib.sha256(
        canonical_serialize(provenance_record, domain="Program")
    ).hexdigest()
    return SemanticIdentityV08(canonical, semantic_digest, provenance_digest,
                               tuple(entities), tuple(sorted(edges)), len(names))


@dataclass(frozen=True)
class SemanticBuildV08:
    core_build: object
    identity: SemanticIdentityV08
    recursion_policy: str = V08_RECURSION_POLICY
    graph_components: tuple = ()


def compile_source_v08(source: str, language: str = "en", entry: str | None = None) -> SemanticBuildV08:
    """v0.8 compiler entry point.

    Frozen step order:

    1. semantic identity analysis (canonical record, domain-separated digests),
    2. recursion policy enforcement through the iterative SCC guard, executed
       by this entry point itself and always before any artifact is emitted,
    3. artifact emission through the unchanged v0.6 backend.

    Every rejection raises the declared public error type SemanticIdentityError.
    """
    identity = analyze_identity_v08(source, language)
    components = enforce_recursion_policy_v08(identity.function_count, identity.call_edges)
    from .semantic_core_v06 import compile_source_v06
    build = compile_source_v06(source, language, entry)
    result = SemanticBuildV08(core_build=build, identity=identity,
                              graph_components=tuple(components))
    verify_provenance_chain_v08(result)
    return result


def execute_source_v08(source: str, language: str = "en", entry: str | None = None, args=()):
    """Compile through the v0.8 entry point and execute on the unchanged MXBC v2 VM."""
    from .runtime_mxbc_v2 import run_mxbc_v2
    build = compile_source_v08(source, language, entry)
    result = run_mxbc_v2(build.core_build.mxbc, args=args)
    return build, result


def _chain_digest(prefix: str, value) -> str:
    import json
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    return prefix + hashlib.sha256(payload).hexdigest()


def verify_provenance_chain_v08(build) -> str:
    """Verify Source→AST→Semantic→Typed-IR→CFG→MXBC links for one v0.8 build.

    This is an additive audit gate. It does not change the v0.6 compiler,
    bytecode encoding, VM, or frozen MXBC v2 contract. Any mismatch fails
    closed with SemanticIdentityError. Returns a deterministic chain digest.
    """
    from .bytecode_v2 import decode_mxbc_v2
    from .control_flow_v2 import verify_cfg

    core = getattr(build, "core_build", build)
    try:
        # Authenticate the exact artifact bytes before downstream provenance
        # decoding or acceptance checks.
        mxbc = core.mxbc
        if type(mxbc) is not bytes:
            raise SemanticIdentityError("missing or malformed MXBC bytes")
        artifact_digest = core.artifact_digest
        if (type(artifact_digest) is not str or len(artifact_digest) != 64
                or any(character not in "0123456789abcdef" for character in artifact_digest)):
            raise SemanticIdentityError("malformed artifact digest")
        mxbc_sha256 = hashlib.sha256(mxbc).hexdigest()
        if mxbc_sha256 != artifact_digest:
            raise SemanticIdentityError("MXBC artifact digest mismatch")

        model = core.semantic_model
        typed_ir = core.typed_ir
        nodes = model["nodes"]
        functions = model["functions"]
        types = model["types"]
        provenance = tuple(core.provenance)
        source_map = tuple(core.source_map)
        if core.verification != "MXBC_V2_VERIFIED":
            raise SemanticIdentityError("MXBC artifact is not verified")
        if type(model) is not dict or type(typed_ir) is not dict:
            raise SemanticIdentityError("missing semantic or typed-IR metadata")
        if typed_ir.get("schema") != "ATOM-TYPED-IR-0.6":
            raise SemanticIdentityError("typed-IR schema mismatch")
        if typed_ir.get("semantic_digest") != core.semantic_digest:
            raise SemanticIdentityError("typed-IR semantic digest mismatch")
        if typed_ir.get("functions") != functions or typed_ir.get("types") != types:
            raise SemanticIdentityError("typed-IR entities differ from semantic model")
        if _chain_digest("ATOM.SEM.V06:", model) != core.semantic_digest:
            raise SemanticIdentityError("semantic model digest mismatch")
        if _chain_digest("ATOM.TYPED.IR.V06:", typed_ir) != core.typed_ir_digest:
            raise SemanticIdentityError("typed-IR digest mismatch")

        node_ids = [item["node_id"] for item in nodes]
        if any(type(node_id) is not str or not node_id for node_id in node_ids):
            raise SemanticIdentityError("invalid AST node identity")
        if len(set(node_ids)) != len(node_ids):
            raise SemanticIdentityError("duplicate AST node identity")
        node_id_set = set(node_ids)
        span_by_node = {}
        for item in provenance:
            if "node_id" not in item:
                continue
            node_id = item["node_id"]
            if node_id not in node_id_set or node_id in span_by_node:
                raise SemanticIdentityError("orphan or duplicate AST provenance record")
            span_by_node[node_id] = item.get("span")
        if set(span_by_node) != node_id_set:
            raise SemanticIdentityError("AST node is missing source provenance")
        if model.get("program_node_id") not in node_id_set:
            raise SemanticIdentityError("program root has no AST identity")
        provenance_payload = {
            "source_sha256": core.source_sha256,
            "language": core.language,
            "locations": list(provenance),
        }
        if _chain_digest("ATOM.PROVENANCE.V06:", provenance_payload) != core.provenance_digest:
            raise SemanticIdentityError("source provenance digest mismatch")

        decoded, _debug = decode_mxbc_v2(core.mxbc)
        if not verify_cfg(decoded):
            raise SemanticIdentityError("decoded CFG verification failed")
        if decoded != core.verified_cfg:
            raise SemanticIdentityError("verified CFG differs from decoded MXBC")
        if len(functions) != len(decoded.functions):
            raise SemanticIdentityError("semantic/CFG function cardinality mismatch")

        expected = []
        global_index = 0
        for function_index, function in enumerate(decoded.functions):
            function_id = functions[function_index]["function_id"]
            for block in sorted(function.blocks, key=lambda item: item.block_id):
                instructions = list(block.instructions) + [block.terminator]
                for instruction_index, instruction in enumerate(instructions):
                    expected.append((function_index, function_id, block.block_id,
                                     instruction_index,
                                     instruction_index == len(block.instructions),
                                     global_index, instruction.opcode))
                    global_index += 1
        if len(source_map) != len(expected):
            raise SemanticIdentityError("source-map/MXBC instruction cardinality mismatch")
        seen_mxbc = set()
        normalized_entries = []
        for mapping, wanted in zip(source_map, expected):
            if type(mapping) is not dict:
                raise SemanticIdentityError("malformed source-map entry")
            (function_index, function_id, block_id, instruction_index,
             is_terminator, mxbc_index, opcode) = wanted
            actual = (mapping.get("function_index"), mapping.get("function_id"),
                      mapping.get("block_id"), mapping.get("instruction_index"),
                      mapping.get("is_terminator"), mapping.get("mxbc_instruction_index"),
                      mapping.get("opcode"))
            if actual != wanted:
                raise SemanticIdentityError("source-map location/opcode does not match MXBC")
            if mxbc_index in seen_mxbc:
                raise SemanticIdentityError("duplicate MXBC instruction provenance")
            seen_mxbc.add(mxbc_index)
            node_id = mapping.get("node_id")
            if node_id not in node_id_set:
                raise SemanticIdentityError("source-map node is absent from AST")
            if mapping.get("source_span") != span_by_node[node_id]:
                raise SemanticIdentityError("source-map span does not match AST provenance")
            normalized_entries.append(mapping)
        source_map_payload = {
            "source_sha256": core.source_sha256,
            "artifact_digest": core.artifact_digest,
            "entries": normalized_entries,
        }
        if _chain_digest("ATOM.CFG.SOURCE.MAP.V06:", source_map_payload) != core.source_map_digest:
            raise SemanticIdentityError("source-map digest mismatch")
        chain_record = {
            "source_sha256": core.source_sha256,
            "semantic_digest": core.semantic_digest,
            "typed_ir_digest": core.typed_ir_digest,
            "provenance_digest": core.provenance_digest,
            "source_map_digest": core.source_map_digest,
            "artifact_digest": core.artifact_digest,
            "mxbc_sha256": mxbc_sha256,
            "instruction_count": len(expected),
        }
        return _chain_digest("ATOM.PROVENANCE.CHAIN.V08:", chain_record)
    except SemanticIdentityError:
        raise
    except Exception as exc:
        raise SemanticIdentityError(f"provenance chain validation failed: {exc}") from exc
