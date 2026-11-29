import unittest, json
from dataclasses import replace
from mx.commons_gateway import parse_submission,admission,IntakeError

def good():
    return dict(schema_version="ATOM-COMMONS-1",command_id="SUM_EVEN",
       base_sha="a"*40,origin="model_api",model_id="research-model/one",
       operator="authorized-operator",claim="Exact integer arithmetic must stay exact",
       test_vector="assert sum_even([2,4]) == 6",
       response_sha256="b"*64,category="type")

class CommonsGatewayTests(unittest.TestCase):
    def evidence(self,**kw):
        d=good(); d.update(kw)
        return parse_submission(json.dumps(d).encode())
    def test_accept_evidence(self): self.assertEqual(len(self.evidence().canonical_sha256),64)
    def test_denies_extra_fields(self):
        with self.assertRaises(IntakeError): self.evidence(secret="oops")
    def test_denies_missing_receipt(self):
        with self.assertRaises(IntakeError): self.evidence(response_sha256="")
    def test_denies_bad_commit(self):
        with self.assertRaises(IntakeError): self.evidence(base_sha="latest")
    def test_denies_bad_command(self):
        with self.assertRaises(IntakeError): self.evidence(command_id="run shell")
    def test_denies_empty_operator(self):
        with self.assertRaises(IntakeError): self.evidence(operator="")
    def test_denies_unknown_origin(self):
        with self.assertRaises(IntakeError): self.evidence(origin="invisible_system")
    def test_denies_unknown_category(self):
        with self.assertRaises(IntakeError): self.evidence(category="admin")
    def test_denies_nonstring_fields(self):
        with self.assertRaises(IntakeError): self.evidence(claim=7)
    def test_denies_huge_upload(self):
        with self.assertRaises(IntakeError): parse_submission(b"x"*16385)
    def test_reproducible_digest(self):
        a=self.evidence()
        d=good()
        b=parse_submission(json.dumps(d,indent=2).encode())
        self.assertEqual(a.canonical_sha256,b.canonical_sha256)
    def test_quarantine_without_test(self):
        self.assertEqual(admission(self.evidence(),external_test_passed=False,
             independent_review=True,verified_owner_approval=True),"QUARANTINED")
    def test_review_required(self):
        self.assertEqual(admission(self.evidence(),external_test_passed=True,
             independent_review=False,verified_owner_approval=True),"REVIEW_REQUIRED")
    def test_owner_approval_required(self):
        self.assertEqual(admission(self.evidence(),external_test_passed=True,
             independent_review=True,verified_owner_approval=False),"OWNER_APPROVAL_REQUIRED")
    def test_allow_import_candidate_only(self):
        self.assertEqual(admission(self.evidence(),external_test_passed=True,
             independent_review=True,verified_owner_approval=True),"ELIGIBLE_FOR_MANUAL_IMPORT")
    def test_non_boolean_flags(self):
        with self.assertRaises(IntakeError):
            admission(self.evidence(),external_test_passed="yes",
              independent_review=True,verified_owner_approval=True)
    def test_blank_claim(self):
        with self.assertRaises(IntakeError): self.evidence(claim="x")
    def test_local_model_requires_id(self):
        with self.assertRaises(IntakeError): self.evidence(origin="local_model",model_id="")
    def test_human_without_model_receipt(self):
        self.assertEqual(self.evidence(origin="human",model_id="",response_sha256="").origin,"human")

if __name__=="__main__":unittest.main()
