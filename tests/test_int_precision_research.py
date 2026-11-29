import unittest
from mx.native import EXAMPLE, MXError, parse, execute
from mx.ir import lower
from mx.semantics import evaluate, MAX_ABS_INT, MAX_ITEMS

class IntPrecisionResearch(unittest.TestCase):
    def test_large_exact_integer_exceeds_signed_64_bit(self):
        values = [10**15] * 9999 + [2]
        result, selected = evaluate(lower(parse(EXAMPLE)), values)
        self.assertEqual(len(selected), 10000)
        self.assertEqual(result, 9999000000000000002)
        self.assertGreater(result, 2**63-1)
        self.assertEqual(execute(parse(EXAMPLE), values)["result"], result)

    def test_float_conversion_loses_information(self):
        exact = evaluate(lower(parse(EXAMPLE)), [10**15] * 9999 + [2])[0]
        self.assertNotEqual(int(float(exact)), exact)

    def test_reject_input_beyond_item_limit(self):
        with self.assertRaises(MXError):
            evaluate(lower(parse(EXAMPLE)), [2] * (MAX_ITEMS + 1))

    def test_reject_individual_overflow_input(self):
        with self.assertRaises(MXError):
            evaluate(lower(parse(EXAMPLE)), [MAX_ABS_INT + 1])
