"""Independent source-semantic model and differential harness for ATOM v0.9.

The model walks source AST nodes directly. It does not import the production
CFG lowerer, identity binding implementation, bytecode codec or VM.
"""
from __future__ import annotations

import hashlib
import json
import subprocess

from .ast_v2 import Call
from .reference_interpreter_v09 import (
    ReferenceInterpreterV09, ReferenceSemanticError, ReferenceTrap,
    interpret_source_v09,
)
from .frontends_v03 import parse_multilingual
from .runtime_mxbc_v2 import run_mxbc_v2, MXBCV2RuntimeError
from .bytecode_v2 import decode_mxbc_v2
from .semantic_identity_v09 import compile_source_v09
from .identity_binding_v09 import verify_identity_binding_v09


def _json_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _walk_calls(node, found):
    if isinstance(node, (tuple, list)):
        for child in node:
            _walk_calls(child, found)
        return
    if isinstance(node, Call):
        found.append(node.function)
        for arg in node.arguments:
            _walk_calls(arg, found)
        return
    if hasattr(node, "__dataclass_fields__"):
        for name in node.__dataclass_fields__:
            if name == "span":
                continue
            child = getattr(node, name)
            if isinstance(child, (tuple, list)):
                for item in child:
                    _walk_calls(item, found)
            elif hasattr(child, "__dataclass_fields__"):
                _walk_calls(child, found)


def independent_semantic_model(source, language="en", entry=None):
    program = parse_multilingual(source, language)
    interpreter = ReferenceInterpreterV09(program, entry=entry)
    stable_ids = tuple(sorted(interpreter.identities.values()))
    edges = set()
    occurrences = []
    for fn in program.functions:
        calls = []
        _walk_calls(fn.body, calls)
        for ordinal, target in enumerate(calls):
            if target not in interpreter.identities:
                raise ReferenceSemanticError(f"Unknown call target {target!r}")
            edges.add((interpreter.identities[fn.name], interpreter.identities[target]))
            occurrences.append({
                "caller": interpreter.identities[fn.name],
                "target": interpreter.identities[target],
                "ordinal": ordinal,
            })
    graph = {identity: set() for identity in stable_ids}
    for caller, target in edges:
        graph[caller].add(target)

    # SCC oracle via pairwise mutual reachability, deliberately unlike Tarjan.
    def reachable(start, target):
        pending, seen = [start], set()
        while pending:
            item = pending.pop()
            if item == target:
                return True
            if item not in seen:
                seen.add(item)
                pending.extend(graph[item] - seen)
        return False

    remaining = set(stable_ids)
    components = []
    while remaining:
        seed = min(remaining)
        component = {node for node in remaining
                     if reachable(seed, node) and reachable(node, seed)}
        components.append(tuple(sorted(component)))
        remaining -= component
    components = tuple(sorted(components))
    recursive = tuple(component for component in components
                      if len(component) > 1 or
                      (component[0], component[0]) in edges)
    semantic_ast = []
    for fn in sorted(program.functions, key=lambda f: interpreter.identities[f.name]):
        semantic_ast.append({
            "function_id": interpreter.identities[fn.name],
            "parameters": [(p.name, p.type_name.name) for p in fn.parameters],
            "return_type": fn.return_type.name,
            "body": _ast_record(fn.body),
        })
    model = {
        "schema": "ATOM.REFERENCE-SEMANTIC-MODEL.V1",
        "entry_function_id": interpreter.identities[interpreter.entry],
        "functions": semantic_ast,
        "call_occurrences": occurrences,
        "call_edges": sorted([list(edge) for edge in edges]),
        "components": [list(c) for c in components],
        "recursive_components": [list(c) for c in recursive],
    }
    canonical = _json_bytes(model)
    return {
        "model": model,
        "semantic_digest": _sha(canonical),
        "source_sha256": _sha(source.encode("utf-8")),
        "function_identities": dict(interpreter.identities),
        "call_edges": tuple(sorted(edges)),
        "components": components,
        "recursive_components": recursive,
    }


def _ast_record(node):
    if isinstance(node, tuple):
        return [_ast_record(item) for item in node]
    if isinstance(node, list):
        return [_ast_record(item) for item in node]
    if not hasattr(node, "__dataclass_fields__"):
        if isinstance(node, (str, int, bool)) or node is None:
            return node
        raise ReferenceSemanticError(f"Unsupported AST scalar {type(node).__name__}")
    result = {"node": type(node).__name__}
    for name in node.__dataclass_fields__:
        if name == "span":
            continue
        result[name] = _ast_record(getattr(node, name))
    return result


