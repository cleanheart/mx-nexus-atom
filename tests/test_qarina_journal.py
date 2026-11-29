import unittest
from mx.qarina import EvidenceSignal,Sense,interpret,QarinaError
from mx.journal import BUSINESS_CATEGORIES,ClaimState,JournalEntry,validate_entry,JournalError

class QarinaTests(unittest.TestCase):
    def test_unresolved_ambiguous(self):
        self.assertEqual(interpret("عين",()).sense,Sense.UNRESOLVED)
    def test_context_supports_specific_sense(self):
        e=(EvidenceSignal("a",Sense.LITERAL,"example usage",3),)
        self.assertEqual(interpret("عين",e).sense,Sense.LITERAL)
    def test_competing_equal_needs_review(self):
        e=(EvidenceSignal("a",Sense.LITERAL,"book A",2),EvidenceSignal("b",Sense.FIGURATIVE,"book B",2))
        self.assertEqual(interpret("عين",e).status,"NEEDS_REVIEW")
    def test_duplicate_signal_rejected(self):
        e=(EvidenceSignal("a",Sense.LITERAL,"A",1),EvidenceSignal("a",Sense.FIGURATIVE,"B",2))
        with self.assertRaises(QarinaError): interpret("عين",e)
    def test_fake_string_strength_rejected(self):
        with self.assertRaises(QarinaError): interpret("عين",(EvidenceSignal("a",Sense.LITERAL,"book","5"),))
    def test_32_signal_bound(self):
        with self.assertRaises(QarinaError):
            interpret("عين",tuple(EvidenceSignal(str(i),Sense.LITERAL,"s",1) for i in range(33)))

    def test_repeated_source_not_independent(self):
        e=(EvidenceSignal("a",Sense.LITERAL,"A",3),
           EvidenceSignal("b",Sense.LITERAL," A ",3),
           EvidenceSignal("c",Sense.FIGURATIVE,"B",5))
        self.assertEqual(interpret("عين",e).sense,Sense.FIGURATIVE)
        self.assertEqual(interpret("عين",e),interpret("عين",tuple(reversed(e))))
    def test_same_source_conflicting_senses(self):
        e=(EvidenceSignal("a",Sense.LITERAL,"A",3),
           EvidenceSignal("b",Sense.FIGURATIVE,"A",3))
        self.assertEqual(interpret("عين",e).sense,Sense.UNRESOLVED)
    def test_invalid_signal_ids(self):
        for value in ([],1,None," "):
            with self.subTest(value=value), self.assertRaises(QarinaError):
                interpret("عين",(EvidenceSignal(value,Sense.LITERAL,"A",1),))

class JournalTests(unittest.TestCase):
    def make(self,**changes):
        data=dict(author_handle="researcher_01",author_verified=True,model_id="mx-model",
            question="Explain this grammar rule",response="The source requires a qualifier.",
            sources=("book-title-page-1",),status=ClaimState.UNVERIFIED)
        data.update(changes)
        return JournalEntry(**data)
    def test_ten_business_categories(self): self.assertEqual(len(BUSINESS_CATEGORIES),10)
    def test_verified_public_entry(self): self.assertEqual(validate_entry(self.make())["source_count"],1)
    def test_no_unknown_account(self):
        with self.assertRaises(JournalError): validate_entry(self.make(author_verified=False))
    def test_no_anonymous_handle(self):
        with self.assertRaises(JournalError): validate_entry(self.make(author_handle=""))
    def test_disputed_is_not_false(self):
        self.assertEqual(validate_entry(self.make(status=ClaimState.DISPUTED))["status"],"disputed")
    def test_business_category_checked(self):
        with self.assertRaises(JournalError): validate_entry(self.make(business_category="illegal"))
    def test_business_education(self):
        self.assertEqual(validate_entry(self.make(business_category="educational_courses"))["business_category"],"educational_courses")
