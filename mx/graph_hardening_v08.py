"""Iterative graph and provenance integrity validators for ATOM v0.8."""
from __future__ import annotations


class GraphValidationError(ValueError):
    pass


def strongly_connected_components(vertex_count: int, edges, *, max_vertices=100_000,
                                   max_edges=1_000_000):
    if type(vertex_count) is not int or vertex_count < 0 or vertex_count > max_vertices:
        raise GraphValidationError("graph vertex limit exceeded or invalid")
    normalized = []
    for edge in edges:
        if type(edge) not in (tuple, list) or len(edge) != 2:
            raise GraphValidationError("malformed graph edge")
        a, b = edge
        if type(a) is not int or type(b) is not int or not (0 <= a < vertex_count and 0 <= b < vertex_count):
            raise GraphValidationError("graph edge endpoint out of range")
        normalized.append((a, b))
        if len(normalized) > max_edges:
            raise GraphValidationError("graph edge limit exceeded")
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
    normalized = tuple(tuple(edge) for edge in edges)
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
