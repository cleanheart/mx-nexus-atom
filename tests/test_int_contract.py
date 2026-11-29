import unittest
from mx.native import EXAMPLE, parse, execute

class IntContractTests(unittest.TestCase):
    def test_extrema(self):
        for sign in (-1, 1):
            with self.subTest(sign=sign):
                self.assertEqual(execute(parse(EXAMPLE), [sign*10**15]*10000)["result"], sign*10**19)
    def test_permutation(self):
        values=[10**15, -4, 3, 2, -10**15, 0]
        for i in range(len(values)):
            with self.subTest(rotation=i):
                self.assertEqual(execute(parse(EXAMPLE), values[i:]+values[:i])["result"], -2)
