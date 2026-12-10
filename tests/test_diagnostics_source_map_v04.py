import unittest
import unicodedata

from mx.source_map_v04 import SourceMapV04
from mx.diagnostics_v04 import DiagnosticBagV04


class SourceMapV04Tests(unittest.TestCase):
    def test_identity_map_ascii(self):
        source = "abc"
        loc = SourceMapV04.identity(source).map_span(1, 2)
        self.assertEqual((loc.start_char, loc.end_char), (1, 2))

    def test_identity_map_utf8_offset(self):
        loc = SourceMapV04.identity("কx").map_span(1, 2)
        self.assertEqual(loc.start_utf8, len("ক".encode("utf-8")))

    def test_character_and_byte_columns_are_distinct(self):
        loc = SourceMapV04.identity("কx").map_span(1, 2)
        self.assertEqual(loc.character_column, 2)
        self.assertEqual(loc.byte_column, 4)

    def test_arabic_harakat_span_preserved(self):
        source = "الرَّحْمَٰنُ"
        loc = SourceMapV04.identity(source).map_span(0, len(source))
        self.assertEqual((loc.start_char, loc.end_char), (0, len(source)))

    def test_bengali_combining_marks_span_preserved(self):
        source = "কি"
        loc = SourceMapV04.identity(source).map_span(0, len(source))
        self.assertEqual(loc.end_char, len(source))

    def test_nfc_normalization_maps_to_original_cluster(self):
        source = unicodedata.normalize("NFD", "é")
        normalized, mapping = SourceMapV04.normalize_nfc(source)
        self.assertEqual(normalized, "é")
        loc = mapping.map_span(0, len(normalized))
        self.assertEqual((loc.start_char, loc.end_char), (0, len(source)))

    def test_multiline_mapping(self):
        loc = SourceMapV04.identity("a\nকx").map_span(2, 3)
        self.assertEqual((loc.line, loc.character_column), (2, 1))
        self.assertEqual(loc.byte_column, 1)

    def test_crlf_line_mapping(self):
        loc = SourceMapV04.identity("a\r\nb").map_span(3, 4)
        self.assertEqual(loc.line, 2)

    def test_translated_keyword_maps_back(self):
        mapping = SourceMapV04.from_chunks("কাজ x", [("fn", 0, 3), (" x", 3, 5)])
        loc = mapping.map_span(0, 2)
        self.assertEqual((loc.start_char, loc.end_char), (0, 3))

    def test_inserted_inferred_annotation_has_zero_width_origin(self):
        mapping = SourceMapV04.from_chunks("let x = 1", [
            ("let x", 0, 5), (": Int", 5, 5), (" = 1", 5, 9)
        ])
        loc = mapping.map_span(5, 10)
        self.assertEqual((loc.start_char, loc.end_char), (5, 5))

    def test_text_diff_maps_rewritten_keyword_to_original_token(self):
        mapping = SourceMapV04.from_text_diff("কাজ main():", "fn main() {")
        loc = mapping.map_span(0, 2)
        self.assertEqual((loc.start_char, loc.end_char), (0, 3))

    def test_utf8_span_maps_without_treating_bytes_as_characters(self):
        mapping = SourceMapV04.identity("কx")
        loc = mapping.map_utf8_span(3, 4)
        self.assertEqual((loc.start_char, loc.end_char), (1, 2))

    def test_utf8_span_rejects_split_multibyte_scalar(self):
        mapping = SourceMapV04.identity("কx")
        with self.assertRaises(ValueError):
            mapping.map_utf8_span(1, 2)

    def test_empty_transformed_source_mapping(self):
        loc = SourceMapV04.identity("").map_span(0, 0)
        self.assertEqual((loc.start_char, loc.end_char), (0, 0))

    def test_invalid_origin_length_rejected(self):
        with self.assertRaises(ValueError):
            SourceMapV04("abc", "abcd", [(0, 1)])

    def test_out_of_range_origin_rejected(self):
        with self.assertRaises(ValueError):
            SourceMapV04("a", "x", [(0, 2)])

    def test_non_monotonic_origin_rejected(self):
        with self.assertRaises(ValueError):
            SourceMapV04("abc", "xy", [(2, 3), (0, 1)])

    def test_invalid_transformed_span_rejected(self):
        with self.assertRaises(ValueError):
            SourceMapV04.identity("a").map_span(0, 2)

    def test_composed_maps_preserve_original_unicode_origin_through_two_rewrites(self):
        original = "কাজ x = 1"
        first = SourceMapV04.from_chunks(original, [
            ("fn", 0, 3), (" x = 1", 3, len(original))
        ])
        second = SourceMapV04.from_chunks(first.transformed, [
            ("fn x", 0, 4), (" {", 4, 4), (" = 1", 4, len(first.transformed))
        ])
        composed = SourceMapV04.compose(first, second)
        location = composed.map_span(0, 2)
        self.assertEqual((location.start_char, location.end_char), (0, 3))
        self.assertEqual(location.start_utf8, 0)


