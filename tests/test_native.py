import unittest
from mx.native import EXAMPLE, MXError, parse, execute

class NativeLanguageTests(unittest.TestCase):
    def test_parse_root(self): self.assertEqual(parse(EXAMPLE).root,"SUM_EVEN")
    def test_parse_input(self): self.assertEqual(parse(EXAMPLE).input_name,"values")
    def test_parse_status(self): self.assertEqual(parse(EXAMPLE).status,"موقوف")
    def test_execute(self): self.assertEqual(execute(parse(EXAMPLE),[1,2,3,4])["result"],6)
    def test_negatives(self): self.assertEqual(execute(parse(EXAMPLE),[-4,-3,2])["result"],-2)
    def test_empty(self): self.assertEqual(execute(parse(EXAMPLE),[])["result"],0)
    def test_trace(self): self.assertEqual(len(execute(parse(EXAMPLE),[2])["trace"]),6)
    def test_pending(self): self.assertEqual(execute(parse(EXAMPLE),[2])["trace"][-1]["status"],"موقوف")
    def test_reject_arbitrary_code(self):
        with self.assertRaises(MXError): parse(EXAMPLE.replace("item % 2 == 0","__import__('os')"))
    def test_reject_unknown_op(self):
        with self.assertRaises(MXError): parse(EXAMPLE.replace("SUM_EVEN","DELETE_FILES"))
    def test_reject_duplication(self):
        with self.assertRaises(MXError): parse(EXAMPLE+"\nحكم مقبول")
    def test_reject_reordered(self):
        lines=EXAMPLE.splitlines()
        with self.assertRaises(MXError): parse("\n".join(lines[::-1]))
    def test_reject_non_nfc(self):
        with self.assertRaises(MXError): parse(EXAMPLE+"\ne\u0301")
    def test_reject_bool(self):
        with self.assertRaises(MXError): execute(parse(EXAMPLE),[True])
    def test_reject_string(self):
        with self.assertRaises(MXError): execute(parse(EXAMPLE),["2"])
    def test_reject_large_input(self):
        with self.assertRaises(MXError): execute(parse(EXAMPLE),[0]*10001)
    def test_reject_oversized_int(self):
        with self.assertRaises(MXError): execute(parse(EXAMPLE),[10**16])
    def test_reference_not_certified(self):
        result=execute(parse(EXAMPLE),[2])
        self.assertEqual(result["trace"][-2]["status"],"UNVERIFIED_EXTERNAL_REFERENCE")

    def test_lexical_boundaries(self):
        for char in ("\u202e", "\u200b", "\u00a0", "\u2028", "\x00", "\r", "\ufeff"):
            with self.subTest(character=repr(char)):
                with self.assertRaises(MXError):
                    parse(EXAMPLE+"\n# hidden"+char)
        self.assertEqual(parse(EXAMPLE.replace("\n","\r\n")).root,"SUM_EVEN")
        self.assertEqual(parse("# comment\n\t"+EXAMPLE).root,"SUM_EVEN")
