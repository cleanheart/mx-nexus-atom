import unittest
from pathlib import Path

from mx.bytecode_v2 import compile_source_mxbc_v2, decode_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2, MXBCV2RuntimeError
from mx.runtime_v2 import INT_MIN, INT_MAX

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "examples" / "mx_agent_session_p006.atom").read_text(encoding="utf-8")
BASE = 1_000_000_000_000_000


def fields(token):
    if token < 0:
        return None
    return {
        "version": token // BASE,
        "sequence": (token // 1_000_000_000) % 1_000_000,
        "state": (token // 10_000_000) % 100,
        "action": (token // 10_000) % 1_000,
        "authorization": (token // 1_000) % 10,
        "result": token % 1_000,
    }


class AgentSessionP006Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.artifact = compile_source_mxbc_v2(
            SOURCE, entry="session_init", filename="mx_agent_session_p006.atom"
        )
        cls.decoded, cls.debug = decode_mxbc_v2(cls.artifact)

    def call(self, function, args=()):
        # Compile with the selected function as entry; all invocations use a fresh VM.
        artifact = compile_source_mxbc_v2(
            SOURCE, entry=function, filename="mx_agent_session_p006.atom"
        )
        return run_mxbc_v2(artifact, list(args))["value"]

    def test_new_session_initialization(self):
        token = self.call("session_init")
        self.assertEqual(fields(token), {
            "version": 1, "sequence": 0, "state": 0,
            "action": 0, "authorization": 0, "result": 0,
        })

    def test_valid_inspect_request_is_proposed_and_authorized_not_executed(self):
        token = self.call("session_step", (self.call("session_init"), 1, 1))
        self.assertEqual(fields(token), {
            "version": 1, "sequence": 1, "state": 0,
            "action": 101, "authorization": 1, "result": 0,
        })

    def test_advance_selects_a_different_action(self):
        token = self.call("session_step", (self.call("session_init"), 2, 1))
        self.assertEqual(fields(token)["action"], 202)

    def test_pending_authorized_action_blocks_next_step(self):
        token = self.call("session_step", (self.call("session_init"), 1, 1))
        self.assertEqual(self.call("session_step", (token, 2, 1)), -5)

    def test_action_result_received_updates_state_only_after_success(self):
        pending = self.call("session_step", (self.call("session_init"), 1, 1))
        completed = self.call("record_action_result", (pending, 1))
        self.assertEqual(fields(completed)["state"], 1)
        self.assertEqual(fields(completed)["result"], 1)
        self.assertEqual(fields(completed)["sequence"], 1)

    def test_reported_action_failure_preserves_agent_state(self):
        pending = self.call("session_step", (self.call("session_init"), 2, 1))
        failed = self.call("record_action_result", (pending, 2))
        self.assertEqual(fields(failed)["state"], 0)
        self.assertEqual(fields(failed)["result"], 2)

    def test_session_resume_across_separate_runtime_invocations(self):
        first = self.call("session_step", (self.call("session_init"), 1, 1))
        result_received = self.call("record_action_result", (first, 1))
        resumed = self.call("session_step", (result_received, 2, 0))
        self.assertEqual(fields(resumed)["sequence"], 2)
        self.assertEqual(fields(resumed)["state"], 1)
        self.assertEqual(fields(resumed)["action"], 202)
        self.assertEqual(fields(resumed)["authorization"], 0)

    def test_authorization_rejection_does_not_advance_state(self):
        denied = self.call("session_step", (self.call("session_init"), 2, 0))
        self.assertEqual(fields(denied)["state"], 0)
        self.assertEqual(fields(denied)["action"], 202)
        self.assertEqual(fields(denied)["authorization"], 0)
        self.assertEqual(fields(denied)["sequence"], 1)
        self.assertEqual(self.call("session_step_status", (self.call("session_init"), 2, 0)), 1)

    def test_invalid_input_is_explicitly_rejected_and_preserves_session(self):
        initial = self.call("session_init")
        self.assertEqual(self.call("session_step_status", (initial, 77, 1)), 0)
        self.assertEqual(self.call("session_step", (initial, 77, 1)), initial)

    def test_invalid_authorization_is_rejected(self):
        initial = self.call("session_init")
        self.assertEqual(self.call("session_step", (initial, 1, 9)), -2)

    def test_invalid_session_is_rejected(self):
        self.assertEqual(self.call("session_step", (123, 1, 1)), -1)

    def test_sequence_boundary_and_exhaustion(self):
        max_sequence_session = BASE + 999_999 * 1_000_000_000
        self.assertEqual(self.call("session_step", (max_sequence_session, 1, 0)), -3)
        out_of_range_sequence = BASE + 1_000_000 * 1_000_000_000
        self.assertEqual(self.call("session_step", (out_of_range_sequence, 1, 0)), -1)

    def test_deterministic_repeated_execution(self):
        initial = self.call("session_init")
        first = self.call("session_step", (initial, 1, 1))
        second = self.call("session_step", (initial, 1, 1))
        self.assertEqual(first, second)

    def test_full_source_to_mxbc_to_runtime(self):
        artifact = compile_source_mxbc_v2(SOURCE, entry="session_init")
        decoded, debug = decode_mxbc_v2(artifact)
        self.assertTrue(decoded.functions)
        self.assertEqual(debug, ())
        self.assertEqual(run_mxbc_v2(artifact, [])["value"], BASE)

    def test_session_values_stay_inside_signed_64_bit_range(self):
        max_token = BASE + 999_999 * 1_000_000_000 + 99 * 10_000_000 + 202 * 10_000 + 1_000 + 2
        self.assertGreaterEqual(max_token, INT_MIN)
        self.assertLessEqual(max_token, INT_MAX)
        self.assertLess(max_token, 2_000_000_000_000_000)

    def test_runtime_checked_overflow_remains_enforced(self):
        overflow_source = "fn overflow() -> Int { return 9223372036854775807 + 1 }"
        artifact = compile_source_mxbc_v2(overflow_source, entry="overflow")
        with self.assertRaises(MXBCV2RuntimeError):
            run_mxbc_v2(artifact, [])

    def test_p005_agent_kernel_regression(self):
        p005 = (ROOT / "examples" / "mx_agent_kernel_p005.atom").read_text(encoding="utf-8")
        artifact = compile_source_mxbc_v2(p005, entry="agent_step")
        self.assertEqual(run_mxbc_v2(artifact, [0, 1])["value"], 110101)
        self.assertEqual(run_mxbc_v2(artifact, [0, 2])["value"], 120201)
