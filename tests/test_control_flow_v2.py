import unittest
from unittest.mock import patch

from mx.ir_v2 import Instruction
from mx.runtime_v2 import run_cfg_v2, RuntimeV2Error
from mx.control_flow_v2 import (
    BasicBlock, CFGFunction, CFGProgram, CFGValidationError, verify_cfg,
)


def fn(blocks, *, locals_=(), result="Int", params=(), entry=0):
    return CFGProgram(2, (
        CFGFunction("main", tuple(params), result, tuple(locals_), entry, tuple(blocks)),
    ), "main")


class CFGStructureTests(unittest.TestCase):
    def test_true_and_false_branches_return(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_BOOL", True),),
                       Instruction("BRANCH", (1, 2))),
            BasicBlock(1, (Instruction("CONST_INT", 7),), Instruction("RETURN")),
            BasicBlock(2, (Instruction("CONST_INT", 9),), Instruction("RETURN")),
        ))
        self.assertTrue(verify_cfg(program))

    def test_nested_shape_with_merge(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_BOOL", True),),
                       Instruction("BRANCH", (1, 2))),
            BasicBlock(1, (Instruction("CONST_INT", 4),), Instruction("JUMP", 3)),
            BasicBlock(2, (Instruction("CONST_INT", 5),), Instruction("JUMP", 3)),
            BasicBlock(3, (), Instruction("RETURN")),
        ))
        # Both paths reach the merge with one Int on the stack.
        self.assertTrue(verify_cfg(program))

    def test_reject_stack_shape_mismatch_at_join(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_BOOL", True),),
                       Instruction("BRANCH", (1, 2))),
            BasicBlock(1, (Instruction("CONST_INT", 1),), Instruction("JUMP", 3)),
            BasicBlock(2, (), Instruction("JUMP", 3)),
            BasicBlock(3, (), Instruction("RETURN")),
        ))
        with self.assertRaisesRegex(CFGValidationError, "Incompatible"):
            verify_cfg(program)

    def test_reject_local_initialization_mismatch_at_join(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_BOOL", True),),
                       Instruction("BRANCH", (1, 2))),
            BasicBlock(1, (Instruction("CONST_INT", 1),
                           Instruction("STORE_LOCAL", 0)), Instruction("JUMP", 3)),
            BasicBlock(2, (), Instruction("JUMP", 3)),
            BasicBlock(3, (Instruction("LOAD_LOCAL", 0),), Instruction("RETURN")),
        ), locals_=("Int",))
        with self.assertRaisesRegex(CFGValidationError, "Incompatible"):
            verify_cfg(program)

    def test_reject_uninitialized_local(self):
        program = fn((
            BasicBlock(0, (Instruction("LOAD_LOCAL", 0),), Instruction("RETURN")),
        ), locals_=("Int",))
        with self.assertRaisesRegex(CFGValidationError, "uninitialized"):
            verify_cfg(program)

    def test_reject_int_branch_condition(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_INT", 1),),
                       Instruction("BRANCH", (1, 2))),
            BasicBlock(1, (Instruction("CONST_INT", 1),), Instruction("RETURN")),
            BasicBlock(2, (Instruction("CONST_INT", 2),), Instruction("RETURN")),
        ))
        with self.assertRaises(CFGValidationError):
            verify_cfg(program)

    def test_reject_missing_target_and_cycle(self):
        missing = fn((BasicBlock(0, (), Instruction("JUMP", 9)),))
        with self.assertRaisesRegex(CFGValidationError, "Missing target"):
            verify_cfg(missing)
        cycle = fn((
            BasicBlock(0, (), Instruction("JUMP", 1)),
            BasicBlock(1, (), Instruction("JUMP", 0)),
        ))
        with self.assertRaisesRegex(CFGValidationError, "cycle"):
            verify_cfg(cycle)

    def test_reject_unreachable_block(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_INT", 1),), Instruction("RETURN")),
            BasicBlock(1, (Instruction("CONST_INT", 2),), Instruction("RETURN")),
        ))
        with self.assertRaisesRegex(CFGValidationError, "Unreachable"):
            verify_cfg(program)

    def test_parameter_slots_are_initialized(self):
        program = fn((
            BasicBlock(0, (Instruction("LOAD_LOCAL", 0),), Instruction("RETURN")),
        ), locals_=("Int",), params=("Int",))
        self.assertTrue(verify_cfg(program))


