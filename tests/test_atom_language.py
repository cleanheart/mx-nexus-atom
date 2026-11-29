import unittest
from dataclasses import replace
from mx.native import EXAMPLE
from mx.sacred_protocol import INVOCATION, BISMILLAH_SHA256, SacredProtocolError
from mx.atom_language import compile_invoked, run_invoked

class AtomLanguageInvocationTests(unittest.TestCase):
    def test_strict_prefix_and_execution(self):
        p=compile_invoked(INVOCATION+EXAMPLE)
        self.assertEqual(run_invoked(p,[1,2,4])["result"],6)
        self.assertEqual(p.invocation_sha256,BISMILLAH_SHA256)
    def test_legacy_without_prefix_not_allowed(self):
        with self.assertRaises(SacredProtocolError):compile_invoked(EXAMPLE)
    def test_corrupt_invocation_rejected(self):
        with self.assertRaises(SacredProtocolError):compile_invoked(INVOCATION.replace("الرَّحْمَٰنِ","الرحمن")+EXAMPLE)
    def test_forged_digest_rejected(self):
        p=compile_invoked(INVOCATION+EXAMPLE)
        with self.assertRaises(ValueError):run_invoked(replace(p,invocation_sha256="0"*64),[2])
