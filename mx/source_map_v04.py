"""Exact original-source mapping for ATOM v0.4 transformed frontends.

Offsets are Unicode code-point indices at the API boundary and UTF-8 byte
offsets in emitted diagnostics. Every transformed character carries an
original half-open span; inserted syntax maps to a zero-width anchor.
"""
from __future__ import annotations

from dataclasses import dataclass
import unicodedata
from difflib import SequenceMatcher


@dataclass(frozen=True, order=True)
class SourceLocationV04:
    line: int
    character_column: int
    byte_column: int
    start_char: int
    end_char: int
    start_utf8: int
    end_utf8: int
    end_line: int
    end_character_column: int
    end_byte_column: int


class SourceMapV04:
    """Maps transformed character spans back to exact original-source spans."""

    def __init__(self, original: str, transformed: str, origins):
        if not isinstance(original, str) or not isinstance(transformed, str):
            raise TypeError("source map inputs must be strings")
        normalized = tuple((int(a), int(b)) for a, b in origins)
        if len(normalized) != len(transformed):
            raise ValueError("one origin span is required for every transformed character")
        previous = 0
        for start, end in normalized:
            if start < 0 or end < start or end > len(original):
                raise ValueError("origin span is outside original source")
            if start < previous:
                raise ValueError("origin spans must be monotonic")
            previous = start
        self.original = original
        self.transformed = transformed
        self._origins = normalized
        self._line_starts = [0]
        for index, char in enumerate(original):
            if char == "\n":
                self._line_starts.append(index + 1)
            elif char == "\r" and (index + 1 == len(original) or original[index + 1] != "\n"):
                self._line_starts.append(index + 1)

    @classmethod
    def identity(cls, source: str):
        return cls(source, source, ((i, i + 1) for i in range(len(source))))

    @classmethod
    def from_chunks(cls, original: str, chunks):
        """Build a map from (replacement_text, original_start, original_end) chunks."""
        output = []
        origins = []
        for text, start, end in chunks:
            if not isinstance(text, str):
                raise TypeError("replacement chunks must contain text")
            if not (0 <= start <= end <= len(original)):
                raise ValueError("chunk origin is outside original source")
            output.append(text)
            origins.extend((start, end) for _ in text)
        return cls(original, "".join(output), origins)

    @classmethod
    def from_text_diff(cls, original: str, transformed: str):
        """Map arbitrary deterministic rewrites using equal/replace/insert spans."""
        matcher = SequenceMatcher(a=original, b=transformed, autojunk=False)
        origins = [None] * len(transformed)
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == "equal":
                for delta in range(j2 - j1):
                    origins[j1 + delta] = (i1 + delta, i1 + delta + 1)
            elif tag == "replace":
                for index in range(j1, j2):
                    origins[index] = (i1, i2)
            elif tag == "insert":
                for index in range(j1, j2):
                    origins[index] = (i1, i1)
        return cls(original, transformed, tuple(item for item in origins if item is not None))

    @classmethod
    def from_generated_line_map(cls, original: str, transformed: str, generated_to_original_line):
        """Build exact line-anchored origins for indentation lowering output."""
        original_lines = original.splitlines(keepends=True)
        generated_lines = transformed.splitlines(keepends=True)
        line_starts = []
        offset = 0
        for line in original_lines:
            line_starts.append(offset)
            offset += len(line)
        if len(generated_lines) != len(generated_to_original_line):
            raise ValueError("generated line map length does not match transformed source")
        origins = []
        for index, (generated_line, original_line_number) in enumerate(
                zip(generated_lines, generated_to_original_line)):
            if not 1 <= original_line_number <= len(original_lines):
                raise ValueError("generated line maps outside original source")
            original_line = original_lines[original_line_number - 1]
            line_start = line_starts[original_line_number - 1]
            if generated_line.strip() == "}":
                has_following_source_line = any(
                    item.strip() != "}" for item in generated_lines[index + 1:]
                )
                anchor = line_start if has_following_source_line else len(original)
                origins.extend((anchor, anchor) for _ in generated_line)
                continue
            local = cls.from_text_diff(original_line, generated_line)
            origins.extend((line_start + start, line_start + end)
                           for start, end in local._origins)
        return cls(original, transformed, origins)

    @classmethod
    def compose(cls, previous, following):
        """Compose original→intermediate and intermediate→final origin maps."""
        if following.original != previous.transformed:
            raise ValueError("source maps cannot be composed: intermediate source differs")
        origins = []
        for start, end in following._origins:
            location = previous.map_span(start, end)
            origins.append((location.start_char, location.end_char))
        return cls(previous.original, following.transformed, origins)

    @classmethod
    def normalize_nfc(cls, source: str):
        """Normalize Unicode by combining cluster while retaining source spans."""
        output = []
        origins = []
        i = 0
        while i < len(source):
            start = i
            i += 1
            while i < len(source) and unicodedata.category(source[i]).startswith("M"):
                i += 1
            cluster = source[start:i]
            normalized = unicodedata.normalize("NFC", cluster)
            output.append(normalized)
            origins.extend((start, i) for _ in normalized)
        transformed = "".join(output)
        return transformed, cls(source, transformed, origins)

    def _coordinate(self, char_offset: int):
        import bisect
        offset = max(0, min(char_offset, len(self.original)))
        line_index = bisect.bisect_right(self._line_starts, offset) - 1
        line_start = self._line_starts[line_index]
        prefix = self.original[line_start:offset]
        line = line_index + 1
        character_column = len(prefix) + 1
        byte_column = len(prefix.encode("utf-8")) + 1
        utf8_offset = len(self.original[:offset].encode("utf-8"))
        return line, character_column, byte_column, utf8_offset

    def map_span(self, transformed_start: int, transformed_end: int):
        if not (0 <= transformed_start <= transformed_end <= len(self.transformed)):
            raise ValueError("transformed span is out of range")
        if transformed_start == transformed_end:
            if transformed_start < len(self._origins):
                anchor = self._origins[transformed_start][0]
            elif self._origins:
                anchor = self._origins[-1][1]
            else:
                anchor = 0
            original_start = original_end = anchor
        else:
            selected = self._origins[transformed_start:transformed_end]
            original_start = min(item[0] for item in selected)
            original_end = max(item[1] for item in selected)
        line, char_col, byte_col, utf8_start = self._coordinate(original_start)
        end_line, end_char_col, end_byte_col, utf8_end = self._coordinate(original_end)
        return SourceLocationV04(
            line, char_col, byte_col, original_start, original_end,
            utf8_start, utf8_end, end_line, end_char_col, end_byte_col,
        )

    def _character_index_for_utf8(self, byte_offset: int):
        if byte_offset < 0:
            raise ValueError("UTF-8 offset cannot be negative")
        consumed = 0
        for index, char in enumerate(self.transformed):
            if consumed == byte_offset:
                return index
            consumed += len(char.encode("utf-8"))
            if consumed > byte_offset:
                raise ValueError("UTF-8 offset splits a Unicode scalar")
        if consumed == byte_offset:
            return len(self.transformed)
        raise ValueError("UTF-8 offset exceeds transformed source")

    def map_utf8_span(self, transformed_start_utf8: int, transformed_end_utf8: int):
        """Map parser/lexer byte offsets without confusing them with character indices."""
        start = self._character_index_for_utf8(transformed_start_utf8)
        end = self._character_index_for_utf8(transformed_end_utf8)
        return self.map_span(start, end)

    def original_offset_for_transformed_character(self, index: int):
        if not 0 <= index < len(self._origins):
            raise IndexError(index)
        return self._origins[index]
