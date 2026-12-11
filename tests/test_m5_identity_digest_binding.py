"""Adversarial tests for stored M5 semantic/provenance identity digest binding.

These tests deliberately recompute the outer provenance-chain digest after
forging an identity field. The verifier must still reject the forged identity
because the stored identity digests must match the canonical records rebuilt
from the verified core and original source provenance.
"""
import unittest
from dataclasses import replace

from mx.semantic_identity_v08 import (
    SemanticIdentityError,
    _compute_provenance_chain_digest_v08,
    canonical_deserialize,
    canonical_serialize,
    compile_source_v08,
    verify_provenance_chain_v08,
)


SOURCE = (
    "fn add(x: Int) -> Int { return x + 1 } "
    "fn main() -> Int { return add(41) }"
)


class M5IdentityDigestBindingTests(unittest.TestCase):
    def setUp(self):
        self.build = compile_source_v08(SOURCE, "en")

    @staticmethod
    def _recompute_chain_after_identity_forgery(build, identity):
        forged = replace(build, identity=identity, provenance_chain_digest="")
        recomputed = _compute_provenance_chain_digest_v08(forged)
        forged = replace(forged, provenance_chain_digest=recomputed)
        # Prove the attacker-controlled outer chain was recomputed over the
        # forged identity rather than left stale.
        if forged.provenance_chain_digest != _compute_provenance_chain_digest_v08(forged):
            raise AssertionError("test setup failed to recompute forged chain digest")
        return forged

    def test_valid_build_remains_accepted(self):
        digest = verify_provenance_chain_v08(self.build)
        self.assertEqual(digest, self.build.provenance_chain_digest)
        self.assertTrue(digest.startswith("ATOM.PROVENANCE.CHAIN.V08:"))

    def test_rejects_forged_semantic_digest_with_recomputed_chain(self):
        forged_identity = replace(
            self.build.identity,
            semantic_digest="ATOM.SEMANTIC.V1:" + ("0" * 64),
        )
        forged = self._recompute_chain_after_identity_forgery(
            self.build, forged_identity
        )
        with self.assertRaisesRegex(
            SemanticIdentityError, "build identity semantic digest mismatch"
        ):
            verify_provenance_chain_v08(forged)

    def test_rejects_forged_provenance_digest_with_recomputed_chain(self):
        forged_identity = replace(
            self.build.identity,
            provenance_digest="ATOM.PROVENANCE.V1:" + ("0" * 64),
        )
        forged = self._recompute_chain_after_identity_forgery(
            self.build, forged_identity
        )
        with self.assertRaisesRegex(
            SemanticIdentityError, "build identity provenance digest mismatch"
        ):
            verify_provenance_chain_v08(forged)

    def test_rejects_non_string_identity_digests(self):
        for field in ("semantic_digest", "provenance_digest"):
            with self.subTest(field=field):
                forged_identity = replace(self.build.identity, **{field: None})
                forged = self._recompute_chain_after_identity_forgery(
                    self.build, forged_identity
                )
                with self.assertRaises(SemanticIdentityError):
                    verify_provenance_chain_v08(forged)

    def test_rejects_canonical_record_extension_even_when_chain_is_recomputed(self):
        record = canonical_deserialize(self.build.identity.canonical, domain="Program")
        forged_record = dict(record)
        forged_record["unbound_extension"] = {"attacker_controlled": True}
        forged_identity = replace(
            self.build.identity,
            canonical=canonical_serialize(forged_record, domain="Program"),
        )
        forged = self._recompute_chain_after_identity_forgery(
            self.build, forged_identity
        )
        with self.assertRaisesRegex(
            SemanticIdentityError,
            "build identity canonical semantic record does not match the verified core",
        ):
            verify_provenance_chain_v08(forged)


if __name__ == "__main__":
    unittest.main()
