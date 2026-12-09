import hashlib
import json
import unittest
from pathlib import Path

from mx.atom_language import compile_invoked, run_invoked
from mx.native import EXAMPLE, MXError, parse
from mx.sacred_protocol import BISMILLAH, INVOCATION, text_fingerprint


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "research" / "cleanheart" / "evidence-record.schema.json"
ISTIADHAH = "أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ"
BASMALAH = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"


class CleanHeartContractTests(unittest.TestCase):
    def test_evidence_schema_is_valid_json_and_declares_required_contract(self):
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(schema["properties"]["schema_version"]["const"], "0.1.0")
        required = set(schema["required"])
        self.assertTrue({
            "claim", "evidence", "method", "confidence", "counterexamples",
            "teachable_rule", "open_question", "correction", "status"
        }.issubset(required))
        self.assertIn("SHARED_VERIFIED", schema["properties"]["status"]["enum"])
        self.assertIn("INDEPENDENTLY_REPRODUCED", schema["properties"]["status"]["enum"])

    def test_evidence_schema_rejects_implicit_extra_fields(self):
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertFalse(schema["additionalProperties"])
        self.assertFalse(schema["properties"]["evidence"]["items"]["additionalProperties"])

    def test_arabic_source_forms_are_preserved_exactly(self):
        self.assertEqual(BASMALAH, BISMILLAH)
        self.assertEqual(BASMALAH.encode("utf-8").decode("utf-8"), BASMALAH)
        self.assertEqual(ISTIADHAH.encode("utf-8").decode("utf-8"), ISTIADHAH)
        self.assertEqual(text_fingerprint(BASMALAH)["utf8_sha256"],
                         hashlib.sha256(BASMALAH.encode("utf-8")).hexdigest())
        self.assertEqual(text_fingerprint(ISTIADHAH)["utf8_sha256"],
                         hashlib.sha256(ISTIADHAH.encode("utf-8")).hexdigest())

    def test_existing_micro_program_executes_only_the_supported_operation(self):
        program = compile_invoked(INVOCATION + EXAMPLE)
        result = run_invoked(program, [1, 2, 4])
        self.assertEqual(result["result"], 6)
        self.assertTrue(result["canonical_invocation_verified"])
        self.assertEqual(result["source_sha256"],
                         hashlib.sha256((INVOCATION + EXAMPLE).encode("utf-8")).hexdigest())

    def test_proposed_cleanheart_block_syntax_is_not_misrepresented_as_supported(self):
        proposed = (
            INVOCATION
            + 'research "MX-ATOM-CLEANHEART-002" {\n'
            + '    status: exploratory\n'
            + '}\n'
        )
        with self.assertRaises(MXError):
            parse(proposed[len(INVOCATION):])

    def test_evidence_schema_cannot_be_treated_as_truth_verification(self):
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertIn("description", schema)
        self.assertIn("does not prove", schema["description"].lower())


if __name__ == "__main__":
    unittest.main()
