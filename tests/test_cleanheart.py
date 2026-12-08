import unittest
from tools.cleanheart import CLEANHEART_FIRST_LESSON, cleanheart_prompt, validate_plan, plan_evidence

class CleanHeartTests(unittest.TestCase):
    def test_first_lesson_is_bismillah(self):
        self.assertTrue(CLEANHEART_FIRST_LESSON.startswith("بسم الله"))
        self.assertIn("বিসমিল্লাহ",CLEANHEART_FIRST_LESSON)

    def test_prompt_carries_owner_mission_and_safety(self):
        prompt=cleanheart_prompt("M-1","Investigate parser lifetime","Keep mirror only")
        self.assertIn("MISSION ID: M-1",prompt)
        self.assertIn("Investigate parser lifetime",prompt)
        self.assertIn("No agent may merge",prompt)
        self.assertIn("Return JSON only",prompt)

    def test_valid_plan_is_still_untrusted(self):
        plan={
            "mission_id":"M-1","mission_summary":"A bounded mission",
            "workstreams":[{
                "id":"W1","topic":"parser","lead_role":"syntax","task":"Inspect parser",
                "deliverable":"Findings","acceptance_criteria":"Reproducible tests",
                "dependencies":[],"counterexample_task":"Try malformed input"
            }],
            "shared_constraints":["No main changes"],"unknowns":["Runtime not measured"],
            "owner_update":"Report evidence"
        }
        result=validate_plan(plan,"M-1")
        self.assertTrue(result["valid"])
        self.assertFalse(result["safe_to_execute"])
        self.assertTrue(result["owner_approval_required"])

    def test_wrong_mission_and_missing_workstream_fields_fail(self):
        result=validate_plan({"mission_id":"M-2","workstreams":[{}]},"M-1")
        self.assertFalse(result["valid"])
        self.assertIn("mission_id_mismatch",result["reasons"])
        self.assertTrue(any(x.startswith("workstream_0_missing_") for x in result["reasons"]))

    def test_evidence_keeps_raw_response_hash(self):
        raw='{"mission_id":"M-1"}'
        result=plan_evidence(raw,{"mission_id":"M-1"},{"valid":False})
        self.assertEqual(len(result["raw_response_sha256"]),64)
        self.assertFalse(result["safe_to_execute"])

if __name__=="__main__":
    unittest.main()
