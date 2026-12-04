import unittest

from mx.ast_v2 import IfStatement
from mx.parser_v2 import parse_v2, ParseError
from mx.typecheck_v2 import check_program, TypeCheckError
from mx.control_flow_compiler_v2 import compile_cfg_v2, compile_verified_ir_v2, VerifiedIR
from mx.control_flow_v2 import verify_cfg


class StructuredControlFlowTests(unittest.TestCase):
    def test_parse_and_lower_if_else(self):
        source = """fn choose(x: Int) -> Int {
  if (x > 0) {
    return 7
  } else {
    return 9
  }
}"""
        program = parse_v2(source)
        self.assertIsInstance(program.functions[0].body[0], IfStatement)
        cfg = compile_cfg_v2(program)
        self.assertTrue(verify_cfg(cfg))
        self.assertEqual(len(cfg.functions[0].blocks), 3)

    def test_nested_if_else(self):
        source = """fn choose(x: Int) -> Int {
  if (x > 0) {
    if (x > 10) { return 1 } else { return 2 }
  } else {
    return 3
  }
}"""
        cfg = compile_cfg_v2(parse_v2(source))
        self.assertTrue(verify_cfg(cfg))
        self.assertGreaterEqual(len(cfg.functions[0].blocks), 5)

    def test_nested_block_ids_follow_depth_first_source_order(self):
        source = """fn choose(x: Int) -> Int {
  if (x > 0) {
    if (x > 10) { return 1 } else { return 2 }
  } else {
    return 3
  }
}"""
        cfg = compile_cfg_v2(parse_v2(source))
        blocks = {block.block_id: block for block in cfg.functions[0].blocks}
        self.assertEqual(blocks[0].terminator.operand, (1, 4))
        self.assertEqual(blocks[1].terminator.operand, (2, 3))

    def test_branch_local_does_not_escape(self):
        source = """fn bad(x: Int) -> Int {
  if (x > 0) { let y: Int = 1 return y } else { return y }
}"""
        with self.assertRaises(TypeCheckError):
            check_program(parse_v2(source))

    def test_int_condition_rejected(self):
        source = """fn bad(x: Int) -> Int {
  if (x) { return 1 } else { return 2 }
}"""
        with self.assertRaises(TypeCheckError):
            compile_cfg_v2(parse_v2(source))

    def test_missing_else_rejected(self):
        source = "fn bad(x: Int) -> Int { if (x > 0) { return 1 } }"
        with self.assertRaises(ParseError):
            parse_v2(source)

    def test_one_arm_returns_and_other_continues(self):
        source = """fn choose(x: Int) -> Int {
  if (x > 0) { return 1 } else { let y: Int = 2 }
  return 3
}"""
        cfg = compile_cfg_v2(parse_v2(source))
        self.assertTrue(verify_cfg(cfg))

    def test_incompatible_branch_return_type_rejected(self):
        source = """fn bad(x: Int) -> Int {
  if (x > 0) { return true } else { return 2 }
}"""
        with self.assertRaises(TypeCheckError):
            compile_cfg_v2(parse_v2(source))


    def test_branch_local_slots_are_killed_before_join(self):
        source = """fn choose(x: Int) -> Int {
  if (x > 0) {
    let left: Int = 1
  } else {
    let right: Bool = true
  }
  return 5
}"""
        cfg = compile_cfg_v2(parse_v2(source))
        self.assertTrue(verify_cfg(cfg))
        opcodes = [ins.opcode for block in cfg.functions[0].blocks for ins in block.instructions]
        self.assertGreaterEqual(opcodes.count("KILL_LOCAL"), 2)

    def test_verified_ir_wrapper(self):
        source = "fn main(x: Int) -> Int { if (x == 0) { return 0 } else { return x } }"
        result = compile_verified_ir_v2(parse_v2(source))
        self.assertIsInstance(result, VerifiedIR)
        self.assertTrue(verify_cfg(result.program))


if __name__ == "__main__":
    unittest.main()
