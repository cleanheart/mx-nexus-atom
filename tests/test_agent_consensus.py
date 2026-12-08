import unittest
from tools.research_consensus import summarize_builder

class ConsensusTests(unittest.TestCase):
    def test_no_review_stays_open(self):
        result=summarize_builder("MXA-01",[])
        self.assertEqual(result["collective_review_status"],"NO_INDEPENDENT_REVIEW")

    def test_converged_recommendation_is_not_owner_acceptance(self):
        reviewers=[
            {"reviewer_agent_id":"MXA-02","reviews":[{"builder_agent_id":"MXA-01","review_status":"VALIDATED","review":{"assessment":"correct","reviewer_recommendation":"ACCEPT_LESSON","specific_counterexample":"counterexample is required","falsifiable_test":"test should fail if parse is wrong","lesson_quality_issues":[]}}]},
            {"reviewer_agent_id":"MXA-07","reviews":[{"builder_agent_id":"MXA-01","review_status":"VALIDATED","review":{"assessment":"correct","reviewer_recommendation":"ACCEPT_LESSON","specific_counterexample":"second independent counterexample","falsifiable_test":"second falsifiable test","lesson_quality_issues":[]}}]}
        ]
        result=summarize_builder("MXA-01",reviewers)
        self.assertEqual(result["collective_review_status"],"REVIEWERS_CONVERGED_ACCEPT_RECOMMENDATION")
        self.assertTrue(result["owner_acceptance_required"])

    def test_disagreement_is_preserved(self):
        reviewers=[
            {"reviewer_agent_id":"MXA-02","reviews":[{"builder_agent_id":"MXA-01","review_status":"VALIDATED","review":{"assessment":"correct","reviewer_recommendation":"ACCEPT_LESSON","specific_counterexample":"counterexample one","falsifiable_test":"test one","lesson_quality_issues":[]}}]},
            {"reviewer_agent_id":"MXA-07","reviews":[{"builder_agent_id":"MXA-01","review_status":"VALIDATED","review":{"assessment":"mixed","reviewer_recommendation":"REVISE_LESSON","specific_counterexample":"counterexample two","falsifiable_test":"test two","lesson_quality_issues":["ambiguous mapping"]}}]}
        ]
        result=summarize_builder("MXA-01",reviewers)
        self.assertEqual(result["collective_review_status"],"REVIEW_DISAGREEMENT")
        self.assertEqual(result["review_count"],2)

    def test_unvalidated_review_is_ignored(self):
        reviewers=[{"reviewer_agent_id":"MXA-02","reviews":[{"builder_agent_id":"MXA-01","review_status":"FAILED","review":{"assessment":"correct","reviewer_recommendation":"ACCEPT_LESSON"}}]}]
        self.assertEqual(summarize_builder("MXA-01",reviewers)["review_count"],0)

if __name__=="__main__":
    unittest.main()
