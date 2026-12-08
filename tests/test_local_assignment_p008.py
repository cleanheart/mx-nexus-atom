import unittest

from mx.parser_v2 import parse_v2
from mx.typecheck_v2 import check_program, TypeCheckError
from mx.control_flow_compiler_v2 import compile_cfg_v2
from mx.bytecode_v2 import encode_mxbc_v2, decode_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2


class LocalReassignmentP008Tests(unittest.TestCase):
    def compile_run(self, source, entry="main", args=()):
        program = parse_v2(source)
        check_program(program)
        cfg = compile_cfg_v2(program, entry=entry)
        artifact = encode_mxbc_v2(cfg)
        decoded, _ = decode_mxbc_v2(artifact)
        self.assertEqual(decoded.entry, entry)
        return run_mxbc_v2(artifact, args)

    def test_parameter_derived_local_can_be_reassigned_and_executed(self):
        source = """fn main(start: Int) -> Int {
  let total: Int = start
  total = total + 7
  return total
}"""
        result = self.compile_run(source, args=(5,))
        self.assertEqual(result["value"], 12)
        self.assertGreater(result["instructions_executed"], 0)

    def test_assignment_in_both_if_branches_reaches_merge(self):
        source = """fn main(flag: Bool) -> Int {
  let value: Int = 1
  if (flag) { value = 20 } else { value = 30 }
  return value
}"""
        self.assertEqual(self.compile_run(source, args=(True,))["value"], 20)
        self.assertEqual(self.compile_run(source, args=(False,))["value"], 30)

    def test_bool_local_reassignment(self):
        source = """fn main() -> Bool {
  let ready: Bool = false
  ready = true
  return ready
}"""
        self.assertIs(self.compile_run(source)["value"], True)

    def test_unknown_assignment_target_rejected(self):
        source = "fn main() -> Int { missing = 3 return 0 }"
        with self.assertRaisesRegex(TypeCheckError, "Unknown local"):
            check_program(parse_v2(source))

    def test_assignment_type_mismatch_rejected(self):
        source = """fn main() -> Int {
  let count: Int = 1
  count = true
  return count
}"""
        with self.assertRaisesRegex(TypeCheckError, "expected Int, got Bool"):
            check_program(parse_v2(source))

    def test_assignment_does_not_create_or_shadow_a_local(self):
        source = """fn main() -> Int {
  if (true) { value = 2 } else { return 0 }
  return 1
}"""
        with self.assertRaisesRegex(TypeCheckError, "Unknown local"):
            check_program(parse_v2(source))


if __name__ == "__main__":
    unittest.main()
