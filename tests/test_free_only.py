import unittest
from dataclasses import replace
from mx.free_only import BackendKind,ExecutionOffer,FreeOnlyError,authorize_zero_payment

class FreeOnlyTests(unittest.TestCase):
    def offer(self,backend=BackendKind.FREE_PROVIDER):
        return ExecutionOffer("task-1",backend,True,0,False,True,10)
    def test_free_allowed(self):self.assertTrue(authorize_zero_payment(self.offer()))
    def test_no_payment_method(self):
        with self.assertRaises(FreeOnlyError):authorize_zero_payment(replace(self.offer(),requires_payment_method=True))
    def test_no_paid_provider(self):
        with self.assertRaises(FreeOnlyError):authorize_zero_payment(self.offer(BackendKind.PAID_PROVIDER))
    def test_no_unknown_provider(self):
        with self.assertRaises(FreeOnlyError):authorize_zero_payment(self.offer(BackendKind.UNKNOWN))
    def test_no_billable_units(self):
        with self.assertRaises(FreeOnlyError):authorize_zero_payment(replace(self.offer(),estimated_billed_units=1))
    def test_no_hidden_quota(self):
        with self.assertRaises(FreeOnlyError):authorize_zero_payment(replace(self.offer(),quota_remaining=None))
    def test_no_exhausted_quota(self):
        with self.assertRaises(FreeOnlyError):authorize_zero_payment(replace(self.offer(),quota_remaining=0))
    def test_no_unverified_free_promise(self):
        with self.assertRaises(FreeOnlyError):authorize_zero_payment(replace(self.offer(),documented_free_allowance=False))
    def test_no_unapproved_invocation(self):
        with self.assertRaises(FreeOnlyError):authorize_zero_payment(replace(self.offer(),operator_authorized=False))
    def test_local_without_payment(self):
        x=replace(self.offer(BackendKind.DEVICE),quota_remaining=None,documented_free_allowance=False)
        self.assertTrue(authorize_zero_payment(x))
    def test_no_missing_task(self):
        with self.assertRaises(FreeOnlyError):authorize_zero_payment(replace(self.offer(),task_id=""))
