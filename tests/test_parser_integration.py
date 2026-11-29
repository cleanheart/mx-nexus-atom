import unittest
from mx.native import EXAMPLE, MXError, parse, execute

class ParserIntegrationTests(unittest.TestCase):
    def test_each_missing_declaration(self):
        lines = EXAMPLE.splitlines()
        for i in range(7):
            with self.subTest(i=i), self.assertRaises(MXError):
                parse("\n".join(lines[:i]+lines[i+1:]))
    def test_extra_declaration(self):
        with self.assertRaises(MXError):
            parse(EXAMPLE+"\nتعليل reason")
    def test_preserve_spacing_contract(self):
        for source in (EXAMPLE.replace("جذر ", "جذر\t"), EXAMPLE.replace("List<Int>", "List <Int>"), EXAMPLE.replace("item %", "item%")):
            with self.subTest(source=source), self.assertRaises(MXError):
                parse(source)
    def test_comments_crlf_and_spans(self):
        source = "# comment\r\n" + EXAMPLE.replace("\n","\r\n")
        self.assertEqual(parse(source).source, source)
        self.assertEqual(execute(parse(source), [1,2,4])["result"], 6)
    def test_claim_does_not_verify(self):
        source = EXAMPLE.replace("حكم موقوف","حكم مقبول")
        self.assertEqual(execute(parse(source), [2])["trace"][-1]["status"], "موقوف")
