import hashlib
import random
import unittest

from mx.bytecode import (
    ARTIFACT_SIZE, BytecodeError, HEADER, MAGIC, PAYLOAD, decode,
    encode_sum_even,
)
from mx.compiler import build_identity, compile_source
from mx.native import EXAMPLE, parse
from mx.ir import lower
from mx.semantics import evaluate
from mx.runtime import RuntimeErrorMX, run_bytecode


def artifact_for_payload(payload):
    header = HEADER.pack(MAGIC, 1, 0, 0, len(payload))
    return header + payload + hashlib.sha256(payload).digest()


class BytecodeCodecTests(unittest.TestCase):
    def test_canonical_artifact(self):
        artifact = encode_sum_even()
        self.assertEqual(len(artifact), ARTIFACT_SIZE)
        self.assertEqual(decode(artifact).instructions, (1, 255))
        self.assertEqual(decode(artifact).payload_sha256, hashlib.sha256(PAYLOAD).hexdigest())

    def test_deterministic_encoding(self):
        self.assertEqual(encode_sum_even(), encode_sum_even())

    def test_reject_non_bytes(self):
        for value in ("bytes", bytearray(b"x"), memoryview(b"x"), None):
            with self.subTest(value=type(value).__name__), self.assertRaises(BytecodeError):
                decode(value)

    def test_reject_truncation_and_trailing_bytes(self):
        artifact = encode_sum_even()
        for value in (artifact[:-1], artifact + b"\x00"):
            with self.subTest(length=len(value)), self.assertRaises(BytecodeError):
                decode(value)

    def test_reject_magic_version_flags_length_digest_opcode_and_halt(self):
        original = encode_sum_even()
        cases = []
        cases.append(b"NOPE" + original[4:])
        cases.append(original[:4] + bytes((2, 0)) + original[6:])
        cases.append(original[:6] + b"\x00\x01" + original[8:])
        cases.append(original[:8] + b"\x00\x00\x00\x01" + original[12:])
        cases.append(original[:-1] + bytes((original[-1] ^ 1,)))
        cases.append(original[:12] + b"\x7f\xff" + original[14:])
        cases.append(original[:12] + b"\x01\x01" + original[14:])
        for artifact in cases:
            with self.subTest(artifact=artifact.hex()), self.assertRaises(BytecodeError):
                decode(artifact)


class CompilerAndVMTests(unittest.TestCase):
    def test_source_to_bytecode_to_vm(self):
        artifact = compile_source(EXAMPLE)
        result = run_bytecode(artifact, [1, 2, 3, 4, -6])
        self.assertEqual(result.value, 0)
        self.assertEqual(result.selected, (2, 4, -6))
        self.assertEqual(result.instructions_executed, 2)

    def test_empty_and_zero(self):
        artifact = compile_source(EXAMPLE)
        self.assertEqual(run_bytecode(artifact, []).value, 0)
        self.assertEqual(run_bytecode(artifact, [0]).selected, (0,))

    def test_compile_is_deterministic(self):
        self.assertEqual(compile_source(EXAMPLE), compile_source(EXAMPLE))

    def test_reject_invalid_source(self):
        with self.assertRaises(ValueError):
            compile_source(EXAMPLE.replace("SUM_EVEN", "DELETE_FILES"))

    def test_build_identity(self):
        artifact = compile_source(EXAMPLE)
        identity = build_identity(EXAMPLE, artifact)
        self.assertEqual(identity["artifact_sha256"], hashlib.sha256(artifact).hexdigest())
        self.assertEqual(len(identity["source_sha256"]), 64)

    def test_vm_rejects_bad_inputs(self):
        artifact = compile_source(EXAMPLE)
        for values in ((1, 2), "12", None, [True], ["2"], [10**16], [0] * 10001):
            with self.subTest(values_type=type(values).__name__), self.assertRaises(RuntimeErrorMX):
                run_bytecode(artifact, values)

    def test_vm_rejects_corrupt_artifact(self):
        with self.assertRaises(BytecodeError):
            run_bytecode(b"not bytecode", [2])

    def test_vm_matches_semantic_reference_over_seeded_inputs(self):
        rng = random.Random(0xA70)
        ir = lower(parse(EXAMPLE))
        artifact = compile_source(EXAMPLE)
        for case in range(250):
            values = [rng.randint(-1_000_000, 1_000_000)
                      for _ in range(rng.randint(0, 100))]
            expected_value, expected_selected = evaluate(ir, values)
            actual = run_bytecode(artifact, values)
            with self.subTest(case=case):
                self.assertEqual(actual.value, expected_value)
                self.assertEqual(actual.selected, expected_selected)


if __name__ == "__main__":
    unittest.main()
