"""Executable conformance tests for the proposed String reference model only."""
import unittest

from mx.string_model_v07 import (
    MAX_STRING_BYTES, StringBuffer, StringModelError, StringValue,
)


class StringReferenceModelV07Tests(unittest.TestCase):
    def test_utf8_representation_and_explicit_byte_length(self):
        value = StringValue.from_text("বাংলা")
        raw, length = value.abi_pair()
        self.assertEqual(raw, "বাংলা".encode("utf-8"))
        self.assertEqual(length, len(raw))
        self.assertEqual(value.byte_length, length)

    def test_nfc_normalization_and_equality(self):
        composed = StringValue.from_text("é")
        decomposed = StringValue.from_text("e\u0301")
        self.assertTrue(composed.equals(decomposed))
        self.assertEqual(composed.text, "é")

    def test_immutable_owned_value(self):
        value = StringValue.from_text("atom")
        with self.assertRaises(Exception):
            value._bytes = b"changed"
        self.assertEqual(value.text, "atom")

    def test_concat_preserves_utf8_and_length(self):
        value = StringValue.from_text("আ").concat(StringValue.from_text("টম"))
        self.assertEqual(value.text, "আটম")
        self.assertEqual(value.byte_length, len("আটম".encode("utf-8")))

    def test_empty_string_is_valid(self):
        value = StringValue.from_text("")
        self.assertEqual(value.byte_length, 0)
        self.assertEqual(value.text, "")

    def test_borrowed_view_retains_owner_and_reads_slice(self):
        owner = StringValue.from_text("hello")
        view = owner.borrow(1, 4)
        self.assertIs(view.owner, owner)
        self.assertEqual(view.text, "ell")

    def test_borrow_rejects_out_of_bounds(self):
        with self.assertRaises(StringModelError):
            StringValue.from_text("abc").borrow(0, 4)

    def test_borrow_rejects_split_codepoint(self):
        with self.assertRaises(StringModelError):
            StringValue.from_text("é").borrow(0, 1)

    def test_mutable_buffer_freezes_immutable_snapshot(self):
        buffer = StringBuffer("atom")
        buffer.append(" language")
        snapshot = buffer.freeze()
        buffer.append(" runtime")
        self.assertEqual(snapshot.text, "atom language")
        self.assertEqual(buffer.freeze().text, "atom language runtime")

    def test_allocation_and_bounds_limit(self):
        with self.assertRaises(StringModelError):
            StringValue.from_text("x" * (MAX_STRING_BYTES + 1))
        with self.assertRaises(StringModelError):
            StringValue.from_text("x" * MAX_STRING_BYTES).concat(StringValue.from_text("y"))

    def test_equality_rejects_non_string_values(self):
        with self.assertRaises(StringModelError):
            StringValue.from_text("x").equals("x")

    def test_constructor_rejects_noncanonical_or_invalid_utf8(self):
        with self.assertRaises(StringModelError):
            StringValue(b"\xff")
        with self.assertRaises(StringModelError):
            StringValue("not bytes")


if __name__ == "__main__":
    unittest.main()
