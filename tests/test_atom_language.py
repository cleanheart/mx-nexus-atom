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

    def test_exact_source_digest(self):
        from hashlib import sha256
        source=INVOCATION+EXAMPLE
        p=compile_invoked(source)
        self.assertEqual(p.source_sha256,sha256(source.encode("utf-8")).hexdigest())
        self.assertEqual(run_invoked(p,[2])["source_sha256"],p.source_sha256)
    def test_source_tampering(self):
        p=compile_invoked(INVOCATION+EXAMPLE)
        for changed in (replace(p,source=EXAMPLE),
                        replace(p,source_sha256="0"*64),
                        replace(p,source=p.source+"\n"),
                        replace(p,parsed=compile_invoked(INVOCATION+EXAMPLE.replace("EVEN_SUM_SPEC_V1","OTHER")).parsed)):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                run_invoked(changed,[2])

    def test_exact_bytes_distinguish_accepted_body_whitespace(self):
        from hashlib import sha256
        from mx.native import parse, execute
        bodies = (EXAMPLE, EXAMPLE + "\n", EXAMPLE.replace("\n", "\r\n"))
        digests = set()
        for body in bodies:
            with self.subTest(body=repr(body)):
                source = INVOCATION + body
                program = compile_invoked(source)
                self.assertEqual(program.parsed, parse(body))
                self.assertEqual(program.source_sha256, sha256(source.encode("utf-8")).hexdigest())
                self.assertEqual(run_invoked(program, [1, 2, 4])["result"],
                                 execute(parse(body), [1, 2, 4])["result"])
                digests.add(program.source_sha256)
        self.assertEqual(len(digests), len(bodies))

    def test_prefix_boundary_is_not_normalized(self):
        for source in ("\ufeff" + INVOCATION + EXAMPLE,
                       " " + INVOCATION + EXAMPLE,
                       INVOCATION.replace("\n", "\r\n") + EXAMPLE):
            with self.subTest(source=repr(source)), self.assertRaises(SacredProtocolError):
                compile_invoked(source)

    def test_invalid_unicode_source(self):
        for suffix in ('\ud800', '\udfff', '\ud800\udc00'):
            with self.subTest(suffix=repr(suffix)), self.assertRaisesRegex(SacredProtocolError, 'UTF-8'):
                compile_invoked(INVOCATION + EXAMPLE + suffix)

    def test_execution_uses_rebuilt_ir(self):
        from unittest.mock import patch
        from mx.native import execute
        p = compile_invoked(INVOCATION + EXAMPLE)
        rebuilt = compile_invoked(p.source)
        self.assertEqual(p, rebuilt)
        self.assertIsNot(p.parsed, rebuilt.parsed)
        with patch('mx.atom_language.compile_invoked', return_value=rebuilt), \
             patch('mx.atom_language.execute', wraps=execute) as execution:
            self.assertEqual(run_invoked(p, [1, 2, 4])['result'], 6)
            self.assertIs(execution.call_args.args[0], rebuilt.parsed)
