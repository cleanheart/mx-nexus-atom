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

    def test_rejects_mxbc_integrity_tampering(self):
        core = self.build.core_build
        damaged = bytearray(core.mxbc)
        damaged[-1] ^= 0x01
        bad_core = replace(core, mxbc=bytes(damaged))
        with self.assertRaises(SemanticIdentityError):
            verify_provenance_chain_v08(replace(self.build, core_build=bad_core))


if __name__ == "__main__":
    unittest.main()