class CFGUnifiedVerifierTests(unittest.TestCase):
    def test_bool_equality_and_inequality_are_accepted(self):
        for left, right, opcode in (
            (True, True, "EQ"), (False, False, "EQ"),
            (True, False, "EQ"), (True, False, "NE"),
        ):
            with self.subTest(left=left, right=right, opcode=opcode):
                program = fn((BasicBlock(0, (
                    Instruction("CONST_BOOL", left),
                    Instruction("CONST_BOOL", right),
                    Instruction(opcode),
                ), Instruction("RETURN")),), result="Bool")
                self.assertTrue(verify_cfg(program))

    def test_mixed_int_bool_equality_is_rejected(self):
        for opcode in ("EQ", "NE"):
            program = fn((BasicBlock(0, (
                Instruction("CONST_INT", 1),
                Instruction("CONST_BOOL", True),
                Instruction(opcode),
            ), Instruction("RETURN")),), result="Bool")
            with self.assertRaisesRegex(CFGValidationError, "same type"):
                verify_cfg(program)

    def test_stack_depth_boundaries_1023_and_1024_are_accepted(self):
        from mx.typed_state_v2 import MAX_OPERAND_STACK_DEPTH
        for depth in (MAX_OPERAND_STACK_DEPTH - 1, MAX_OPERAND_STACK_DEPTH):
            locals_ = ("Int",) * (depth - 1)
            instructions = (
                tuple(Instruction("CONST_INT", 1) for _ in range(depth))
                + tuple(Instruction("STORE_LOCAL", i) for i in range(depth - 1))
            )
            program = fn((BasicBlock(0, instructions, Instruction("RETURN")),),
                         locals_=locals_)
            with self.subTest(depth=depth):
                self.assertTrue(verify_cfg(program))
                self.assertEqual(run_cfg_v2(program)["value"], 1)

    def test_stack_depth_1025_is_rejected(self):
        from mx.typed_state_v2 import MAX_OPERAND_STACK_DEPTH
        depth = MAX_OPERAND_STACK_DEPTH + 1
        locals_ = ("Int",) * (depth - 1)
        instructions = (
            tuple(Instruction("CONST_INT", 1) for _ in range(depth))
            + tuple(Instruction("STORE_LOCAL", i) for i in range(depth - 1))
        )
        program = fn((BasicBlock(0, instructions, Instruction("RETURN")),),
                     locals_=locals_)
        with self.assertRaisesRegex(CFGValidationError, "Maximum operand stack depth"):
            verify_cfg(program)

    def test_reject_join_with_same_depth_but_different_types(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_BOOL", True),),
                       Instruction("BRANCH", (1, 2))),
            BasicBlock(1, (Instruction("CONST_INT", 1),), Instruction("JUMP", 3)),
            BasicBlock(2, (Instruction("CONST_BOOL", False),), Instruction("JUMP", 3)),
            BasicBlock(3, (), Instruction("RETURN")),
        ))
        with self.assertRaisesRegex(CFGValidationError, "Incompatible"):
            verify_cfg(program)

    def test_cfg_runtime_executes_valid_branch_paths(self):
        program = fn((
            BasicBlock(0, (Instruction("LOAD_LOCAL", 0),),
                       Instruction("BRANCH", (1, 2))),
            BasicBlock(1, (Instruction("CONST_INT", 7),), Instruction("RETURN")),
            BasicBlock(2, (Instruction("CONST_INT", 9),), Instruction("RETURN")),
        ), locals_=("Bool",), params=("Bool",))
        self.assertEqual(run_cfg_v2(program, [True])["value"], 7)
        self.assertEqual(run_cfg_v2(program, [False])["value"], 9)

    def test_cfg_runtime_rejects_invalid_branch_target(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_BOOL", True),),
                       Instruction("BRANCH", (1, 99))),
            BasicBlock(1, (Instruction("CONST_INT", 1),), Instruction("RETURN")),
        ))
        with self.assertRaises(CFGValidationError):
            run_cfg_v2(program)

    def test_cfg_runtime_executes_bool_equality(self):
        program = fn((BasicBlock(0, (
            Instruction("CONST_BOOL", True),
            Instruction("CONST_BOOL", False),
            Instruction("EQ"),
        ), Instruction("RETURN")),), result="Bool")
        self.assertIs(run_cfg_v2(program)["value"], False)

    def test_cfg_runtime_enforces_stack_depth_defensively(self):
        from mx.typed_state_v2 import MAX_OPERAND_STACK_DEPTH
        program = fn((BasicBlock(0, tuple(
            Instruction("CONST_INT", 1)
            for _ in range(MAX_OPERAND_STACK_DEPTH + 1)
        ), Instruction("RETURN")),))
        with patch("mx.control_flow_v2.verify_cfg"):
            with self.assertRaisesRegex(RuntimeV2Error, "Maximum operand stack depth"):
                run_cfg_v2(program)

    def test_reject_malformed_cfg_records_without_host_exception(self):
        malformed_block = CFGProgram(2, (
            CFGFunction("main", (), "Int", (), 0, (None,)),
        ), "main")
        with self.assertRaises(CFGValidationError):
            verify_cfg(malformed_block)
        malformed_instruction = fn((
            BasicBlock(0, (None,), Instruction("RETURN")),
        ))
        with self.assertRaises(CFGValidationError):
            verify_cfg(malformed_instruction)

