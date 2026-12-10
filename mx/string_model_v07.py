"""Executable Python reference model for the proposed ATOM String contract.

Specification tooling only. This is not an ATOM VM runtime type and emits no
MXBC opcode or artifact.
"""
from __future__ import annotations

from dataclasses import dataclass
import unicodedata

MAX_STRING_BYTES = 65536


class StringModelError(ValueError):
    pass


def _encode(text: str) -> bytes:
    if type(text) is not str:
        raise StringModelError("String input must be text")
    normalized = unicodedata.normalize("NFC", text)
    try:
        raw = normalized.encode("utf-8", errors="strict")
    except UnicodeEncodeError as exc:
        raise StringModelError("String contains an invalid Unicode scalar") from exc
    if len(raw) > MAX_STRING_BYTES:
        raise StringModelError("String exceeds the configured UTF-8 byte limit")
    return raw


@dataclass(frozen=True)
class StringValue:
    """Immutable, owned, NFC-normalized UTF-8 byte sequence."""
    _bytes: bytes

    def __post_init__(self):
        if type(self._bytes) is not bytes or len(self._bytes) > MAX_STRING_BYTES:
            raise StringModelError("Invalid owned UTF-8 payload")
        try:
            decoded = self._bytes.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise StringModelError("Invalid UTF-8 payload") from exc
        if unicodedata.normalize("NFC", decoded) != decoded:
            raise StringModelError("String payload must be NFC")

    @classmethod
    def from_text(cls, text: str) -> "StringValue":
        return cls(_encode(text))

    @property
    def byte_length(self) -> int:
        return len(self._bytes)

    @property
    def text(self) -> str:
        return self._bytes.decode("utf-8", errors="strict")

    def equals(self, other: "StringValue") -> bool:
        if not isinstance(other, StringValue):
            raise StringModelError("String equality requires StringValue")
        return self._bytes == other._bytes

    def concat(self, other: "StringValue") -> "StringValue":
        if not isinstance(other, StringValue):
            raise StringModelError("Concatenation requires StringValue")
        if self.byte_length + other.byte_length > MAX_STRING_BYTES:
            raise StringModelError("Concatenation exceeds the UTF-8 byte limit")
        try:
            return StringValue.from_text(self.text + other.text)
        except MemoryError as exc:
            raise StringModelError("String allocation failed") from exc

    def borrow(self, start: int = 0, end: int | None = None) -> "StringView":
        stop = self.byte_length if end is None else end
        if type(start) is not int or type(stop) is not int or not 0 <= start <= stop <= self.byte_length:
            raise StringModelError("Borrowed byte range is out of bounds")
        try:
            self._bytes[:start].decode("utf-8")
            self._bytes[:stop].decode("utf-8")
        except UnicodeDecodeError as exc:
            raise StringModelError("Borrowed range splits a UTF-8 code point") from exc
        return StringView(self, start, stop)

    def abi_pair(self) -> tuple[bytes, int]:
        """Borrowed ABI view: immutable bytes plus explicit byte length."""
        return self._bytes, self.byte_length


@dataclass(frozen=True)
class StringView:
    """Borrowed immutable view retaining its owner for lifetime safety."""
    owner: StringValue
    start: int
    end: int

    @property
    def byte_length(self) -> int:
        return self.end - self.start

    @property
    def text(self) -> str:
        return self.owner._bytes[self.start:self.end].decode("utf-8")


class StringBuffer:
    """Separate mutable builder; freeze() transfers a snapshot into StringValue."""
    def __init__(self, initial: str = ""):
        self._parts = []
        self._byte_length = 0
        if initial:
            self.append(initial)

    @property
    def byte_length(self) -> int:
        return self._byte_length

    def append(self, value: str | StringValue) -> None:
        raw = value._bytes if isinstance(value, StringValue) else _encode(value)
        total = self._byte_length + len(raw)
        if total > MAX_STRING_BYTES:
            raise StringModelError("Mutable buffer exceeds the UTF-8 byte limit")
        try:
            self._parts.append(raw)
        except MemoryError as exc:
            raise StringModelError("String buffer allocation failed") from exc
        self._byte_length = total

    def freeze(self) -> StringValue:
        try:
            return StringValue.from_text(b"".join(self._parts).decode("utf-8"))
        except MemoryError as exc:
            raise StringModelError("String freeze allocation failed") from exc
