import unittest
from pathlib import Path

from mx.ast_v2 import BoolLiteral, IfStatement
from mx.parser_v2 import parse_v2
from mx.typecheck_v2 import check_program, TypeCheckError
from mx.constant_folding_v2 import fold_string_constants
from mx.control_flow_compiler_v2 import compile_cfg_v2
from mx.control_flow_v2 import verify_cfg
from mx.bytecode_v2 import encode_mxbc_v2, decode_mxbc_v2
from mx.runtime_mxbc_v2 import run_mxbc_v2
from mx.opcodes_v2 import BY_MNEMONIC

ROOT = Path(__file__).resolve().parents[1]


class P007R1StringControlFlowTests(unittest.TestCase):
    def read_example(self):
        return (ROOT / "examples" / "string_condition_p007.atom").read_text(encoding="utf-8")

    def pipeline(self, source, entry):
        parsed = parse_v2(source)
        check_program(parsed)
        folded = fold_string_constants(parsed)
        fn = next(fn for fn in folded.functions if fn.name == entry)
        condition = fn.body[0].condition
        if entry.startswith("string_"):
            self.assertIsInstance(condition, BoolLiteral)
        cfg = compile_cfg_v2(parsed, entry=entry)
        self.assertTrue(verify_cfg(cfg))
        artifact = encode_mxbc_v2(cfg)
        decoded, debug = decode_mxbc_v2(artifact)
        self.assertTrue(verify_cfg(decoded))
        result = run_mxbc_v2(artifact)
        return folded, cfg, decoded, artifact, result

    def test_string_equality_selects_true_branch_full_vm_pipeline(self):
        _, cfg, decoded, artifact, result = self.pipeline(self.read_example(), "string_true_path")
        self.assertEqual(result["value"], 101)
        self.assertEqual(cfg.functions[0].blocks[0].terminator.opcode, "BRANCH")
        self.assertEqual(decoded.functions[0].blocks[0].instructions[0].opcode, "CONST_BOOL")
        self.assertTrue(artifact.startswith(b"MXBC"))

    def test_string_inequality_selects_false_branch_full_vm_pipeline(self):
        _, cfg, decoded, artifact, result = self.pipeline(self.read_example(), "string_false_path")
        self.assertEqual(result["value"], 404)
        decoded_fn = next(fn for fn in decoded.functions if fn.name == "string_false_path")
        self.assertIs(decoded_fn.blocks[0].instructions[0].operand, False)
        self.assertEqual(decoded_fn.blocks[0].terminator.opcode, "BRANCH")

    def test_string_concatenation_inside_condition(self):
        folded, *_ = self.pipeline(self.read_example(), "string_true_path")
        fn = next(fn for fn in folded.functions if fn.name == "string_true_path")
        self.assertIs(fn.body[0].condition.value, True)

    def test_nested_string_expression_inside_condition(self):
        folded, _, _, _, result = self.pipeline(self.read_example(), "string_nested_path")
        fn = next(fn for fn in folded.functions if fn.name == "string_nested_path")
        self.assertIs(fn.body[0].condition.value, True)
        self.assertEqual(result["value"], 505)

    def test_string_plus_int_rejected_with_source_location(self):
        source = 'fn bad() -> Int {\n  if ("MX" + 7 == "MX7") { return 1 } else { return 2 }\n}'
        with self.assertRaises(TypeCheckError) as caught:
            compile_cfg_v2(parse_v2(source))
        self.assertEqual(caught.exception.category, "type")
        self.assertIsNotNone(caught.exception.span)
        self.assertEqual(caught.exception.span.line, 2)
        diagnostic = caught.exception.format_diagnostic(source, "invalid_string_condition.atom")
        self.assertIn("invalid_string_condition.atom:2:", diagnostic)
        self.assertIn("^", diagnostic)

    def test_folded_condition_reaches_cfg_as_bool_before_lowering(self):
        parsed = parse_v2(self.read_example())
        folded = fold_string_constants(parsed)
        for fn in folded.functions:
            self.assertIsInstance(fn.body[0], IfStatement)
            self.assertIsInstance(fn.body[0].condition, BoolLiteral)
        cfg = compile_cfg_v2(parsed, entry="string_true_path")
        entry = cfg.functions[0].blocks[0]
        self.assertEqual([ins.opcode for ins in entry.instructions], ["CONST_BOOL"])
        self.assertEqual(entry.terminator.opcode, "BRANCH")

    def test_mxbc_encode_decode_and_verifier_compatibility(self):
        _, cfg, decoded, artifact, _ = self.pipeline(self.read_example(), "string_false_path")
        self.assertTrue(verify_cfg(cfg))
        self.assertTrue(verify_cfg(decoded))
        self.assertEqual(decode_mxbc_v2(artifact)[0], decoded)
        self.assertNotIn("CONST_STRING", BY_MNEMONIC)
        self.assertNotIn("CONCAT", BY_MNEMONIC)

    def test_vm_false_condition_executes_else_not_then(self):
        _, _, decoded, _, result = self.pipeline(self.read_example(), "string_false_path")
        self.assertEqual(result["value"], 404)
        decoded_fn = next(fn for fn in decoded.functions if fn.name == "string_false_path")
        self.assertIs(decoded_fn.blocks[0].instructions[0].operand, False)

    def test_existing_int_bool_control_flow_regression(self):
        source = "fn main() -> Int { if ((2 + 3) == 5) { return 7 } else { return 9 } }"
        _, _, _, _, result = self.pipeline(source, "main")
        self.assertEqual(result["value"], 7)

    def test_frozen_mxbc_v2_contract_surface_regression(self):
        self.assertEqual(BY_MNEMONIC["CONST_BOOL"].opcode, 2)
        self.assertNotIn("CONST_STRING", BY_MNEMONIC)
        self.assertNotIn("CONCAT", BY_MNEMONIC)
        _, _, decoded, artifact, _ = self.pipeline(self.read_example(), "string_true_path")
        self.assertEqual(decoded.functions[0].return_type, "Int")
        self.assertTrue(artifact.startswith(b"MXBC"))
        self.assertEqual(artifact[4:6], bytes((2, 0)))

    def test_both_branch_outcomes_are_executable(self):
        source = self.read_example()
        self.assertEqual(self.pipeline(source, "string_true_path")[-1]["value"], 101)
        self.assertEqual(self.pipeline(source, "string_false_path")[-1]["value"], 404)


if __name__ == "__main__":
    unittest.main()
