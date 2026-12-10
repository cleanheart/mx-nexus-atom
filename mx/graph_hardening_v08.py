"""Iterative graph and provenance integrity validators for ATOM v0.8.

Error contract (frozen for v0.8):

* Every rejection raised by this module is a GraphValidationError. Malformed
  input -- a non-iterable edge collection, an edge that is not a pair, a
  non-integer endpoint, an out-of-range endpoint -- is rejected with that
  same deterministic error type and never with a built-in TypeError.
* strongly_connected_components and reject_recursive_graph keep their existing
  signatures and their existing behaviour for valid input.
"""
from __future__ import annotations


class GraphValidationError(ValueError):
    """Declared public error type for every rejection raised by this module."""


def normalize_graph_edges(vertex_count, edges, *, max_edges=1_000_000):
    """Validate graph inputs and return normalized (source, target) pairs.

    This is the single input-validation gate of the module. It never raises
    TypeError: every malformed input is reported as GraphValidationError with a
    stable message.
    """
    if type(vertex_count) is not int or vertex_count < 0:
        raise GraphValidationError("graph vertex count must be a non-negative int")
    if edges is None or type(edges) in (str, bytes, bytearray):
        raise GraphValidationError("graph edges must be an iterable of pairs")
    try:
        materialized = list(edges)
    except TypeError as exc:
        raise GraphValidationError("graph edges must be an iterable of pairs") from exc
    normalized = []
    for edge in materialized:
        if type(edge) not in (tuple, list) or len(edge) != 2:
            raise GraphValidationError("malformed graph edge")
        source, target = edge
        if type(source) is not int or type(target) is not int:
            raise GraphValidationError("graph edge endpoints must be integers")
        if not (0 <= source < vertex_count and 0 <= target < vertex_count):
            raise GraphValidationError("graph edge endpoint out of range")
        normalized.append((source, target))
        if len(normalized) > max_edges:
            raise GraphValidationError("graph edge limit exceeded")
    return tuple(normalized)


def strongly_connected_components(vertex_count: int, edges, *, max_vertices=100_000,
                                   max_edges=1_000_000):
    """Compute the strongly connected components of a graph, iteratively.

    The traversal is fully iterative (explicit stacks, no recursion), so the
    result does not depend on the host call-stack depth.
    """
    if type(vertex_count) is not int or vertex_count < 0 or vertex_count > max_vertices:
        raise GraphValidationError("graph vertex limit exceeded or invalid")
    normalized = normalize_graph_edges(vertex_count, edges, max_edges=max_edges)
    adjacency = [[] for _ in range(vertex_count)]
    reverse = [[] for _ in range(vertex_count)]
    for a, b in sorted(set(normalized)):
        adjacency[a].append(b)
        reverse[b].append(a)
    seen, order = set(), []
    for root in range(vertex_count):
        if root in seen:
            continue
        stack = [(root, 0)]
        seen.add(root)
        while stack:
            node, index = stack[-1]
            if index < len(adjacency[node]):
                target = adjacency[node][index]
                stack[-1] = (node, index + 1)
                if target not in seen:
                    seen.add(target)
                    stack.append((target, 0))
            else:
                order.append(node)
                stack.pop()
    seen.clear()
    components = []
    for root in reversed(order):
        if root in seen:
            continue
        component, stack = [], [root]
        seen.add(root)
        while stack:
            node = stack.pop()
            component.append(node)
            for target in reverse[node]:
                if target not in seen:
                    seen.add(target)
                    stack.append(target)
        components.append(tuple(sorted(component)))
    return tuple(sorted(components, key=lambda item: item[0] if item else -1))


def reject_recursive_graph(vertex_count: int, edges, **limits):
    """Reject any direct or indirect recursion in the given call graph.

    Returns the strongly connected components of an accepted (acyclic) graph.
    Malformed input and recursion are both reported as GraphValidationError.
    """
    normalized = normalize_graph_edges(vertex_count, edges)
    components = strongly_connected_components(vertex_count, normalized, **limits)
    recursive = [part for part in components if len(part) > 1]
    recursive.extend((node,) for node, target in normalized if node == target)
    if recursive:
        raise GraphValidationError(f"recursion is unsupported: {recursive}")
    return components


def validate_instruction_provenance(executable_instructions, source_map):
    """Require a one-to-one, ordered, opcode-consistent source mapping."""
    instructions = tuple(executable_instructions)
    mappings = tuple(source_map)
    if len(instructions) != len(mappings):
        raise GraphValidationError("source map cardinality mismatch")
    seen = set()
    for index, (instruction, mapping) in enumerate(zip(instructions, mappings)):
        if type(mapping) is not dict or set(mapping) != {"instruction_index", "opcode", "source_span", "node_id"}:
            raise GraphValidationError("invalid source-map record shape")
        if mapping["instruction_index"] != index:
            raise GraphValidationError("missing, duplicated, or shifted source mapping")
        if index in seen:
            raise GraphValidationError("duplicate source mapping")
        seen.add(index)
        if mapping["opcode"] != instruction["opcode"]:
            raise GraphValidationError("source mapping opcode mismatch")
        span = mapping["source_span"]
        if type(span) is not dict or not {"start_utf8", "end_utf8"}.issubset(span):
            raise GraphValidationError("invalid source span")
        if type(span["start_utf8"]) is not int or type(span["end_utf8"]) is not int or span["start_utf8"] < 0 or span["end_utf8"] < span["start_utf8"]:
            raise GraphValidationError("invalid source span bounds")
        if not isinstance(mapping["node_id"], str) or not mapping["node_id"]:
            raise GraphValidationError("missing AST node identity")
    return True
