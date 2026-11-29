import unittest
from dataclasses import replace
from mx.native import EXAMPLE, parse, MXError
from mx.ir import lower, Operation, ValueType, Judgment

class IRTests(unittest.TestCase):
    def test_baseline(self):
        ir = lower(parse(EXAMPLE))
        self.assertIs(ir.operation, Operation.SUM_EVEN)
        self.assertIs(ir.input_type, ValueType.LIST_INT)
        self.assertIs(ir.result_type, ValueType.INT)
    def test_claims(self):
        for status in Judgment:
            with self.subTest(status=status):
                self.assertIs(lower(parse(EXAMPLE.replace("موقوف", status.value))).claimed_judgment, status)
    def test_forged_fields(self):
        p = parse(EXAMPLE)
        for field, value in [["root","BAD"],["input_name","bad-name"],["input_type","Int"],["pattern","BAD"],["condition","item % 3 == 0"],["result_type","Bool"],["reference","bad-name"],["status","BAD"],["source",""]]:
            with self.subTest(field=field), self.assertRaises(MXError):
                lower(replace(p, **{field:value}))
    def test_invalid_objects(self):
        for obj in (None, {}, EXAMPLE, 7):
            with self.subTest(obj=obj), self.assertRaises(MXError):
                lower(obj)
    def test_deterministic(self):
        self.assertEqual(lower(parse(EXAMPLE)), lower(parse(EXAMPLE)))
    def test_identifiers(self):
        for name in ("a", "A1", "x_7", "atom29", "Z", "values2", "v_0", "input99", "X_y", "a0"):
            with self.subTest(name=name):
                self.assertEqual(lower(parse(EXAMPLE.replace("values:", name+":"))).input_name, name)
    def test_line_endings(self):
        self.assertEqual(lower(parse(EXAMPLE)), lower(parse(EXAMPLE.replace("\n","\r\n"))))
