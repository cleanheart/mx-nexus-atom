import unittest
from dataclasses import replace
from mx.commons import (Submission, Origin, Decision, CommonsError,
    validate_submission, classify_mechanical, owner_approval, digest_response)

SHA="a"*40
RECEIPT=digest_response("real example response text")

def submission(origin=Origin.LOCAL_MODEL):
    return Submission("SUM_EVEN",SHA,
        "ATOM exact integer portability and safe precision",
        origin,"Qwen-test-model",RECEIPT,
        "assert exact value and no implicit float conversion")

class CommonsTests(unittest.TestCase):
    def test_valid_model_evidence(self): validate_submission(submission())
    def test_bad_commit(self):
        with self.assertRaises(CommonsError): validate_submission(replace(submission(),base_commit="bad"))
    def test_bad_command(self):
        with self.assertRaises(CommonsError): validate_submission(replace(submission(),command_id="bad command"))
    def test_missing_digest(self):
        with self.assertRaises(CommonsError): validate_submission(replace(submission(),receipt_digest=""))
    def test_missing_model_id(self):
        with self.assertRaises(CommonsError): validate_submission(replace(submission(),model_id=""))
    def test_blank_claim(self):
        with self.assertRaises(CommonsError): validate_submission(replace(submission(),claim=""))
    def test_blank_test(self):
        with self.assertRaises(CommonsError): validate_submission(replace(submission(),expected_test=""))
    def test_wrong_flag_type(self):
        with self.assertRaises(CommonsError):
            classify_mechanical(submission(),previously_approved_rule="yes",
                reproducible_tests_passed=True,external_effect=False,interpretive_claim=False)
    def test_mechanical_gate(self):
        self.assertEqual(classify_mechanical(submission(),previously_approved_rule=True,
            reproducible_tests_passed=True,external_effect=False,interpretive_claim=False),
            Decision.MECHANICAL_VALIDATED)
    def test_no_auto_for_unapproved_rule(self):
        self.assertEqual(classify_mechanical(submission(),previously_approved_rule=False,
            reproducible_tests_passed=True,external_effect=False,interpretive_claim=False),Decision.PENDING)
    def test_no_auto_for_external_effect(self):
        self.assertEqual(classify_mechanical(submission(),previously_approved_rule=True,
            reproducible_tests_passed=True,external_effect=True,interpretive_claim=False),Decision.PENDING)
    def test_no_auto_for_interpretation(self):
        self.assertEqual(classify_mechanical(submission(),previously_approved_rule=True,
            reproducible_tests_passed=True,external_effect=False,interpretive_claim=True),Decision.PENDING)
    def test_mock_never_passes(self):
        self.assertEqual(classify_mechanical(submission(Origin.MOCK),previously_approved_rule=True,
            reproducible_tests_passed=True,external_effect=False,interpretive_claim=False),Decision.PENDING)
    def test_owner_record_required(self):
        self.assertEqual(owner_approval(Decision.PENDING,documented_owner_authorization=False,
            reviewed_scope="release MX v0.2"),Decision.PENDING)
    def test_short_owner_scope_rejected(self):
        self.assertEqual(owner_approval(Decision.PENDING,documented_owner_authorization=True,
            reviewed_scope="all"),Decision.PENDING)
    def test_owner_signed_scope(self):
        self.assertEqual(owner_approval(Decision.PENDING,documented_owner_authorization=True,
            reviewed_scope="ATOM language demo release"),Decision.APPROVED_BY_OWNER)
    def test_empty_response_refused(self):
        with self.assertRaises(CommonsError): digest_response(" ")

if __name__=="__main__": unittest.main()
