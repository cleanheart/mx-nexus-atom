#!/usr/bin/env python3
"""v0.8 compiler entry command line tool.

This is the shipped, non-test code path of the v0.8 branch. It compiles an
ATOM source file through the v0.8 compiler entry point (mx.semantic_identity_v08
.compile_source_v08), which enforces the v0.8 recursion policy through the
iterative SCC guard before any artifact is emitted, and optionally executes the
result on the unchanged MXBC v2 VM.

The v0.6 backend emits the MXBC, its verified CFG and its source map before the
v0.8 provenance/digest gate runs; that gate is post-emission defense-in-depth,
not a pre-emission check. The build is returned only after the gate passes, and
the report includes the deterministic provenance chain digest.

It does not replace the production compiler and it does not change the frozen
MXBC v2 contract. SemanticIdentityError (including SemanticCoreV06Error
rejections surfaced by the v0.8 entry point) is reported on stderr with exit
code 1 and no traceback.

Usage:
    python tools/atomc_v08.py examples/self_hosting_v08/typed_expression_validator.atom
    python tools/atomc_v08.py examples/self_hosting_v08/typed_expression_validator.atom \
        --entry validate_typed_expression --run 1 1 1 1
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mx.semantic_core_v06 import SemanticCoreV06Error  # noqa: E402
from mx.semantic_identity_v08 import (  # noqa: E402
    SemanticIdentityError, compile_source_v08, execute_source_v08,
)


def _parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Compile an ATOM source through the v0.8 entry point.")
    parser.add_argument("source", help="path of the .atom source file")
    parser.add_argument("--entry", default=None, help="entry function name")
    parser.add_argument("--language", default="en", help="source language (default: en)")
    parser.add_argument("--run", nargs="*", type=int, default=None,
                        help="integer arguments used for the VM execution")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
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
            build = compile_source_v08(source, args.language, args.entry)
            runtime_result = None
        else:
            build, runtime_result = execute_source_v08(source, args.language, args.entry, args.run)
    except (SemanticIdentityError, SemanticCoreV06Error) as exc:
        print(f"rejected by the v0.8 entry point: {exc}", file=sys.stderr)
        return 1
    report = {
        "source": str(path),
        "entry": args.entry,
        "recursion_policy": build.recursion_policy,
        "semantic_digest": build.identity.semantic_digest,
        "provenance_digest": build.identity.provenance_digest,
        "provenance_chain_digest": build.provenance_chain_digest,
        "identity_artifact_digest": build.identity.artifact_digest,
        "canonical_bytes_length": len(build.identity.canonical),
        "graph_components": [list(part) for part in build.graph_components],
        "verification": build.core_build.verification,
        "mxbc_sha256": __import__("hashlib").sha256(build.core_build.mxbc).hexdigest(),
        "vm_output": None if runtime_result is None else runtime_result.get("value"),
    }
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        for key in ("recursion_policy", "semantic_digest", "provenance_digest",
                    "provenance_chain_digest", "identity_artifact_digest",
                    "canonical_bytes_length", "graph_components", "verification",
                    "mxbc_sha256", "vm_output"):
            print(f"{key}: {report[key]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
