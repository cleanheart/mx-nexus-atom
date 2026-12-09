"""Bounded command-line entrypoint for the ATOM v0.2 -> MXBC v2.0 toolchain.

Examples:
    python -m mx.cli_v2 run examples/for_loop_p010.atom
    python -m mx.cli_v2 compile examples/for_loop_p010.atom --output build/for_loop.mxbc
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from .bytecode_v2 import compile_source_mxbc_v2
from .opcodes_v2 import MAX_EXECUTED_INSTRUCTIONS, MAX_CALL_DEPTH
from .runtime_mxbc_v2 import run_mxbc_v2


MAX_SOURCE_BYTES = 262_144


def _read_source(path: Path) -> str:
    try:
        size = path.stat().st_size
    except OSError:
        raise
    if size < 1 or size > MAX_SOURCE_BYTES:
        raise ValueError(f"Source file must contain 1..{MAX_SOURCE_BYTES} bytes")
    try:
        return path.read_bytes().decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Source file is not valid UTF-8") from exc


def _compile(source: str, filename: str, entry: str | None) -> bytes:
    try:
        return compile_source_mxbc_v2(source, entry=entry, filename=filename)
    except (ValueError, UnicodeError) as exc:
        diagnostic = getattr(exc, "formatted", None)
        raise ValueError(diagnostic or str(exc)) from exc


def _arguments(raw: str) -> list:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"--args must be valid JSON: {exc.msg}") from exc
    if type(value) is not list:
        raise ValueError("--args must be a JSON array, for example '[21]'")
    return value


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m mx.cli_v2",
        description="Compile and execute bounded ATOM v0.2 programs using verified MXBC v2.0.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    compile_cmd = commands.add_parser("compile", help="compile an .atom source file to MXBC v2.0")
    compile_cmd.add_argument("source", type=Path)
    compile_cmd.add_argument("--output", type=Path, required=True)
    compile_cmd.add_argument("--entry")
    compile_cmd.add_argument("--force", action="store_true", help="allow replacing an existing output file")

    run_cmd = commands.add_parser("run", help="compile, verify, and execute an .atom source file")
    run_cmd.add_argument("source", type=Path)
    run_cmd.add_argument("--entry")
    run_cmd.add_argument("--args", default="[]", help="JSON array of entry arguments")
    run_cmd.add_argument("--max-steps", type=int, default=MAX_EXECUTED_INSTRUCTIONS)
    run_cmd.add_argument("--max-call-depth", type=int, default=MAX_CALL_DEPTH)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        source_path = args.source
        source = _read_source(source_path)
        artifact = _compile(source, str(source_path), args.entry)
        source_sha256 = hashlib.sha256(source.encode("utf-8")).hexdigest()
        artifact_sha256 = hashlib.sha256(artifact).hexdigest()

        if args.command == "compile":
            output_path = args.output
            if output_path.resolve() == source_path.resolve():
                raise ValueError("Output path must not overwrite the source file")
            if output_path.exists() and not args.force:
                raise FileExistsError(f"Output already exists: {output_path} (pass --force to replace it)")
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_bytes(artifact)
            result = {
                "status": "compiled",
                "source": str(source_path),
                "output": str(output_path),
                "source_sha256": source_sha256,
                "mxbc_sha256": artifact_sha256,
                "mxbc_bytes": len(artifact),
            }
        else:
            call_args = _arguments(args.args)
            execution = run_mxbc_v2(
                artifact,
                call_args,
                max_steps=args.max_steps,
                max_call_depth=args.max_call_depth,
            )
            result = {
                "status": "executed",
                "source": str(source_path),
                "source_sha256": source_sha256,
                "mxbc_sha256": artifact_sha256,
                "value": execution["value"],
                "instructions_executed": execution["instructions_executed"],
            }
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"ATOM: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
