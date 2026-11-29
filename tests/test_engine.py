import unittest
from mx.engine import Claim, fingerprint, interpret, sum_even, verify_numeric

class TestMX(unittest.TestCase):
    def test_even_positive(self): self.assertEqual(sum_even([1,2,3,4]), 6)
    def test_even_negative(self): self.assertEqual(sum_even([-8,-2,4]), -6)
    def test_empty(self): self.assertEqual(sum_even([]), 0)
    def test_zero(self): self.assertEqual(sum_even([0]), 0)
    def test_odd(self): self.assertEqual(sum_even([1,3]), 0)
    def test_reject_bool(self):
        with self.assertRaises(ValueError): sum_even([True])
    def test_reject_string(self):
        with self.assertRaises(ValueError): sum_even(["2"])
    def test_hash(self): self.assertEqual(fingerprint("same"), fingerprint("same"))
    def test_distinct_hash(self): self.assertNotEqual(fingerprint("a"), fingerprint("b"))
    def test_wrong_majority(self):
        c=[Claim("A","ok",-6),Claim("B","bad",4),Claim("C","bad",4)]
        r=verify_numeric(c,[-8,-2,4])
        self.assertEqual(r["independent_matching_count"],1)
    def test_duplicate(self):
        c=[Claim("A","same",2),Claim("A","same",2)]
        self.assertTrue(verify_numeric(c,[2])["results"][1]["duplicate"])
    def test_independent(self):
        c=[Claim("A","code-a",2),Claim("B","code-b",2)]
        self.assertEqual(verify_numeric(c,[2])["independent_matching_count"],2)
    def test_literal_priority(self): self.assertEqual(interpret(True,False,True),"حقيقة")
    def test_metaphor_with_context(self): self.assertEqual(interpret(False,True,True),"مجاز")
    def test_ambiguous(self): self.assertEqual(interpret(False,False,False),"موقوف")
    def test_flags_rejected(self):
        with self.assertRaises(ValueError): interpret(True,"yes",True)

if __name__ == "__main__": unittest.main()
