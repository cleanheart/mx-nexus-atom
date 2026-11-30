import unittest
from mx.basmala_70_expectation_audit import (
    audit_publication,conditional_test,poisson_upper_tail,binomial_upper_tail
)

class Hashim2025BaselineAuditTests(unittest.TestCase):
    def test_chi_square_math_corrects_paper_intermediate_error(self):
        a=audit_publication()
        r=a["reproduction"]
        self.assertAlmostEqual(r["chi_first_component"],137.2,places=10)
        self.assertAlmostEqual(r["chi_second_component"],1.5575737917612715,places=10)
        self.assertAlmostEqual(r["chi_square"],138.75757379176127,places=8)
        self.assertNotAlmostEqual(r["chi_second_component"],1.38,places=2)

    def test_poisson_normal_and_exact_are_not_equal(self):
        r=conditional_test()
        self.assertAlmostEqual(r.z_poisson_normal,11.713240371477,places=7)
        self.assertTrue(4e-32 < r.poisson_normal_one_sided_tail < 7e-32)
        self.assertTrue(2e-23 < r.poisson_exact_one_sided_tail < 3e-23)
        self.assertTrue(1e-23 < r.binomial_exact_one_sided_tail < 2e-23)

    def test_chi_one_degree_tail(self):
        r=conditional_test()
        self.assertTrue(4e-32 < r.chi_square_df1_tail < 6e-32)

    def test_neighbors_do_not_directly_produce_70(self):
        a=audit_publication()
        self.assertEqual(a["reproduction"]["neighbor_18_20_mean"],78)
        self.assertEqual(a["sensitivity"][1]["expected_assumed"],75.5)

    def test_contradictions_preserved_not_fixed(self):
        a=audit_publication()
        claims=a["claims_from_paper"]
        self.assertEqual(claims["sample_main"],6236)
        self.assertEqual(claims["sample_table_2"],2568)
        self.assertEqual(claims["nineteen_ayat_main"],168)
        self.assertEqual(claims["nineteen_value_table_2_top_five"],106)
        self.assertFalse(a["conclusion"]["unique_derivation_formula_for_expected_70_given"])
        self.assertFalse(a["conclusion"]["theological_hypothesis_proved_by_p_value"])

    def test_chi_square_is_conditional_on_expected_count(self):
        a=conditional_test(expected=70)
        b=conditional_test(expected=78)
        self.assertNotEqual(a.chi_square,b.chi_square)
        self.assertGreater(a.chi_square,b.chi_square)

    def test_invalid_counts_rejected(self):
        for kwargs in ({"observed":0},{"population":168},{"expected":0},{"expected":6236},{"expected":float("nan")}):
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):
                conditional_test(**kwargs)

    def test_probability_functions_independent_simple_checks(self):
        # P(Poisson(1)>=1) = 1-exp(-1); P(Binomial(2,0.5)>=1)=0.75
        import math
        self.assertAlmostEqual(poisson_upper_tail(1,1),1-math.exp(-1),places=12)
        self.assertAlmostEqual(binomial_upper_tail(1,2,1),.75,places=12)
