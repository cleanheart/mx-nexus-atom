"""Integrity tests for the shared MX-ATOM agent registry and curriculum."""
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads((ROOT / "agents" / "registry.json").read_text(encoding="utf-8"))

    def test_registry_schema_and_baseline(self):
        self.assertEqual(self.registry["schema_version"], "1.2.0")
        self.assertEqual(self.registry["baseline_sha"], "7f2d7894e438123684e755031c279aa95191b69a")
        self.assertEqual(self.registry["admission_policy_version"], "2")

    def test_agent_ids_and_model_refs_are_unique(self):
        models = self.registry["models"]
        ids = [item["agent_id"] for item in models]
        refs = [item["model_identifier"] for item in models]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(refs), len(set(refs)))
        self.assertGreaterEqual(len(models), 15)


    def test_cleanheart_is_one_unique_unverified_coordinator_model(self):
        item = next(x for x in self.registry["models"] if x["agent_id"] == "MXA-11")
        self.assertEqual(item["display_name"], "CleanHeart")
        self.assertEqual(item["role"], "cleanheart-coordinator")
        self.assertTrue(item["coordinator"])
        self.assertEqual(item["admission_status"], "NOT_TESTED")
        self.assertEqual(len([x for x in self.registry["models"] if x.get("coordinator", False)]), 1)

    def test_replacements_are_distinct_unverified_candidates(self):
        by_id = {item["agent_id"]: item for item in self.registry["models"]}
        for pair in self.registry["candidate_replacements"]:
            candidate = by_id[pair["candidate"]]
            replaced = by_id[pair["replaces"]]
            self.assertEqual(candidate["replacement_for"], replaced["agent_id"])
            self.assertEqual(candidate["admission_status"], "NOT_TESTED")
            self.assertEqual(candidate["remediation_status"], "CANDIDATE_NOT_YET_TESTED")

    def test_curriculum_has_end_to_end_language_engineering_stages(self):
        text = (ROOT / "agents" / "coding-curriculum.md").read_text(encoding="utf-8")
        for topic in ("Lexing", "Grammar and parsing", "AST design", "Names and binding",
                      "Types and semantics", "Typed Flow IR", "Control-flow graphs",
                      "Dataflow analysis", "Scope lifetime and cleanup", "Bytecode and virtual machines",
                      "Testing", "Diagnostics", "Security and reliability"):
            self.assertIn(topic, text)

    def test_task_contract_keeps_model_output_untrusted(self):
        text = (ROOT / "agents" / "task-contract.md").read_text(encoding="utf-8")
        self.assertIn("untrusted", text.lower())
        self.assertIn("Owner approval", text)

if __name__ == "__main__":
    unittest.main()
