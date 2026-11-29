"""Modern ATOM entrypoint: require pinned basmala preface, then typed IR.

Legacy mx.native.parse is retained for old fixtures; this is the strict
forward-looking language API. No claims of a general-purpose compiler.
"""
from __future__ import annotations
from dataclasses import dataclass
from mx.sacred_protocol import BISMILLAH_SHA256, require_basmala
from mx.native import MXProgram, parse, execute

@dataclass(frozen=True)
class InvokedProgram:
    invocation_sha256: str
    parsed: MXProgram

def compile_invoked(source: str) -> InvokedProgram:
    body = require_basmala(source)
    return InvokedProgram(BISMILLAH_SHA256, parse(body))

def run_invoked(program: InvokedProgram, values: list[int]) -> dict:
    if type(program) is not InvokedProgram or program.invocation_sha256 != BISMILLAH_SHA256:
        raise ValueError("Missing verified invocation")
    result = execute(program.parsed,values)
    result["invocation_sha256"] = BISMILLAH_SHA256
    result["canonical_invocation_verified"] = True
    return result
