"""V0.7 semantic contract expansion layered over the verified v0.6 core.

Recursion is deliberately rejected until stack/resource semantics are specified.
The module does not change AST, MXBC v2, the bytecode backend, or the VM.
"""
from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
import hashlib
import json

from .ast_v2 import Call
from .semantic_core_v06 import (
    SemanticCoreV06Error, analyze_source_v06, compile_source_v06,
)
from .runtime_mxbc_v2 import run_mxbc_v2


@dataclass(frozen=True)
class SemanticModelV07:
    core: dict
    function_names_by_ordinal: tuple[str, ...]
    call_graph: tuple[tuple[int, int], ...]
    call_graph_digest: str
    semantic_contract_digest: str
    recursion_policy: str = "REJECT_DIRECT_AND_INDIRECT_RECURSION"


@dataclass(frozen=True)
class SemanticBuildV07:
    core_build: object
    semantic_contract_digest: str
    call_graph: tuple[tuple[int, int], ...]
    call_graph_digest: str
    verification: str


class SemanticCoreV07Error(ValueError):
    def __init__(self, message, *, category="semantic", span=None):
        super().__init__(message)
        self.category = category
        self.span = span


def _digest(prefix, value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("utf-8")
    return prefix + hashlib.sha256(raw).hexdigest()


def _walk(value):
    if isinstance(value, Call):
        yield value
    if is_dataclass(value):
        for field in fields(value):
            child = getattr(value, field.name)
            if is_dataclass(child):
                yield from _walk(child)
            elif isinstance(child, (tuple, list)):
                for item in child:
                    if is_dataclass(item):
                        yield from _walk(item)


def _reject_recursive_call_graph(program, ordinals):
    edges = set()
    edge_spans = {}
    for source_index, function in enumerate(program.functions):
        for call in _walk(function.body):
            target = ordinals.get(call.function)
            if target is None:
                # v0.6 performs the authoritative undefined-function diagnostic.
                continue
            edges.add((source_index, target))
            edge_spans.setdefault((source_index, target), call.span)

    adjacency = {index: [] for index in range(len(program.functions))}
    for source, target in sorted(edges):
        adjacency[source].append(target)

    visiting, visited, path = set(), set(), []
    def visit(node):
        if node in visiting:
            cycle_start = path.index(node)
            cycle = path[cycle_start:] + [node]
            span = edge_spans.get((path[-1], node))
            names = [program.functions[index].name for index in cycle]
            raise SemanticCoreV07Error(
                "Recursive calls are not supported in v0.7: " + " -> ".join(names),
                category="unsupported-recursion", span=span,
            )
        if node in visited:
            return
        visiting.add(node)
        path.append(node)
        for target in adjacency[node]:
            visit(target)
        path.pop()
        visiting.remove(node)
        visited.add(node)

    for node in range(len(program.functions)):
        visit(node)
    return tuple(sorted(edges))


def analyze_source_v07(source: str, language: str = "en") -> SemanticModelV07:
    try:
        core = analyze_source_v06(source, language)
        program = core["program"]
        names = tuple(fn.name for fn in program.functions)
        ordinals = {name: index for index, name in enumerate(names)}
        graph = _reject_recursive_call_graph(program, ordinals)
        graph_digest = _digest("ATOM.CALL.GRAPH.V07:", {
            "function_count": len(names), "edges": [list(edge) for edge in graph],
        })
        contract_digest = _digest("ATOM.SEMANTIC.CONTRACT.V07:", {
            "semantic_digest": core["semantic_digest"],
            "call_graph_digest": graph_digest,
            "recursion_policy": "REJECT_DIRECT_AND_INDIRECT_RECURSION",
            "scope_policy": "LEXICAL_SHADOWING_FORBIDDEN",
            "control_flow_policy": "IF_ELSE_WHILE_FOR_RETURN_ONLY",
        })
        return SemanticModelV07(
            core=core,
            function_names_by_ordinal=names,
            call_graph=graph,
            call_graph_digest=graph_digest,
            semantic_contract_digest=contract_digest,
        )
    except SemanticCoreV06Error as exc:
        raise SemanticCoreV07Error(str(exc), category=exc.category, span=exc.span) from exc


def compile_source_v07(source: str, language: str = "en", entry: str | None = None):
    analysis = analyze_source_v07(source, language)
    try:
        build = compile_source_v06(source, language, entry)
    except SemanticCoreV06Error as exc:
        raise SemanticCoreV07Error(str(exc), category=exc.category, span=exc.span) from exc
    if build.semantic_digest != analysis.core["semantic_digest"]:
        raise SemanticCoreV07Error(
            "Semantic identity changed between analysis and compilation",
            category="compiler-integrity",
        )
    return SemanticBuildV07(
        core_build=build,
        semantic_contract_digest=analysis.semantic_contract_digest,
        call_graph=analysis.call_graph,
        call_graph_digest=analysis.call_graph_digest,
        verification=build.verification,
    )


def execute_source_v07(source: str, language: str = "en", entry: str | None = None, args=()):
    build = compile_source_v07(source, language, entry)
    result = run_mxbc_v2(build.core_build.mxbc, args=args)
    return build, result
