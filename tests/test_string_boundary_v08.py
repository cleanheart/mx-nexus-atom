"""V0.8 boundary/ownership conformance preparation for the Python String model only."""
import unicodedata
import unittest

from mx.string_model_v07 import StringModelError, StringValue, StringBuffer


class StringBoundaryPreparationV08Tests(unittest.TestCase):
    def test_invalid_utf8_classes_are_rejected(self):
        for raw in (b"\xc0\xaf", b"\xed\xa0\x80", b"\xf4\x90\x80\x80", b"\xe2\x82"):
            with self.subTest(raw=raw), self.assertRaises(StringModelError):
                StringValue(raw)

    def test_nfc_normalization_across_concat_boundary(self):
        value = StringValue.from_text("e").concat(StringValue.from_text("\u0301"))
        self.assertEqual(value.text, "é")
        self.assertEqual(value.text, unicodedata.normalize("NFC", "e\u0301"))

    def test_embedded_nul_is_data_not_terminator(self):
        value = StringValue.from_text("a\x00b")
        self.assertEqual(value.text, "a\x00b")
        self.assertEqual(value.byte_length, 3)

    def test_byte_scalar_and_grapheme_measures_are_distinct(self):
        value = StringValue.from_text("👨‍👩‍👧‍👦")
        self.assertEqual(value.byte_length, len(value.text.encode("utf-8")))
        self.assertGreater(len(value.text), 1)
        # This family emoji is a single grapheme cluster in common Unicode grapheme rules;
        # the model intentionally exposes byte length, not a grapheme-count API.

    def test_borrowed_view_keeps_owner_and_is_immutable(self):
        owner = StringValue.from_text("বাংলা")
        view = owner.borrow(0, owner.byte_length)
        self.assertIs(view.owner, owner)
        with self.assertRaises(Exception):
            view.start = 1
        self.assertEqual(view.text, "বাংলা")

    def test_builder_snapshot_does_not_alias_mutable_storage(self):
        builder = StringBuffer("first")
        frozen = builder.freeze()
        builder.append(" second")
        self.assertEqual(frozen.text, "first")
        self.assertEqual(builder.freeze().text, "first second")


if __name__ == "__main__":
    unittest.main()
