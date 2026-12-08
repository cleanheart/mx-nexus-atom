import unittest
from tools.research_consensus import build_registry_snapshot

class RegistrySnapshotTests(unittest.TestCase):
    def test_snapshot_preserves_model_identity_and_records_latest_evidence(self):
        base={
            "schema_version":"1.2.0",
            "models":[{
                "agent_id":"MXA-11","model_identifier":"vendor/model",
                "admission_status":"NOT_TESTED","failure_history":[]
            }]
        }
        agents=[{
            "agent_id":"MXA-11","model_identifier":"vendor/model",
            "admission_status":"ADMITTED","admission_path":"INITIAL",
            "status":"responded","task_id":"M-1-11","mission_id":"M-1",
            "response_sha256":"a"*64,"initial_response_sha256":"b"*64,
            "lesson_repair_status":"PASS","cleanheart_plan_status":"STRUCTURE_VALID_UNTRUSTED"
        }]
        result=build_registry_snapshot(base,agents,[],"123","deadbeef")
        item=result["models"][0]
        self.assertEqual(item["model_identifier"],"vendor/model")
        self.assertEqual(item["admission_status"],"ADMITTED")
        self.assertEqual(item["latest_task_id"],"M-1-11")
        self.assertEqual(item["latest_response_sha256"],"a"*64)
        self.assertEqual(item["latest_admission"]["initial_response_sha256"],"b"*64)
        self.assertEqual(item["remediation_status"]["lesson_repair"],"PASS")
        self.assertEqual(item["latest_plan_status"],"STRUCTURE_VALID_UNTRUSTED")
        self.assertEqual(result["registry_snapshot_type"],"RUN_EVIDENCE_SNAPSHOT_NOT_CANONICAL")
        self.assertEqual(base["models"][0]["admission_status"],"NOT_TESTED")

    def test_disqualification_is_recorded_in_failure_history(self):
        base={"models":[{"agent_id":"MXA-08","model_identifier":"vendor/model","failure_history":[]}]}
        agents=[{"agent_id":"MXA-08","model_identifier":"vendor/model",
                 "admission_status":"DISQUALIFIED","status":"disqualified_after_coaching",
                 "task_id":"M-1-08","mission_id":"M-1","failure":"retry_missing_bismillah"}]
        result=build_registry_snapshot(base,agents,[],"456","cafe")
        item=result["models"][0]
        self.assertEqual(item["admission_status"],"DISQUALIFIED")
        self.assertEqual(item["failure_history"][-1]["failure"],"retry_missing_bismillah")

    def test_distinct_peer_review_status_is_copied(self):
        base={"models":[{"agent_id":"MXA-01","model_identifier":"a/model","failure_history":[]}]}
        agents=[{"agent_id":"MXA-01","model_identifier":"a/model","admission_status":"ADMITTED",
                 "status":"responded","task_id":"M-1-01","mission_id":"M-1"}]
        summaries=[{"builder_agent_id":"MXA-01","collective_review_status":"REVIEW_DISAGREEMENT","review_count":2}]
        result=build_registry_snapshot(base,agents,summaries,"789","sha")
        self.assertEqual(result["models"][0]["test_review_status"],"REVIEW_DISAGREEMENT")
        self.assertEqual(result["models"][0]["latest_review_count"],2)

if __name__=="__main__":
    unittest.main()
