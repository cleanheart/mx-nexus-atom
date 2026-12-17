#!/usr/bin/env python3
"""ATOM v0.9 stable-identity compiler/VM entry for bounded recursion."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mx.semantic_identity_v09 import (  # noqa: E402
    SemanticIdentityError, compile_source_v09, execute_source_v09,
)
from mx.runtime_mxbc_v2 import MXBCV2RuntimeError  # noqa: E402
from mx.bytecode_v2 import decode_mxbc_v2  # noqa: E402


def _parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Compile and execute ATOM v0.9 stable identity.")
    parser.add_argument("source", help="path of the .atom source file")
    parser.add_argument("--entry", default=None, help="entry function name")
    parser.add_argument("--language", default="en", help="source language")
    parser.add_argument("--run", nargs="*", type=int, default=None, help="integer entry arguments")
    parser.add_argument("--max-call-depth", type=int, default=64)
    parser.add_argument("--max-steps", type=int, default=1_000_000)
    parser.add_argument("--json", action="store_true")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = _parse_args(argv)
    path = Path(args.source)
    if not path.is_file():
        print(f"error: source file not found: {path}", file=sys.stderr)
        return 2
    source = path.read_text(encoding="utf-8")
    try:
        if args.run is None:
            build = compile_source_v09(source, args.language, args.entry)
            result = None
        else:
            build, result = execute_source_v09(
                source, args.language, args.entry, args.run,
                max_call_depth=args.max_call_depth, max_steps=args.max_steps,
            )
    except (SemanticIdentityError, MXBCV2RuntimeError) as exc:
        print(f"rejected by ATOM v0.9: {exc}", file=sys.stderr)
        return 1

    decoded, _debug = decode_mxbc_v2(build.core_build.mxbc)
    # Bind by the stable opaque backend symbol. No decoded index is used to
    # infer a source function identity or source display name.
    source_by_symbol = {
        item["backend_symbol"]: item["source_qualified_name"]
        for item in build.identity_manifest["functions"]
    }
    identity_by_symbol = {
        item["backend_symbol"]: item["stable_function_id"]
        for item in build.identity_manifest["functions"]
    }
    bytecode_calls = []
    for function in decoded.functions:
        caller_name = source_by_symbol[function.name]
        for block in function.blocks:
            for instruction in (*block.instructions, block.terminator):
                if instruction.opcode == "CALL":
                    target_symbol, argc = instruction.operand
                    bytecode_calls.append({
                        "caller": caller_name,
                        "target": source_by_symbol[target_symbol],
                        "caller_function_id": identity_by_symbol[function.name],
                        "target_function_id": identity_by_symbol[target_symbol],
                        "opcode": "CALL",
                        "argc": argc,
                        "block_id": block.block_id,
                    })
    ast_call_nodes = [
        {
            "kind": node["kind"],
            "node_id": node["node_id"],
            "path": node["path"],
            "target_function_id": node["semantic"]["target_function_id"],
            "caller_function_id": node["semantic"]["caller_function_id"],
        }
        for node in build.core_build.semantic_model["nodes"]
        if node["kind"] == "Call"
    ]
    name_by_id = {
        item["stable_function_id"]: item["source_qualified_name"]
        for item in build.identity_manifest["functions"]
    }
    decoded = {
        "source": str(path),
        "ast_call_nodes": ast_call_nodes,
        "ast_call_occurrence_count": len(ast_call_nodes),
        "decoded_call_occurrence_count": len(bytecode_calls),
        "unique_graph_edge_count": len(build.identity.call_edges),
        "bytecode_call_instructions": bytecode_calls,
        "recursion_policy": build.recursion_policy,
        "semantic_digest": build.identity.semantic_digest,
        "provenance_digest": build.identity.provenance_digest,
        "provenance_chain_digest": build.provenance_chain_digest,
        "identity_manifest_sha256": build.identity_manifest_sha256,
        "identity_binding_verified": build.identity_binding_verified,
        "function_names": list(build.identity.function_names),
        "function_identities": sorted(name_by_id),
        "call_edges": [list(edge) for edge in build.identity.call_edges],
        "call_edges_by_name": sorted([
            [name_by_id[a], name_by_id[b]] for a, b in build.identity.call_edges
        ]),
        "graph_components": [list(part) for part in build.graph_components],
        "graph_components_by_name": [
            sorted(name_by_id[identity] for identity in part)
            for part in build.graph_components
        ],
        "recursive_components": [list(part) for part in build.recursive_components],
        "recursive_components_by_name": [
            sorted(name_by_id[identity] for identity in part)
            for part in build.recursive_components
        ],
        "mxbc_sha256": hashlib.sha256(build.core_build.mxbc).hexdigest(),
        "vm_output": None if result is None else result["value"],
        "instructions_executed": None if result is None else result["instructions_executed"],
        "runtime_trace": None if result is None else [list(item) for item in result["trace"]],
        "max_call_depth": args.max_call_depth,
        "max_steps": args.max_steps,
    }
    if args.json:
        print(json.dumps(decoded, indent=2, sort_keys=True))
    else:
        for key, value in decoded.items():
            print(f"{key}: {value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
