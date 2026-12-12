"""ATOM v0.9 compiler entry with bounded recursive function calls.

V0.8 remains unchanged and continues to reject recursive call graphs. V0.9
reuses the verified v0.6 compiler/MXBC v2 backend and the existing VM limits;
it adds a versioned semantic entry that accepts recursive SCCs while
validating the complete call graph and Source-to-MXBC provenance.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib

from .semantic_core_v06 import analyze_source_v06, compile_source_v06, SemanticCoreV06Error
from .graph_hardening_v08 import strongly_connected_components, GraphValidationError
from .semantic_identity_v08 import (
    SemanticIdentityError, canonical_serialize, domain_digest,
    verify_provenance_chain_v08,
)
from .bytecode_v2 import decode_mxbc_v2
from .runtime_mxbc_v2 import run_mxbc_v2
from .opcodes_v2 import MAX_CALL_DEPTH, MAX_EXECUTED_INSTRUCTIONS

V09_RECURSION_POLICY = "ALLOW_BOUNDED_RECURSION_MXBC_V2"


@dataclass(frozen=True)
class SemanticIdentityV09:
    canonical: bytes
    semantic_digest: str
    provenance_digest: str
    identities: tuple[tuple[str, str], ...]
    call_edges: tuple[tuple[int, int], ...]
    function_names: tuple[str, ...]
    graph_components: tuple[tuple[int, ...], ...]
    recursive_components: tuple[tuple[int, ...], ...]


@dataclass(frozen=True)
class SemanticBuildV09:
    core_build: object
    identity: SemanticIdentityV09
    recursion_policy: str
    graph_components: tuple[tuple[int, ...], ...]
    recursive_components: tuple[tuple[int, ...], ...]
    provenance_chain_digest: str


def analyze_identity_v09(source: str, language: str = "en") -> SemanticIdentityV09:
    """Build deterministic semantic/call-graph identity without rejecting SCCs."""
    try:
        core = analyze_source_v06(source, language)
        model = core["semantic_model"]
        functions = tuple(core["program"].functions)
        names = tuple(fn.name for fn in functions)
        ordinal = {name: index for index, name in enumerate(names)}
        edges = set()

        def walk(value, caller):
            from .ast_v2 import Call
            if isinstance(value, Call):
                if value.function not in ordinal:
                    raise SemanticIdentityError(f"unknown call target {value.function!r}")
                edges.add((caller, ordinal[value.function]))
                for argument in value.arguments:
                    walk(argument, caller)
            elif hasattr(value, "__dataclass_fields__"):
                for field in value.__dataclass_fields__:
                    walk(getattr(value, field), caller)
            elif isinstance(value, (tuple, list)):
                for item in value:
                    walk(item, caller)

        for index, function in enumerate(functions):
            walk(function.body, index)

        normalized_edges = tuple(sorted(edges))
        components = strongly_connected_components(len(names), normalized_edges)
        self_recursive = {source for source, target in normalized_edges if source == target}
        recursive = tuple(
            part for part in components
            if len(part) > 1 or any(node in self_recursive for node in part)
        )

        edge_records = [{"caller": a, "callee": b} for a, b in normalized_edges]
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
            "recursion_policy": V09_RECURSION_POLICY,
            "graph_components": [list(part) for part in components],
            "recursive_components": [list(part) for part in recursive],
        }
        canonical = canonical_serialize(semantic_record, domain="Program")
        semantic_digest = "ATOM.SEMANTIC.V09:" + hashlib.sha256(canonical).hexdigest()
        provenance_record = {
            "source_sha256": core["source_sha256"],
            "language": language,
            "provenance": list(core["provenance"]),
            "recursion_policy": V09_RECURSION_POLICY,
        }
        provenance_digest = "ATOM.PROVENANCE.V09:" + hashlib.sha256(
            canonical_serialize(provenance_record, domain="Program")
        ).hexdigest()
        return SemanticIdentityV09(
            canonical=canonical,
            semantic_digest=semantic_digest,
            provenance_digest=provenance_digest,
            identities=tuple(entities),
            call_edges=normalized_edges,
            function_names=names,
            graph_components=tuple(components),
            recursive_components=tuple(recursive),
        )
    except SemanticIdentityError:
        raise
    except (GraphValidationError, SemanticCoreV06Error) as exc:
        raise SemanticIdentityError(str(exc)) from exc


def _verify_call_graph_parity(identity: SemanticIdentityV09, core_build) -> None:
    decoded, _debug = decode_mxbc_v2(core_build.mxbc)
    # The v0.5 backend deliberately alpha-renames source functions to $fnN
    # before MXBC emission. Bind that canonical order back to source ordinals.
    expected_backend_names = tuple(f"$fn{index}" for index in range(len(identity.function_names)))
    decoded_names = tuple(function.name for function in decoded.functions)
    if decoded_names != expected_backend_names:
        raise SemanticIdentityError("MXBC function order/name differs from canonical source function order")
    backend_ordinal = {name: index for index, name in enumerate(decoded_names)}
    emitted = set()
    for caller_index, function in enumerate(decoded.functions):
        for block in function.blocks:
            for instruction in (*block.instructions, block.terminator):
                if instruction.opcode == "CALL":
                    target, _argc = instruction.operand
                    if target not in backend_ordinal:
                        raise SemanticIdentityError(f"MXBC CALL target is not a declared function: {target!r}")
                    emitted.add((caller_index, backend_ordinal[target]))
    if tuple(sorted(emitted)) != identity.call_edges:
        raise SemanticIdentityError("semantic call graph differs from emitted MXBC CALL graph")


def compile_source_v09(source: str, language: str = "en",
                       entry: str | None = None) -> SemanticBuildV09:
    """Compile with recursive SCCs accepted; runtime depth/step limits remain mandatory."""
    identity = analyze_identity_v09(source, language)
    try:
        core_build = compile_source_v06(source, language, entry)
        chain_digest = verify_provenance_chain_v08(core_build)
        _verify_call_graph_parity(identity, core_build)
    except SemanticIdentityError:
        raise
    except Exception as exc:
        raise SemanticIdentityError(f"v0.9 compilation rejected: {exc}") from exc
    return SemanticBuildV09(
        core_build=core_build,
        identity=identity,
        recursion_policy=V09_RECURSION_POLICY,
        graph_components=identity.graph_components,
        recursive_components=identity.recursive_components,
        provenance_chain_digest=chain_digest,
    )


def execute_source_v09(source: str, language: str = "en",
                       entry: str | None = None, args=(), *,
                       max_call_depth: int = MAX_CALL_DEPTH,
                       max_steps: int = MAX_EXECUTED_INSTRUCTIONS):
    """Compile and execute V0.9 with explicit VM call-depth and instruction budgets."""
    build = compile_source_v09(source, language, entry)
    result = run_mxbc_v2(
        build.core_build.mxbc,
        args=args,
        max_call_depth=max_call_depth,
        max_steps=max_steps,
    )
    return build, result