def differential_execute_v09(source, language="en", entry=None, args=(), *,
                              max_steps=1_000_000, max_call_depth=64):
    """Run independent AST interpreter and actual verified MXBC v2 VM."""
    reference, expected = interpret_source_v09(
        source, language, entry, args, max_steps=max_steps,
        max_call_depth=max_call_depth)
    model = independent_semantic_model(source, language, entry)
    build = compile_source_v09(source, language, entry)
    verification = verify_identity_binding_v09(
        source, build.core_build.mxbc, build.identity_manifest_bytes,
        language=language, entry=entry or reference.entry)
    actual = run_mxbc_v2(build.core_build.mxbc, args=args,
                         max_steps=max_steps, max_call_depth=max_call_depth)
    decoded, _debug = decode_mxbc_v2(build.core_build.mxbc)
    manifest_names = {
        record["backend_symbol"]: record["stable_function_id"]
        for record in build.identity_manifest["functions"]
    }
    vm_call_edges = []
    trace = actual["trace"]
    for index, row in enumerate(trace[:-1]):
        if row[3] == "CALL":
            caller = manifest_names.get(row[0])
            callee = manifest_names.get(trace[index + 1][0])
            if caller is None or callee is None:
                raise AssertionError("VM trace contains an unknown backend symbol")
            vm_call_edges.append((caller, callee))
    expected_edges = tuple(sorted({
        (caller, target) for caller, target, _args in expected["call_trace"]
        if caller is not None
    }))
    observed_edges = tuple(sorted(set(vm_call_edges)))
    decoded_functions = {fn.name: fn for fn in decoded.functions}
    vm_branch_decisions = []
    for index, row in enumerate(trace[:-1]):
        if row[3] == "BRANCH":
            fn = decoded_functions[row[0]]
            block = next(b for b in fn.blocks if b.block_id == row[1])
            true_target, false_target = block.terminator.operand
            next_row = trace[index + 1]
            if next_row[0] != row[0] or next_row[1] not in (true_target, false_target):
                raise AssertionError("VM branch trace does not follow a declared CFG edge")
            vm_branch_decisions.append(next_row[1] == true_target)
    reference_branch_decisions = tuple(item[2] for item in expected["branch_trace"])
    if tuple(vm_branch_decisions) != reference_branch_decisions:
        raise AssertionError(
            f"Branch decision mismatch: reference={reference_branch_decisions!r}, "
            f"VM={tuple(vm_branch_decisions)!r}")
    manifest_identity_map = {
        item["source_qualified_name"]: item["stable_function_id"]
        for item in build.identity_manifest["functions"]
    }
    if manifest_identity_map != model["function_identities"]:
        raise AssertionError("Independent AST Function Identity model differs from compiler manifest")
    if expected["value"] != actual["value"]:
        raise AssertionError(
            f"Differential value mismatch: reference={expected['value']!r}, "
            f"VM={actual['value']!r}")
    decoded_entry_type = next(
        fn.return_type for fn in decoded.functions
        if fn.name == build.core_build.verified_cfg.entry
    )
    if expected["return_type"] != decoded_entry_type:
        raise AssertionError("Reference and decoded VM entry return types differ")
    if type(expected["value"]) is not (int if decoded_entry_type == "Int" else bool):
        raise AssertionError("Reference return value does not match declared type")
    if expected_edges != observed_edges:
        raise AssertionError(
            f"Dynamic call trace mismatch: reference={expected_edges!r}, VM={observed_edges!r}")
    if not verification["verified"]:
        raise AssertionError("F-002 identity binding did not verify")
    return {
        "source_sha256": model["source_sha256"],
        "compiler_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip(),
        "reference": expected,
        "vm": actual,
        "semantic_model": model,
        "identity_verification": verification,
        "differential": {
            "value_equal": expected["value"] == actual["value"],
            "call_graph_equal": expected_edges == observed_edges,
            "branch_trace_equal": tuple(vm_branch_decisions) == reference_branch_decisions,
            "identity_equal": manifest_identity_map == model["function_identities"],
            "reference_steps": expected["reference_steps"],
            "vm_instructions": actual["instructions_executed"],
            "status": "PASS",
        },
    }


def _trap_category(message):
    lowered = message.lower()
    if "call depth" in lowered:
        return "CALL_DEPTH"
    if "instruction budget" in lowered or "budget exceeded" in lowered:
        return "INSTRUCTION_BUDGET"
    if "division by zero" in lowered:
        return "DIVISION_BY_ZERO"
    if "overflow" in lowered:
        return "INTEGER_OVERFLOW"
    return "OTHER"


def differential_trap_v09(source, language="en", entry=None, args=(), *,
                           max_steps=1_000_000, max_call_depth=64):
    """Execute both engines under identical limits and compare runtime trap class."""
    reference = ReferenceInterpreterV09.from_source(
        source, language, entry=entry, max_steps=max_steps,
        max_call_depth=max_call_depth,
    )
    try:
        reference_result = reference.run(args)
        reference_error = None
    except ReferenceTrap as exc:
        reference_result = None
        reference_error = {
            "type": type(exc).__name__,
            "message": str(exc),
            "category": _trap_category(str(exc)),
            "steps": reference.steps,
            "call_trace": reference.call_trace,
            "branch_trace": reference.branch_trace,
        }

    build = compile_source_v09(source, language, entry)
    try:
        vm_result = run_mxbc_v2(
            build.core_build.mxbc, args=args,
            max_steps=max_steps, max_call_depth=max_call_depth,
        )
        vm_error = None
    except MXBCV2RuntimeError as exc:
        vm_result = None
        vm_error = {
            "type": type(exc).__name__,
            "message": str(exc),
            "category": _trap_category(str(exc)),
        }

    if reference_error is None or vm_error is None:
        raise AssertionError(
            f"Expected both engines to trap; reference={reference_error!r}, VM={vm_error!r}")
    if reference_error["category"] != vm_error["category"]:
        raise AssertionError(
            f"Runtime trap mismatch: reference={reference_error!r}, VM={vm_error!r}")
    return {
        "source_sha256": _sha(source.encode("utf-8")),
        "compiler_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip(),
        "reference": reference_error,
        "vm": vm_error,
        "differential": {"trap_category_equal": True, "status": "PASS"},
    }
