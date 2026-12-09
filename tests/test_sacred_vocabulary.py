import unittest
import unicodedata

from mx.sacred_vocabulary import (
    load_registry, validate_registry, resolve_keyword, get_by_stable_id,
    is_globally_reserved, normalize_alias,
)


class SacredVocabularyRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = load_registry()
        cls.entries = cls.registry["entries"]

    def test_registry_has_exactly_100_entries(self):
        self.assertEqual(len(self.entries), 100)

    def test_registry_has_99_asma_and_one_separate_prophet_name(self):
        self.assertEqual(sum(e["category"] == "ASMA_UL_HUSNA" for e in self.entries), 99)
        prophet = [e for e in self.entries if e["category"] == "PROPHET_NAME_NOT_ASMA_UL_HUSNA"]
        self.assertEqual(len(prophet), 1)
        self.assertEqual(prophet[0]["arabic_name"], "مُحَمَّد")
        self.assertEqual(prophet[0]["ordinal"], 100)

    def test_all_stable_ids_and_identifiers_are_unique(self):
        for field in ("stable_id", "atom_keyword_identifier"):
            values = [e[field] for e in self.entries]
            self.assertEqual(len(values), len(set(values)))

    def test_aliases_are_unique_per_language(self):
        for lang in ("ar", "bn", "en"):
            values = [normalize_alias(a) for e in self.entries for a in e["aliases"][lang]]
            self.assertEqual(len(values), len(set(values)))

    def test_arabic_harakat_and_codepoints_are_preserved(self):
        entry = get_by_stable_id("ATOM.SACRED.ASM-001")
        self.assertEqual(entry["arabic_name"], "الرَّحْمَٰنُ")
        self.assertIn("U+0651", entry["arabic_unicode_codepoints"])
        self.assertEqual("".join(chr(int(cp[2:], 16)) for cp in entry["arabic_unicode_codepoints"]), entry["arabic_name"])

    def test_nfc_alias_lookup_keeps_harakat(self):
        entry = resolve_keyword("ar", "الرَّحْمَٰنُ")
        self.assertEqual(entry["stable_id"], "ATOM.SACRED.ASM-001")
        self.assertEqual(normalize_alias("مُحَمَّد"), "مُحَمَّد")

    def test_bengali_and_english_aliases_resolve_to_same_stable_entry(self):
        bn = resolve_keyword("bn", "আর-রহমান")
        en = resolve_keyword("en", "sacred.asma_001")
        self.assertEqual(bn["stable_id"], en["stable_id"])

    def test_muhammad_is_separate_from_asma_registry_category(self):
        entry = resolve_keyword("ar", "مُحَمَّد")
        self.assertEqual(entry["category"], "PROPHET_NAME_NOT_ASMA_UL_HUSNA")
        self.assertEqual(entry["stable_id"], "ATOM.SACRED.PROPHET-MUHAMMAD-001")

    def test_sacred_names_are_not_global_reserved_keywords(self):
        self.assertFalse(is_globally_reserved("الرَّحْمَٰنُ"))
        self.assertFalse(is_globally_reserved("মুহাম্মাদ"))

    def test_semantics_are_proposals_and_never_runtime_opcodes(self):
        for entry in self.entries:
            semantic = entry["proposed_programming_semantics"]
            self.assertEqual(semantic["status"], "OWNER_REVIEW_REQUIRED_NOT_EXECUTABLE")
            self.assertIsNone(semantic["runtime_binding"])

    def test_registry_structural_validation(self):
        self.assertEqual(validate_registry(self.registry), [])

    def test_bidi_controls_are_rejected_by_validation(self):
        bad = {**self.registry, "entries": [dict(e) for e in self.entries]}
        bad["entries"][0] = dict(bad["entries"][0])
        bad["entries"][0]["arabic_name"] += "\u202e"
        bad["entries"][0]["arabic_unicode_codepoints"] = ["U+" + f"{ord(ch):04X}" for ch in bad["entries"][0]["arabic_name"]]
        self.assertTrue(any("bidi control" in error for error in validate_registry(bad)))


if __name__ == "__main__":
    unittest.main()
