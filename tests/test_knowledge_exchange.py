import unittest
from tools.knowledge_exchange import build_knowledge_pack, render_knowledge_brief

def agent(agent_id,model):
    return {"agent_id":agent_id,"model_identifier":model,"admission_status":"ADMITTED",
            "status":"responded","role":"syntax","response":"A lesson with evidence.",
            "response_sha256":agent_id*8,"mission_id":"M-1"}

def review(reviewer_id,reviewer_model,builder_id,recommendation="ACCEPT_LESSON",assessment="correct"):
    return {"reviewer_agent_id":reviewer_id,"reviewer_model":reviewer_model,"status":"complete",
            "reviews":[{
                "builder_agent_id":builder_id,"review_status":"VALIDATED",
                "raw_response_sha256":reviewer_id*8,
                "review":{
                    "assessment":assessment,"reviewer_recommendation":recommendation,
                    "teaching_note":"A clear corrected explanation with evidence.",
                    "learner_exercise":"Classify this syntax tree and explain why.",
                    "answer_key":"The root is a statement node with one expression child.",
                    "knowledge_topics":["parser","syntax"],
                    "specific_counterexample":"A missing delimiter invalidates this parse.",
                    "falsifiable_test":"Remove the delimiter and assert a parse error."
                }
            }]}

class KnowledgeExchangeTests(unittest.TestCase):
    def test_two_distinct_accepting_models_create_provisional_teacher(self):
        agents=[agent("MXA-01","model/a"),agent("MXA-02","model/b"),agent("MXA-03","model/c")]
        reviews=[review("MXA-02","model/b","MXA-01"),review("MXA-03","model/c","MXA-01")]
        pack=build_knowledge_pack(agents,reviews,"M-1")
        self.assertEqual(len(pack["teacher_candidates"]),1)
        item=pack["teacher_candidates"][0]
        self.assertEqual(item["status"],"PEER_REVIEWED_TEACHER_CANDIDATE")
        self.assertFalse(item["safe_to_execute"])


    def test_compact_brief_contains_provisional_teacher_and_teaching_note(self):
        agents=[agent("MXA-01","model/a"),agent("MXA-02","model/b"),agent("MXA-03","model/c")]
        reviews=[review("MXA-02","model/b","MXA-01"),review("MXA-03","model/c","MXA-01")]
        pack=build_knowledge_pack(agents,reviews,"M-1")
        brief=render_knowledge_brief(pack)
        self.assertIn("PEER_REVIEWED_TEACHER_CANDIDATE",brief)
        self.assertIn("A clear corrected explanation",brief)
        self.assertIn("Answer key",brief)
        self.assertIn("not execution-verified",brief)
\n    def test_one_reviewer_is_not_enough(self):
        pack=build_knowledge_pack(
            [agent("MXA-01","model/a"),agent("MXA-02","model/b")],
            [review("MXA-02","model/b","MXA-01")],"M-1")
        self.assertEqual(pack["teacher_candidates"],[])

    def test_same_model_second_session_does_not_count(self):
        pack=build_knowledge_pack(
            [agent("MXA-01","model/a"),agent("MXA-02","model/a"),agent("MXA-03","model/c")],
            [review("MXA-02","model/a","MXA-01"),review("MXA-03","model/c","MXA-01")],"M-1")
        self.assertEqual(pack["teacher_candidates"],[])

    def test_disagreement_is_not_promoted(self):
        pack=build_knowledge_pack(
            [agent("MXA-01","model/a"),agent("MXA-02","model/b"),agent("MXA-03","model/c")],
            [review("MXA-02","model/b","MXA-01"),
             review("MXA-03","model/c","MXA-01","REVISE_LESSON","mixed")],"M-1")
        self.assertEqual(pack["teacher_candidates"],[])
        self.assertEqual(len(pack["disputed_or_revision_required"]),1)

    def test_non_admitted_builder_is_never_a_teacher(self):
        bad=agent("MXA-01","model/a");bad["admission_status"]="DISQUALIFIED"
        pack=build_knowledge_pack(
            [bad,agent("MXA-02","model/b"),agent("MXA-03","model/c")],
            [review("MXA-02","model/b","MXA-01"),review("MXA-03","model/c","MXA-01")],"M-1")
        self.assertEqual(pack["teacher_candidates"],[])

if __name__=="__main__":
    unittest.main()