class DiagnosticBagV04Tests(unittest.TestCase):
    def test_collects_multiple_independent_errors(self):
        bag = DiagnosticBagV04()
        bag.add("E001", "name", "undefined a")
        bag.add("E002", "type", "bad type")
        self.assertEqual(len(bag.diagnostics), 2)

    def test_deduplicates_same_error(self):
        bag = DiagnosticBagV04()
        bag.add("E001", "name", "undefined a")
        bag.add("E001", "name", "undefined a")
        self.assertEqual(len(bag.diagnostics), 1)

    def test_different_codes_are_not_deduplicated(self):
        bag = DiagnosticBagV04()
        bag.add("E001", "name", "bad")
        bag.add("E002", "name", "bad")
        self.assertEqual(len(bag.diagnostics), 2)

    def test_deterministic_source_order(self):
        mapping = SourceMapV04.identity("abcdef")
        bag = DiagnosticBagV04(mapping)
        bag.add("E2", "type", "later", transformed_span=(4, 5))
        bag.add("E1", "name", "earlier", transformed_span=(1, 2))
        self.assertEqual([d.code for d in bag.diagnostics], ["E1", "E2"])

    def test_stable_order_for_same_position(self):
        bag = DiagnosticBagV04()
        bag.add("E2", "type", "b")
        bag.add("E1", "type", "a")
        self.assertEqual([d.code for d in bag.diagnostics], ["E1", "E2"])

    def test_invalid_binding_suppresses_cascade(self):
        bag = DiagnosticBagV04()
        bag.mark_invalid_symbol("broken")
        bag.add("E100", "name", "undefined broken", symbol="broken", cascade=True)
        self.assertEqual(len(bag.diagnostics), 0)

    def test_independent_error_not_suppressed_by_invalid_binding(self):
        bag = DiagnosticBagV04()
        bag.mark_invalid_symbol("broken")
        bag.add("E200", "type", "bad independent expression", symbol="other", cascade=True)
        self.assertEqual(len(bag.diagnostics), 1)

    def test_diagnostic_location_uses_original_utf8_coordinates(self):
        mapping = SourceMapV04.identity("কx")
        bag = DiagnosticBagV04(mapping)
        item = bag.add("E001", "name", "missing", transformed_span=(1, 2))
        self.assertEqual(item.location.byte_column, 4)

    def test_has_errors_tracks_severity(self):
        bag = DiagnosticBagV04()
        bag.add("W001", "lint", "warning", severity="warning")
        self.assertFalse(bag.has_errors)
        bag.add("E001", "type", "error")
        self.assertTrue(bag.has_errors)

    def test_structured_diagnostics_export(self):
        bag = DiagnosticBagV04()
        bag.add("E001", "name", "missing")
        self.assertEqual(bag.as_dicts()[0]["code"], "E001")

    def test_phase_is_preserved_in_canonical_diagnostic(self):
        bag = DiagnosticBagV04()
        item = bag.add("P001", "syntax", "bad syntax", phase="parser")
        self.assertEqual(item.phase, "parser")
        self.assertEqual(bag.as_dicts()[0]["phase"], "parser")

    def test_same_message_from_different_phases_is_not_collapsed(self):
        bag = DiagnosticBagV04()
        bag.add("E001", "type", "invalid", phase="inference")
        bag.add("E001", "type", "invalid", phase="semantic")
        self.assertEqual(len(bag.diagnostics), 2)


if __name__ == "__main__":
    unittest.main()
