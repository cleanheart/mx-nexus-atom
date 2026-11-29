import unittest
from dataclasses import replace
from mx.native import EXAMPLE, MXError, parse, execute
from mx.ir import lower, ValueType
from mx.semantics import evaluate

class SemanticsTests(unittest.TestCase):
    def test_reference_cases(self):
        ir=lower(parse(EXAMPLE))
        cases=[
            ([],0),([1],0),([2],2),([3],0),([4],4),([0],0),
            ([-1],0),([-2],-2),([-3],0),([-4],-4),
            ([1,2],2),([2,3],2),([2,4],6),([1,3],0),
            ([-2,2],0),([-4,2],-2),([0,2],2),([2,2],4),
            ([10**15],10**15),([-10**15],-10**15),([10**15-1],0),
            ([10**15-2],10**15-2),([1,2,3,4],6),([-4,-3,2],-2),
            ([2]*10000,20000),([1]*10000,0),([0]*10000,0),
            ([2,-2,4,-4],0),([5,6,7,8],14),
        ]
        for values, expected in cases:
            with self.subTest(values=values[:5],size=len(values)):
                result, selected=evaluate(ir,values)
                self.assertEqual(result,expected)
                self.assertEqual(result,sum(x for x in values if x%2==0))
                self.assertEqual(execute(parse(EXAMPLE),values)["result"],result)
                self.assertEqual(list(selected),execute(parse(EXAMPLE),values)["trace"][2]["selected"])
    def test_reject_forged_type(self):
        ir=lower(parse(EXAMPLE))
        with self.assertRaises(MXError):
            evaluate(replace(ir,input_type=ValueType.INT),[2])
    def test_reject_bool(self):
        with self.assertRaises(MXError):
            evaluate(lower(parse(EXAMPLE)),[True])
    def test_no_implicit_verification(self):
        self.assertEqual(execute(parse(EXAMPLE.replace("موقوف","مقبول")),[2])["trace"][-1]["status"],"موقوف")
