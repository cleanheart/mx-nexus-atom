import hashlib
import json
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError

from mx.atom_language import compile_invoked, run_invoked
from mx.native import EXAMPLE, MXError, parse
from mx.sacred_protocol import (
    BISMILLAH,
    INVOCATION,
    SacredProtocolError,
    text_fingerprint,
)

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "research" / "cleanheart" / "evidence-record.schema.json"
AGENT_SCHEMA_PATH = ROOT / "research" / "cleanheart" / "agent-execution-receipt.schema.json"
AGENT_MANIFEST_PATH = ROOT / "research" / "cleanheart" / "agent-execution-receipts.MX-ATOM-CLEANHEART-003.json"
ISTIADHAH = "أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ"
BASMALAH = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"


def load_schema():
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def valid_evidence_record():
    return {
        "schema_version": "0.1.0",
        "record_id": "ev-001",
        "mission_id": "MX-ATOM-CLEANHEART-003",
        "claim": "The source file matches its recorded digest.",
        "evidence": [{
            "source_id": "source-001",
            "locator": "source.txt",
            "sha256": "a" * 64,
        }],
        "method": {
            "name": "sha256",
            "version": "1",
            "parameters": {"encoding": "UTF-8"},
        },
        "confidence": {
            "label": "MEDIUM",
            "rationale": "A digest comparison was reproduced.",
        },
        "counterexamples": [],
        "teachable_rule": "Hash the exact source bytes.",
        "open_question": [],
        "correction": None,
        "status": "SOURCE_CHECKED",
    }


class CleanHeartContractTests(unittest.TestCase):
    def test_evidence_schema_is_valid_json_schema_2020_12(self):
        schema = load_schema()
        Draft202012Validator.check_schema(schema)
        self.assertEqual(schema["$schema"], "https://json-schema.org/draft/2020-12/schema")
        self.assertEqual(schema["properties"]["schema_version"]["const"], "0.1.0")
        self.assertIn("SHARED_VERIFIED", schema["properties"]["status"]["enum"])
        self.assertIn("INDEPENDENTLY_REPRODUCED", schema["properties"]["status"]["enum"])

    def test_valid_evidence_sample_passes_real_json_schema_validator(self):
        Draft202012Validator(load_schema()).validate(valid_evidence_record())

    def test_invalid_evidence_sample_is_rejected_by_real_json_schema_validator(self):
        record = valid_evidence_record()
        record["evidence"][0]["sha256"] = "not-a-sha256"
        with self.assertRaises(ValidationError):
            Draft202012Validator(load_schema()).validate(record)

    def test_extra_evidence_fields_are_rejected_by_schema(self):
        record = valid_evidence_record()
        record["unexpected"] = "must be rejected"
        with self.assertRaises(ValidationError):
            Draft202012Validator(load_schema()).validate(record)

    def test_arabic_source_forms_are_preserved_as_exact_utf8(self):
        self.assertEqual(BASMALAH, BISMILLAH)
        for source in (BASMALAH, ISTIADHAH):
            encoded = source.encode("utf-8")
            self.assertEqual(encoded.decode("utf-8"), source)
            self.assertEqual(
                text_fingerprint(source)["utf8_sha256"],
                hashlib.sha256(encoded).hexdigest(),
            )
            self.assertEqual(text_fingerprint(source)["codepoints"], len(source))
            self.assertEqual(text_fingerprint(source)["utf8_bytes"], len(encoded))

    def test_arabic_source_tampering_changes_digest(self):
        original = text_fingerprint(BASMALAH)["utf8_sha256"]
        changed = text_fingerprint(BASMALAH + "ا")["utf8_sha256"]
        self.assertNotEqual(original, changed)

    def test_unpaired_surrogate_is_rejected_not_silently_rewritten(self):
        with self.assertRaises(SacredProtocolError):
            text_fingerprint("invalid-" + chr(0xD800))

    def test_existing_supported_atom_micro_program_executes(self):
        program = compile_invoked(INVOCATION + EXAMPLE)
        result = run_invoked(program, [1, 2, 4])
        self.assertEqual(result["result"], 6)
        self.assertTrue(result["canonical_invocation_verified"])
        self.assertEqual(
            result["source_sha256"],
            hashlib.sha256((INVOCATION + EXAMPLE).encode("utf-8")).hexdigest(),
        )

    def test_proposed_cleanheart_block_syntax_is_rejected_by_current_parser(self):
        proposed = (
            'research "MX-ATOM-CLEANHEART-003" {\n'
            "    status: exploratory\n"
            "}\n"
        )
        with self.assertRaises(MXError):
            parse(proposed)

    def test_agent_receipt_schema_and_not_run_manifest_validate(self):
        agent_schema = json.loads(AGENT_SCHEMA_PATH.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(agent_schema)
        manifest = json.loads(AGENT_MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest["independent_agent_receipt_count"], 0)
        self.assertEqual(len(manifest["receipts"]), 5)
        validator = Draft202012Validator(agent_schema)
        for receipt in manifest["receipts"]:
            validator.validate(receipt)
            self.assertEqual(receipt["status"], "NOT_RUN")

    def test_completed_agent_receipt_requires_bismillah_admission(self):
        agent_schema = json.loads(AGENT_SCHEMA_PATH.read_text(encoding="utf-8"))
        manifest = json.loads(AGENT_MANIFEST_PATH.read_text(encoding="utf-8"))
        receipt = dict(manifest["receipts"][0])
        receipt.update({
            "status": "COMPLETED",
            "provider": "example-provider",
            "model": "example-model",
            "run_id": "run-123",
            "bismillah_admission": "FAIL",
            "first_response_prefix": "Hello",
            "input_sha256": "a" * 64,
            "output_sha256": "b" * 64,
            "started_at": "2026-12-09T00:00:00Z",
            "completed_at": "2026-12-09T00:01:00Z"
        })
        with self.assertRaises(ValidationError):
            Draft202012Validator(agent_schema).validate(receipt)

    def test_schema_validation_does_not_claim_truth_verification(self):
        self.assertIn("does not prove", load_schema()["description"].lower())


if __name__ == "__main__":
    unittest.main()
