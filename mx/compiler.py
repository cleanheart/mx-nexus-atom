"""Python bootstrap compiler: strict ATOM v0.1 source -> MXBC v1."""
from hashlib import sha256

from .bytecode import encode_sum_even
from .ir import Operation, lower, validate
from .native import parse


COMPILER_VERSION = "mx-atom-bootstrap-0.1.0"


class CompileError(ValueError):
    """Source or typed IR is outside the implemented compiler subset."""


def compile_ir(atom_ir) -> bytes:
    try:
        validate(atom_ir)
    except (TypeError, ValueError) as exc:
        raise CompileError(str(exc)) from exc
    if atom_ir.operation is not Operation.SUM_EVEN:
        raise CompileError("Unsupported operation")
    return encode_sum_even()


def compile_source(source: str) -> bytes:
    """Compile a valid ATOM v0.1 source program into deterministic MXBC bytes."""
    try:
        program = parse(source)
        atom_ir = lower(program)
    except (TypeError, ValueError) as exc:
        raise CompileError(str(exc)) from exc
    return compile_ir(atom_ir)


def build_identity(source: str, artifact: bytes) -> dict:
    """Return a non-executable provenance record for an external build report."""
    if type(source) is not str or type(artifact) is not bytes:
        raise CompileError("Expected source text and bytecode bytes")
    return {
        "compiler_version": COMPILER_VERSION,
        "source_sha256": sha256(source.encode("utf-8")).hexdigest(),
        "artifact_sha256": sha256(artifact).hexdigest(),
    }
