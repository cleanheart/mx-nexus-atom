import unittest
from dataclasses import replace
from mx.native import EXAMPLE, MXError, parse
from mx.ir import lower, validate, Judgment, ValueType
from mx.semantics import evaluate

class IRBoundaryTests(unittest.TestCase):
    def test_invalid_fields(self):
        atom = lower(parse(EXAMPLE))
        cases = [
            ("operation", "SUM_EVEN"), ("operation", None),
            ("input_type", ValueType.INT), ("input_type", "List<Int>"),
            ("result_type", ValueType.LIST_INT), ("result_type", "Int"),
            ("claimed_judgment", None), ("claimed_judgment", "مقبول"),
        ]
        for field in ("input_name", "reference"):
            for value in ("", "1bad", "a b", "a\n", "a\u202e", "é", None, 42, "a"*4097):
                cases.append((field, value))
        self.assertEqual(len(cases), 26)
        for field, value in cases:
            with self.subTest(field=field, value=str(value)[:30]):
                bad = replace(atom, **{field: value})
                with self.assertRaises(MXError):
                    validate(bad)
                with self.assertRaises(MXError):
                    evaluate(bad, [2])

    def test_valid_judgments(self):
        atom = lower(parse(EXAMPLE))
        for judgment in Judgment:
            with self.subTest(judgment=judgment):
                candidate = replace(atom, claimed_judgment=judgment)
                validate(candidate)
                self.assertEqual(evaluate(candidate, [1,2]), (2,(2,)))
