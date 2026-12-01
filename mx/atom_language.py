"""Modern ATOM entrypoint: require pinned basmala preface, then typed IR.

Legacy mx.native.parse is retained for old fixtures; this is the strict
forward-looking language API. No claims of a general-purpose compiler.
"""
from __future__ import annotations
from dataclasses import dataclass
from hashlib import sha256
from mx.sacred_protocol import BISMILLAH_SHA256, SacredProtocolError, require_basmala
from mx.native import MXProgram, parse, execute

@dataclass(frozen=True)
class InvokedProgram:
    invocation_sha256: str
    parsed: MXProgram
    source: str
    source_sha256: str

def compile_invoked(source: str) -> InvokedProgram:
    body = require_basmala(source)
    try:
        encoded = source.encode('utf-8')
    except UnicodeEncodeError as exc:
        raise SacredProtocolError('Source is not valid UTF-8') from exc
    return InvokedProgram(BISMILLAH_SHA256, parse(body), source,
                          sha256(encoded).hexdigest())

def run_invoked(program: InvokedProgram, values: list[int]) -> dict:
    if type(program) is not InvokedProgram or program.invocation_sha256 != BISMILLAH_SHA256:
        raise ValueError("Missing verified invocation")
    rebuilt = compile_invoked(program.source)
    if rebuilt != program:
        raise ValueError('Invoked program does not match exact source')
    result = execute(rebuilt.parsed, values)
    result['source_sha256'] = rebuilt.source_sha256
    result["invocation_sha256"] = BISMILLAH_SHA256
    result["canonical_invocation_verified"] = True
    return result