if __name__ == "__main__":
    unittest.main()


class CFGRuntimeLocalDefenseTests(unittest.TestCase):
    def forged(self, instructions, *, local_types=("Int",), params=(), args=()):
        program = fn((BasicBlock(0, tuple(instructions), Instruction("RETURN")),),
                     locals_=local_types, params=params)
        return program, args

    def test_cfg_runtime_rejects_invalid_local_indices_even_when_verifier_is_bypassed(self):
        for index in (-1, 1, True, "0"):
            for opcode in ("LOAD_LOCAL", "STORE_LOCAL", "KILL_LOCAL"):
                instructions = []
                if opcode == "STORE_LOCAL":
                    instructions.append(Instruction("CONST_INT", 5))
                program, args = self.forged(
                    instructions + [Instruction(opcode, index)],
                    params=("Int",), args=(1,)
                )
                with self.subTest(index=index, opcode=opcode):
                    with patch("mx.control_flow_v2.verify_cfg"):
                        with self.assertRaisesRegex(RuntimeV2Error, "Invalid local slot"):
                            run_cfg_v2(program, args)

    def test_cfg_runtime_kill_requires_initialized_local(self):
        program, args = self.forged((Instruction("KILL_LOCAL", 0),))
        with patch("mx.control_flow_v2.verify_cfg"):
            with self.assertRaisesRegex(RuntimeV2Error, "Kill of uninitialized local"):
                run_cfg_v2(program, args)

    def test_cfg_runtime_kill_then_read_rejects(self):
        program, args = self.forged((
            Instruction("CONST_INT", 3), Instruction("STORE_LOCAL", 0),
            Instruction("KILL_LOCAL", 0), Instruction("LOAD_LOCAL", 0),
        ))
        with patch("mx.control_flow_v2.verify_cfg"):
            with self.assertRaisesRegex(RuntimeV2Error, "Read of uninitialized local"):
                run_cfg_v2(program, args)
