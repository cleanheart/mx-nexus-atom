"""Adversarial Source→AST→Semantic→Typed-IR→CFG→MXBC chain tests."""
from dataclasses import replace
import unittest

from mx.semantic_identity_v08 import (
    SemanticIdentityError,
    compile_source_v08,
    verify_provenance_chain_v08,
)


SOURCE = (
    "fn add(x: Int) -> Int { return x + 1 } "
    "fn main() -> Int { return add(41) }"
)


class ProvenanceChainV08Tests(unittest.TestCase):
    def setUp(self):
        self.build = compile_source_v08(SOURCE, "en")

    def test_complete_chain_is_deterministic_and_vm_ready(self):
        first = verify_provenance_chain_v08(self.build)
        second = verify_provenance_chain_v08(self.build)
        self.assertTrue(first.startswith("ATOM.PROVENANCE.CHAIN.V08:"))
        self.assertEqual(first, second)
        self.assertEqual(self.build.core_build.verification, "MXBC_V2_VERIFIED")

    def test_rejects_source_map_node_not_in_ast(self):
        core = self.build.core_build
        entries = list(core.source_map)
        entries[0] = dict(entries[0], node_id="AST.NODE.NOT.PRESENT")
        bad_core = replace(core, source_map=tuple(entries))
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_source_span_tampering(self):
        core = self.build.core_build
        entries = list(core.source_map)
        changed = dict(entries[0], source_span=dict(entries[0]["source_span"]))
        changed["source_span"]["start_utf8"] += 1
        entries[0] = changed
        bad_core = replace(core, source_map=tuple(entries))
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_typed_ir_entity_or_digest_mismatch(self):
        core = self.build.core_build
        typed = dict(core.typed_ir)
        typed["semantic_digest"] = "tampered"
        bad_core = replace(core, typed_ir=typed)
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_missing_ast_provenance(self):
        core = self.build.core_build
        bad_core = replace(core, provenance=core.provenance[:-1])
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_accepts_exact_artifact_digest(self):
        import hashlib
        core = self.build.core_build
        self.assertEqual(core.artifact_digest, hashlib.sha256(core.mxbc).hexdigest())
        self.assertTrue(verify_provenance_chain_v08(self.build).startswith(
            "ATOM.PROVENANCE.CHAIN.V08:"
        ))

    def test_rejects_modified_artifact_digest(self):
        core = self.build.core_build
        bad_core = replace(core, artifact_digest="0" * 64)
        with self.assertRaisesRegex(SemanticIdentityError, "MXBC artifact digest mismatch"):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_missing_artifact_digest(self):
        core = self.build.core_build
        bad_core = replace(core, artifact_digest=None)
        with self.assertRaisesRegex(SemanticIdentityError, "malformed artifact digest"):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_malformed_artifact_digest_values(self):
        core = self.build.core_build
        for digest in ("", "a" * 63, "g" * 64, "A" * 64, 123):
            with self.subTest(digest=digest):
                bad_core = replace(core, artifact_digest=digest)
                with self.assertRaisesRegex(SemanticIdentityError, "malformed artifact digest"):
                    verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_valid_alternate_mxbc_with_original_digest(self):
        alternate = compile_source_v08(
            "fn add(x: Int) -> Int { return x + 2 } "
            "fn main() -> Int { return add(41) }", "en",
        ).core_build
        original = self.build.core_build
        self.assertNotEqual(alternate.mxbc, original.mxbc)
        bad_core = replace(original, mxbc=alternate.mxbc)
        with self.assertRaisesRegex(SemanticIdentityError, "MXBC artifact digest mismatch"):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_malformed_provenance_shapes_use_declared_error(self):
        core = self.build.core_build
        for changes in ({"provenance": None}, {"source_map": None}):
            with self.subTest(changes=changes):
                bad_core = replace(core, **changes)
                with self.assertRaises(SemanticIdentityError):
                    verify_provenance_chain_v08(replace(self.build, core_build=bad_core))

    def test_rejects_mxbc_integrity_tampering(self):
        core = self.build.core_build
        damaged = bytearray(core.mxbc)
        damaged[-1] ^= 0x01
        bad_core = replace(core, mxbc=bytes(damaged))
        with self.assertRaisesRegex(SemanticIdentityError, "MXBC artifact digest mismatch"):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))


if __name__ == "__main__":
    unittest.main()
