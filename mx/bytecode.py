"""Canonical MXBC v1 bytecode codec. No host capabilities or dynamic loading."""
from dataclasses import dataclass
from hashlib import sha256
import hmac
import struct

MAGIC = b"MXBC"
MAJOR = 1
MINOR = 0
FLAGS = 0
PAYLOAD = bytes((0x01, 0xFF))  # SUM_EVEN, HALT
HEADER = struct.Struct(">4sBBHI")
DIGEST_SIZE = 32
ARTIFACT_SIZE = HEADER.size + len(PAYLOAD) + DIGEST_SIZE


class BytecodeError(ValueError):
    """Malformed, unsupported, or non-canonical MXBC artifact."""


@dataclass(frozen=True)
class BytecodeProgram:
    major: int
    minor: int
    flags: int
    instructions: tuple[int, ...]
    payload_sha256: str


def encode_sum_even() -> bytes:
    """Return the single canonical v1 SUM_EVEN artifact."""
    header = HEADER.pack(MAGIC, MAJOR, MINOR, FLAGS, len(PAYLOAD))
    return header + PAYLOAD + sha256(PAYLOAD).digest()


def decode(data: bytes) -> BytecodeProgram:
    """Decode only the exact canonical v1 instruction sequence."""
    if type(data) is not bytes:
        raise BytecodeError("Artifact must be exact bytes")
    if len(data) != ARTIFACT_SIZE:
        raise BytecodeError("Invalid artifact length")
    magic, major, minor, flags, payload_len = HEADER.unpack(data[:HEADER.size])
    if magic != MAGIC:
        raise BytecodeError("Invalid bytecode magic")
    if (major, minor) != (MAJOR, MINOR):
        raise BytecodeError("Unsupported bytecode version")
    if flags != FLAGS:
        raise BytecodeError("Unsupported bytecode flags")
    if payload_len != len(PAYLOAD):
        raise BytecodeError("Invalid payload length")
    payload_start = HEADER.size
    payload = data[payload_start:payload_start + payload_len]
    digest = data[-DIGEST_SIZE:]
    if not hmac.compare_digest(sha256(payload).digest(), digest):
        raise BytecodeError("Payload digest mismatch")
    if payload != PAYLOAD:
        raise BytecodeError("Unknown or non-canonical instruction sequence")
    return BytecodeProgram(major, minor, flags, tuple(payload),
                           sha256(payload).hexdigest())
