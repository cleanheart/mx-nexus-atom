import json
import tempfile
import unittest
from pathlib import Path
from tools.load_mission import resolve_mission, write_github_env

class MissionLoaderTests(unittest.TestCase):
    def test_loads_owner_mission_from_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"mission.json"
            path.write_text(json.dumps({
                "mission_id":"M-1","research_question":"Test the parser",
                "owner_context":"Mirror only"
            }),encoding="utf-8")
            result=resolve_mission({},path)
        self.assertEqual(result["mission_id"],"M-1")
        self.assertEqual(result["research_question"],"Test the parser")

    def test_workflow_inputs_override_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"mission.json"
            path.write_text(json.dumps({
                "mission_id":"M-file","research_question":"File question",
                "owner_context":"file context"
            }),encoding="utf-8")
            result=resolve_mission({
                "MX_MISSION_ID":"M-input","MX_RESEARCH_QUESTION":"Input question"
            },path)
        self.assertEqual(result["mission_id"],"M-input")
        self.assertEqual(result["research_question"],"Input question")
        self.assertEqual(result["owner_context"],"file context")

    def test_missing_required_fields_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"mission.json"
            path.write_text("{}",encoding="utf-8")
            with self.assertRaises(ValueError):
                resolve_mission({},path)

    def test_github_env_is_single_line_safe(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"env"
            write_github_env({"MX_OWNER_CONTEXT":"line1"+chr(10)+"line2"},path)
            self.assertEqual(path.read_text(encoding="utf-8"),"MX_OWNER_CONTEXT=line1 line2\n")

if __name__=="__main__":
    unittest.main()
