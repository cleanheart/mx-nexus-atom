import unittest

from mx.parser_v2 import parse_v2
from mx.typecheck_v2 import check_program, TypeCheckError
from mx.control_flow_compiler_v2 import compile_cfg_v2
from mx.bytecode_v2 import encode_mxbc_v2, decode_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2, MXBCV2RuntimeError
from mx.control_flow_v2 import verify_cfg


class WhileLoopP009Tests(unittest.TestCase):
    def compile_run(self, source, *, args=(), max_steps=1_000_000):
        program = parse_v2(source)
        check_program(program)
        cfg = compile_cfg_v2(program)
        self.assertTrue(verify_cfg(cfg))
        artifact = encode_mxbc_v2(cfg)
        decoded, _ = decode_mxbc_v2(artifact)
        self.assertEqual(decoded.entry, "main")
        return run_mxbc_v2(artifact, args, max_steps=max_steps), cfg

    def test_requested_five_iteration_loop_returns_ten(self):
        source = """fn main() -> Int {
  let total: Int = 0
  let count: Int = 0
  while (count < 5) {
    total = total + count
    count = count + 1
  }
  return total
}"""
        result, cfg = self.compile_run(source)
        self.assertEqual(result["value"], 10)
        self.assertGreater(result["instructions_executed"], 0)
        self.assertTrue(any(
            block.terminator.opcode == "JUMP"
            and block.terminator.operand <= block.block_id
            for block in cfg.functions[0].blocks
        ))

    def test_zero_iteration_loop_preserves_initial_value(self):
        source = """fn main() -> Int {
  let total: Int = 9
  let count: Int = 5
  while (count < 5) { total = 0 }
  return total
}"""
        result, _ = self.compile_run(source)
        self.assertEqual(result["value"], 9)

    def test_nested_if_and_multiple_loop_iterations(self):
        source = """fn main() -> Int {
  let total: Int = 0
  let count: Int = 0
  while (count < 4) {
    if (count < 2) {
      total = total + 1
    } else {
      total = total + 2
    }
    count = count + 1
  }
  return total
}"""
        result, _ = self.compile_run(source)
        self.assertEqual(result["value"], 6)

    def test_non_bool_condition_is_rejected(self):
        source = """fn main() -> Int {
  while (1) { return 1 }
  return 0
}"""
        with self.assertRaisesRegex(TypeCheckError, "while condition must be Bool"):
            check_program(parse_v2(source))

    def test_bool_condition_is_accepted(self):
        source = """fn main() -> Int {
  let ready: Bool = false
  while (ready) { return 1 }
  return 0
}"""
        result, _ = self.compile_run(source)
        self.assertEqual(result["value"], 0)

    def test_non_terminating_loop_stops_at_instruction_budget(self):
        source = """fn main() -> Int {
  while (true) { }
  return 0
}"""
        program = parse_v2(source)
        check_program(program)
        cfg = compile_cfg_v2(program)
        artifact = encode_mxbc_v2(cfg)
        with self.assertRaisesRegex(MXBCV2RuntimeError, "Instruction budget exceeded"):
            run_mxbc_v2(artifact, max_steps=40)


if __name__ == "__main__":
    unittest.main()
