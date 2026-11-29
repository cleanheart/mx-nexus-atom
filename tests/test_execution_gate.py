import unittest
from dataclasses import replace
from mx.native import EXAMPLE, MXError, parse, execute

class ExecutionGateTests(unittest.TestCase):
    def test_forged_fields(self):
        p = parse(EXAMPLE)
        for field, value in (("root","BAD"),("input_name","other"),("input_type","Int"),("pattern","BAD"),("condition","item % 3 == 0"),("result_type","Bool"),("reference","other"),("status","مقبول"),("source","")):
            with self.subTest(field=field), self.assertRaises(MXError):
                execute(replace(p, **{field:value}), [2])
    def test_invalid_values(self):
        p = parse(EXAMPLE)
        for values in (None, (), {}, "2", [True], [False], [2.0], ["2"], [10**15+1], [0]*10001):
            with self.subTest(kind=type(values).__name__), self.assertRaises(MXError):
                execute(p, values)
    def test_reference_results(self):
        p = parse(EXAMPLE)
        for values, expected in (([],0),([1],0),([2],2),([-2],-2),([1,2,3,4],6),([-4,4],0),([0],0),([10**15],10**15),([-10**15],-10**15),([2]*10000,20000)):
            with self.subTest(expected=expected):
                self.assertEqual(execute(p, values)["result"], expected)
