"""CLI integration tests for the ATOM v0.2 / MXBC v2.0 vertical slice."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from mx.bytecode_v2 import decode_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2


REPO_ROOT = Path(__file__).resolve().parents[1]
CLI = [sys.executable, "-m", "mx.cli_v2"]


class AtomCliV2Tests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            CLI + [str(item) for item in args],
            cwd=REPO_ROOT,
            text=True,
            capture_output=True,
            check=False,
            timeout=15,
        )

    def test_run_counted_loop_source_to_verified_mxbc_and_vm(self):
        source = REPO_ROOT / "examples" / "for_loop_p010.atom"
        completed = self.run_cli("run", source)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        payload = json.loads(completed.stdout)
        self.assertEqual(payload["status"], "executed")
        self.assertEqual(payload["value"], 10)
        self.assertGreater(payload["instructions_executed"], 0)
        self.assertEqual(len(payload["source_sha256"]), 64)
        self.assertEqual(len(payload["mxbc_sha256"]), 64)

    def test_run_function_with_json_arguments(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "double.atom"
            source.write_text(
                "fn double(value: Int) -> Int { return value * 2 }\n",
                encoding="utf-8",
            )
            completed = self.run_cli("run", source, "--args", "[21]")
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(json.loads(completed.stdout)["value"], 42)

    def test_compile_writes_decodable_mxbc_and_refuses_overwrite_by_default(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "sum.atom"
            output = Path(directory) / "build" / "sum.mxbc"
            source.write_text(
                "fn sum(a: Int, b: Int) -> Int { return a + b }\n",
                encoding="utf-8",
            )
            first = self.run_cli("compile", source, "--output", output)
            self.assertEqual(first.returncode, 0, first.stderr)
            artifact = output.read_bytes()
            program, _debug = decode_mxbc_v2(artifact)
            self.assertEqual(program.entry, "sum")
            self.assertEqual(run_mxbc_v2(artifact, [19, 23])["value"], 42)

            second = self.run_cli("compile", source, "--output", output)
            self.assertEqual(second.returncode, 2)
            self.assertIn("already exists", second.stderr)

            forced = self.run_cli("compile", source, "--output", output, "--force")
            self.assertEqual(forced.returncode, 0, forced.stderr)

    def test_invalid_source_returns_source_diagnostic_without_traceback(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "broken.atom"
            source.write_text("fn broken( -> Int { return 1 }\n", encoding="utf-8")
            completed = self.run_cli("run", source)
        self.assertEqual(completed.returncode, 2)
        self.assertIn("broken.atom", completed.stderr)
        self.assertNotIn("Traceback", completed.stderr)
        self.assertEqual(completed.stdout, "")

    def test_args_must_be_json_array(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "main.atom"
            source.write_text("fn main() -> Int { return 7 }\n", encoding="utf-8")
            completed = self.run_cli("run", source, "--args", '{"x": 1}')
        self.assertEqual(completed.returncode, 2)
        self.assertIn("JSON array", completed.stderr)


if __name__ == "__main__":
    unittest.main()
