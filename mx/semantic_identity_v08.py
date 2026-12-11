"""Versioned semantic identity and source provenance domains for ATOM v0.8.

This module is additive: v0.6 remains the authoritative parser/typechecker/backend.

Public error contract (frozen for v0.8):

* analyze_identity_v08 and compile_source_v08 raise SemanticIdentityError for
  every rejection, including SemanticCoreV06Error from the v0.6 backend and
  malformed graph input. A backend rejection surfaces as SemanticBackendError,
  a subclass of both SemanticIdentityError and SemanticCoreV06Error, so callers
  of either contract observe it.
* The graph module (mx.graph_hardening_v08) raises GraphValidationError for
  every malformed graph input. It never raises a built-in TypeError.

Emission/gate order: the v0.6 backend emits the MXBC, its verified CFG and its
source map before the v0.8 provenance gate runs. The v0.8 digest gate is
therefore post-emission defense-in-depth, not a pre-emission check: it rejects
forged or tampered emitted artifacts and binds build.identity to the exact
artifact, but it cannot prevent the v0.6 backend from having emitted bytes.
compile_source_v08 returns a build only after the gate passes; a rejection
raises SemanticIdentityError and returns no build.

Security limitation: SHA-256 digests establish content integrity and internal
consistency, not authorship or authenticity. This module has no trusted
external build anchor or cryptographic signature. A party able to replace the
entire build, source and every dependent digest can construct a new internally
consistent build; consumers requiring authenticity must verify an external
trusted anchor/signature outside this module.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import hashlib
import hmac
import json
import unicodedata

from .semantic_core_v06 import SemanticCoreV06Error, analyze_source_v06

SCHEMA = "ATOM.SEMANTIC.IDENTITY"
VERSION = 1
DOMAINS = ("Program", "Function", "ASTNode", "Binding", "Scope", "Type", "CallEdge")
V08_RECURSION_POLICY = "REJECT_DIRECT_AND_INDIRECT_RECURSION_V08"


class SemanticIdentityError(ValueError):
    """Declared public error type of the v0.8 semantic identity entry points."""


class SemanticBackendError(SemanticIdentityError, SemanticCoreV06Error):
    """A v0.6 backend rejection surfaced through a v0.8 entry point.

    It subclasses both the declared v0.8 public error and the v0.6 backend
    error, so callers of either contract observe the rejection. The entry
    points still raise the declared SemanticIdentityError type (this is a
    subclass); the dual inheritance preserves compatibility with callers that
    catch the v0.6 core error directly.
    """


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
    """Semantic/provenance identity, optionally bound to the emitted artifact.

    ``canonical`` and ``semantic_digest`` cover the semantic model, call edges
    and domain-separated entity identities. ``provenance_digest`` covers the
    source sha256, language and provenance locations. ``artifact_digest`` and
    ``source_map_digest`` are populated by compile_source_v08 after emission so
    the identity binds the exact MXBC/source map that was produced; they stay
    empty for identities produced by analyze_identity_v08 alone (pre-emission).
    """

    canonical: bytes
    semantic_digest: str
    provenance_digest: str
    identities: tuple[tuple[str, str], ...]
    call_edges: tuple[tuple[int, int], ...]
    function_count: int = 0
    artifact_digest: str = ""
    source_map_digest: str = ""


def analyze_identity_v08(source: str, language: str = "en") -> SemanticIdentityV08:
    try:
        core = analyze_source_v06(source, language)
    except SemanticCoreV06Error as exc:
        raise SemanticBackendError(str(exc)) from exc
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
    """A verified v0.8 build.

    ``core_build`` is the unchanged v0.6 artifact set (semantic model, typed
    IR, provenance, verified CFG, source map, MXBC and their digests).
    ``identity`` is the pre-emission semantic/provenance identity bound by
    compile_source_v08 to the emitted artifact through ``artifact_digest`` and
    ``source_map_digest``. ``provenance_chain_digest`` is the deterministic
    digest returned by verify_provenance_chain_v08 over the full chain.
    """

    core_build: object
    identity: SemanticIdentityV08
    recursion_policy: str = V08_RECURSION_POLICY
    graph_components: tuple = ()
    provenance_chain_digest: str = ""
    # Exact UTF-8 source is retained so verification can independently rebuild
    # the semantic model, CFG, branch/jump edges, source map and emitted bytes.
    source: str = ""
    # Source-level entry selector; decoded CFG function IDs are normalized
    # internal names and must not be passed back as source identifiers.
    entry: str | None = None


def _model_identity_entities(model: dict) -> tuple[tuple[str, str], ...]:
    """Rebuild the non-call-edge domain entities for a semantic model."""
    function_ids = [item["function_id"] for item in model["functions"]]
    entities = [("Program", domain_digest("Program", {"functions": function_ids}))]
    entities.extend(("Function", domain_digest("Function", item)) for item in model["functions"])
    entities.extend(("ASTNode", domain_digest("ASTNode", item)) for item in model["nodes"])
    entities.extend(("Binding", domain_digest("Binding", item)) for item in model["bindings"])
    entities.extend(("Scope", domain_digest("Scope", item)) for item in model["scopes"])
    entities.extend(("Type", domain_digest("Type", item)) for item in model["types"])
    return tuple(entities)


def _verify_identity_binding(build, core) -> None:
    """Verify that build.identity corresponds to the verified core.

    Checks the canonical semantic model, the domain-separated entity identities
    (including call edges), the function count, and the provenance digest. When
    compile_source_v08 has populated them, also checks the emitted MXBC and
    source-map digests, so a core that is internally consistent but not tied to
    the build identity/source is rejected.
    """
    identity = getattr(build, "identity", None)
    if identity is None:
        raise SemanticIdentityError("build is missing its semantic identity")
    if identity.function_count != len(core.semantic_model["functions"]):
        raise SemanticIdentityError("build identity function count does not match core")
    try:
        record = canonical_deserialize(identity.canonical, domain="Program")
        model = core.semantic_model
        edge_records = [{"caller": caller, "callee": callee}
                        for caller, callee in sorted(identity.call_edges)]
        expected_entities = _model_identity_entities(model) + tuple(
            ("CallEdge", domain_digest("CallEdge", item)) for item in edge_records
        )
        semantic_record = {
            "semantic_model": core.semantic_model,
            "call_edges": edge_records,
            "identity_domains": [{"domain": domain, "identity": identity_value}
                                 for domain, identity_value in identity.identities],
        }
        expected_semantic_digest = "ATOM.SEMANTIC.V1:" + hashlib.sha256(
            canonical_serialize(semantic_record, domain="Program")).hexdigest()
        provenance_record = {
            "source_sha256": core.source_sha256,
            "language": core.language,
            "provenance": list(core.provenance),
        }
        expected_provenance_digest = "ATOM.PROVENANCE.V1:" + hashlib.sha256(
            canonical_serialize(provenance_record, domain="Program")).hexdigest()
    except SemanticIdentityError:
        raise
    except (KeyError, TypeError) as exc:
        raise SemanticIdentityError("semantic model is missing required entity lists") from exc
    if record.get("semantic_model") != core.semantic_model:
        raise SemanticIdentityError("build identity semantic model does not match core semantic model")
    if tuple(identity.identities) != expected_entities:
        raise SemanticIdentityError("build identity domains do not match core semantic model")
    if record.get("call_edges") != edge_records:
        raise SemanticIdentityError("build identity call edges do not match its domain list")
    if record.get("identity_domains") != [{"domain": domain, "identity": identity_value}
                                         for domain, identity_value in identity.identities]:
        raise SemanticIdentityError("build identity domain list is inconsistent with its canonical record")
    # The canonical record must be exactly the record whose digest is bound;
    # accepting extra or omitted fields would leave part of the serialized
    # identity outside the semantic-digest comparison.
    if record != semantic_record:
        raise SemanticIdentityError(
            "build identity canonical semantic record does not match the verified core"
        )
    # Bind the stored identity digests to the independently reconstructed
    # semantic and source-provenance records.  Recomputing the outer chain
    # digest cannot make a forged identity digest valid.
    if (type(identity.semantic_digest) is not str
            or not hmac.compare_digest(identity.semantic_digest, expected_semantic_digest)):
        raise SemanticIdentityError("build identity semantic digest mismatch")
    if (type(identity.provenance_digest) is not str
            or not hmac.compare_digest(identity.provenance_digest, expected_provenance_digest)):
        raise SemanticIdentityError("build identity provenance digest mismatch")
    # These are required security bindings, not optional metadata.  An
    # analyze_identity_v08 result is pre-emission and cannot authorize a build.
    artifact_digest = identity.artifact_digest
    if (type(artifact_digest) is not str or len(artifact_digest) != 64
            or any(character not in "0123456789abcdef" for character in artifact_digest)):
        raise SemanticIdentityError(
            "build identity missing or malformed required artifact_digest"
        )
    source_map_digest = identity.source_map_digest
    source_map_prefix = "ATOM.CFG.SOURCE.MAP.V06:"
    source_map_hex = (
        source_map_digest[len(source_map_prefix):]
        if type(source_map_digest) is str
        and source_map_digest.startswith(source_map_prefix) else ""
    )
    if (len(source_map_hex) != 64
            or any(character not in "0123456789abcdef" for character in source_map_hex)):
        raise SemanticIdentityError(
            "build identity missing or malformed required source_map_digest"
        )
    if identity.artifact_digest != core.artifact_digest:
        raise SemanticIdentityError("build identity artifact digest does not match core MXBC")
    if identity.source_map_digest != core.source_map_digest:
        raise SemanticIdentityError("build identity source-map digest does not match core source map")


def _compute_provenance_chain_digest_v08(build):
    """Compute the deterministic chain digest without checking the emitted core.

    ``compile_source_v08`` uses this before the public verifier so the build
    can carry a digest and the public verifier remains a single observable
    post-emission gate.  This helper deliberately does not authenticate the
    core; :func:`verify_provenance_chain_v08` still performs every integrity
    and identity check before accepting the build.
    """
    from .bytecode_v2 import decode_mxbc_v2

    core = build.core_build
    decoded, _ = decode_mxbc_v2(core.mxbc)
    expected = []
    instruction_by_index = {}
    global_index = 0
    for function_index, function in enumerate(decoded.functions):
        function_id = core.semantic_model["functions"][function_index]["function_id"]
        for block in sorted(function.blocks, key=lambda item: item.block_id):
            instructions = list(block.instructions) + [block.terminator]
            for instruction_index, instruction in enumerate(instructions):
                expected.append((
                    function_index, function_id, block.block_id,
                    instruction_index,
                    instruction_index == len(block.instructions),
                    global_index, instruction.opcode,
                ))
                instruction_by_index[global_index] = instruction
                global_index += 1
    mxbc_sha256 = hashlib.sha256(core.mxbc).hexdigest()
    chain_record = {
        "source_sha256": core.source_sha256,
        "semantic_digest": core.semantic_digest,
        "identity_semantic_digest": build.identity.semantic_digest,
        "typed_ir_digest": core.typed_ir_digest,
        "provenance_digest": core.provenance_digest,
        "identity_provenance_digest": build.identity.provenance_digest,
        "source_map_digest": core.source_map_digest,
        "artifact_digest": core.artifact_digest,
        "identity_artifact_digest": build.identity.artifact_digest,
        "mxbc_sha256": mxbc_sha256,
        "instruction_count": len(expected),
    }
    return _chain_digest("ATOM.PROVENANCE.CHAIN.V08:", chain_record)


def compile_source_v08(source: str, language: str = "en", entry: str | None = None) -> SemanticBuildV08:
    """Compile source through the v0.8 identity and provenance gate.

    Frozen step order:

    1. semantic identity analysis (canonical record, domain-separated digests),
    2. recursion policy enforcement through the iterative SCC guard, executed
       by this entry point itself and always before any artifact is emitted,
    3. artifact emission through the unchanged v0.6 backend. The v0.6 backend
       emits the MXBC, its verified CFG and its source map before the v0.8
       gate runs,
    4. the v0.8 provenance/digest gate, which runs AFTER emission. It is
       post-emission defense-in-depth, not a pre-emission check: it rejects
       forged or tampered emitted artifacts and binds build.identity (including
       the emitted artifact/source-map digests) to the exact core, but it
       cannot prevent the v0.6 backend from having emitted bytes. A build is
       returned only after the gate passes; otherwise SemanticIdentityError is
       raised and no build is returned.

    The returned build stores the deterministic provenance_chain_digest produced
    by verify_provenance_chain_v08. Every rejection raises the declared public
    error type SemanticIdentityError, including SemanticCoreV06Error from the
    v0.6 backend and malformed graph input.
    """
    identity = analyze_identity_v08(source, language)
    components = enforce_recursion_policy_v08(identity.function_count, identity.call_edges)
    try:
        from .semantic_core_v06 import compile_source_v06
        build = compile_source_v06(source, language, entry)
        bound_identity = replace(
            identity,
            artifact_digest=build.artifact_digest,
            source_map_digest=build.source_map_digest,
        )
        result = SemanticBuildV08(
            core_build=build, identity=bound_identity,
            graph_components=tuple(components), source=source, entry=entry,
        )
        try:
            chain_digest = _compute_provenance_chain_digest_v08(result)
        except Exception:
            chain_digest = ""
        result = replace(result, provenance_chain_digest=chain_digest)
        verify_provenance_chain_v08(result)
        return result
    except SemanticCoreV06Error as exc:
        raise SemanticBackendError(str(exc)) from exc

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


def verify_provenance_chain_v08(build, *, require_stored_digest: bool = True) -> str:
    """Verify Source→AST→Semantic→Typed-IR→CFG→MXBC links for one v0.8 build.

    The check is layered and fails closed with SemanticIdentityError:

    1. Core self-consistency: the MXBC bytes hash to ``artifact_digest``; the
       semantic, typed-IR, provenance and source-map digests match their
       records; the decoded CFG equals ``verified_cfg``; and the source map
       covers every decoded MXBC instruction with the exact function/block/
       instruction position, terminator flag, opcode, AST node and provenance
       span. Constant instructions must also match their AST literal node's
       semantic value, so an MXBC cannot be re-emitted with a different
       constant while keeping the rest of the core internally consistent.
    2. Build-identity binding: ``build.identity.canonical`` carries the same
       semantic model, domain entities, call edges and provenance digest as
       the core; when populated by compile_source_v08,
       ``identity.artifact_digest``/``identity.source_map_digest`` equal the
       core's. An internally consistent core that is not tied to the build
       identity/source is therefore rejected.
    3. Stored chain digest: ``build.provenance_chain_digest`` equals the digest
       recomputed over the full chain, including the identity digests and the
       MXBC sha256. A core swapped into a build without rebinding the identity
       or the stored chain digest is rejected.

    The v0.6 backend emits the MXBC before this gate runs; the gate is
    post-emission defense-in-depth, not a pre-emission check. It does not change
    the v0.6 compiler, bytecode encoding, VM, or frozen MXBC v2 contract.
    Returns the deterministic chain digest. The retained original source
    is recompiled through the v0.6 source-to-CFG path and compared with the
    emitted core, binding BRANCH/JUMP targets and CFG edges to source
    semantics. Set ``require_stored_digest=False`` only for the pre-store
    check inside compile_source_v08.

    SHA-256 is an integrity mechanism, not an authenticity mechanism. No
    trusted external anchor or signature is provided by this architecture.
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
        if type(model) is not dict or type(typed_ir) is not dict:
            raise SemanticIdentityError("missing semantic or typed-IR metadata")
        nodes = model["nodes"]
        functions = model["functions"]
        types = model["types"]
        if type(nodes) not in (list, tuple) or type(functions) not in (list, tuple) \
                or type(types) not in (list, tuple):
            raise SemanticIdentityError("semantic model entity lists are malformed")
        if core.provenance is None or core.source_map is None:
            raise SemanticIdentityError("missing provenance or source map")
        if type(core.provenance) not in (list, tuple) or type(core.source_map) not in (list, tuple):
            raise SemanticIdentityError("missing or malformed provenance or source map")
        provenance = tuple(core.provenance)
        source_map = tuple(core.source_map)
        if core.verification != "MXBC_V2_VERIFIED":
            raise SemanticIdentityError("MXBC artifact is not verified")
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
        nodes_by_id = {item["node_id"]: item for item in nodes}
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
        instruction_by_index = {}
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
                    instruction_by_index[global_index] = instruction
                    global_index += 1
        if len(source_map) != len(expected):
            raise SemanticIdentityError("source-map/MXBC instruction cardinality mismatch")
        seen_mxbc = set()
        normalized_entries = []
        constant_kinds = {"CONST_INT": "IntLiteral", "CONST_BOOL": "BoolLiteral"}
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
            # Bind emitted constants to the AST literal semantics they claim.
            instruction = instruction_by_index[mxbc_index]
            if opcode in constant_kinds:
                node = nodes_by_id[node_id]
                if node.get("kind") != constant_kinds[opcode]:
                    raise SemanticIdentityError("source-map constant node kind does not match MXBC opcode")
                if node.get("semantic", {}).get("value") != instruction.operand:
                    raise SemanticIdentityError("MXBC constant does not match AST literal value")
            normalized_entries.append(mapping)
        source_map_payload = {
            "source_sha256": core.source_sha256,
            "artifact_digest": core.artifact_digest,
            "entries": normalized_entries,
        }
        if _chain_digest("ATOM.CFG.SOURCE.MAP.V06:", source_map_payload) != core.source_map_digest:
            raise SemanticIdentityError("source-map digest mismatch")
        _verify_identity_binding(build, core)

        # Rebuild the complete source-to-CFG path from the retained source.
        # This binds branch/jump targets and their predecessor/successor
        # semantics to the source program, not merely to a self-consistent CFG
        # and a recomputable source-map digest.
        source = getattr(build, "source", None)
        if type(source) is not str or not source:
            raise SemanticIdentityError("missing original source for CFG semantic binding")
        if hashlib.sha256(source.encode("utf-8")).hexdigest() != core.source_sha256:
            raise SemanticIdentityError("original source digest does not match core source")
        from .semantic_core_v06 import compile_source_v06
        entry = getattr(build, "entry", None)
        if entry is not None and type(entry) is not str:
            raise SemanticIdentityError("malformed source-level entry selector")
        rebuilt = compile_source_v06(source, core.language, entry)
        rebuilt_core = rebuilt
        semantic_fields = (
            "semantic_model", "typed_ir", "provenance", "verified_cfg",
            "source_map", "source_map_digest", "mxbc", "artifact_digest",
            "source_sha256", "semantic_digest", "typed_ir_digest",
            "provenance_digest",
        )
        for field_name in semantic_fields:
            if getattr(rebuilt_core, field_name) != getattr(core, field_name):
                raise SemanticIdentityError(
                    f"source semantic rebuild mismatch for {field_name}"
                )
        chain_record = {
            "source_sha256": core.source_sha256,
            "semantic_digest": core.semantic_digest,
            "identity_semantic_digest": build.identity.semantic_digest,
            "typed_ir_digest": core.typed_ir_digest,
            "provenance_digest": core.provenance_digest,
            "identity_provenance_digest": build.identity.provenance_digest,
            "source_map_digest": core.source_map_digest,
            "artifact_digest": core.artifact_digest,
            "identity_artifact_digest": build.identity.artifact_digest,
            "mxbc_sha256": mxbc_sha256,
            "instruction_count": len(expected),
        }
        computed = _chain_digest("ATOM.PROVENANCE.CHAIN.V08:", chain_record)
        if require_stored_digest:
            stored = getattr(build, "provenance_chain_digest", "")
            if type(stored) is not str or not stored:
                raise SemanticIdentityError("missing stored provenance chain digest")
            if not hmac.compare_digest(stored, computed):
                raise SemanticIdentityError(
                    "provenance chain digest mismatch: core does not match the verified build identity"
                )
        return computed
    except SemanticIdentityError:
        raise
    except Exception as exc:
        raise SemanticIdentityError(f"provenance chain validation failed: {exc}") from exc
