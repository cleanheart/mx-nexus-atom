import unittest

from mx.ir_v2 import Instruction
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
        with self.assertRaisesRegex(CFGValidationError, "uninitialized"):
            verify_cfg(program)

    def test_reject_uninitialized_local(self):
        program = fn((
            BasicBlock(0, (Instruction("LOAD_LOCAL", 0),), Instruction("RETURN")),
        ), locals_=("Int",))
        with self.assertRaisesRegex(CFGValidationError, "uninitialized"):
            verify_cfg(program)

    def test_bool_equality_and_inequality_are_valid(self):
        for opcode in ("EQ", "NE"):
            for value in (True, False):
                program = fn((
                    BasicBlock(0, (
                        Instruction("CONST_BOOL", value),
                        Instruction("CONST_BOOL", value),
                        Instruction(opcode),
                    ), Instruction("RETURN")),
                ), result="Bool")
                self.assertTrue(verify_cfg(program))

    def test_reject_mixed_int_bool_equality(self):
        for opcode in ("EQ", "NE"):
            program = fn((
                BasicBlock(0, (
                    Instruction("CONST_INT", 1),
                    Instruction("CONST_BOOL", True),
                    Instruction(opcode),
                ), Instruction("RETURN")),
            ), result="Bool")
            with self.assertRaisesRegex(CFGValidationError, "same type"):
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
            BasicBlock(1, (), Instruction("JUMP", 2)),
            BasicBlock(2, (), Instruction("JUMP", 1)),
        ))
        with self.assertRaisesRegex(CFGValidationError, "reachable RETURN"):
            verify_cfg(cycle)

    def test_reject_unreachable_block(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_INT", 1),), Instruction("RETURN")),
            BasicBlock(1, (Instruction("CONST_INT", 2),), Instruction("RETURN")),
        ))
        with self.assertRaisesRegex(CFGValidationError, "Unreachable"):
            verify_cfg(program)


    def test_kill_local_ends_initialization(self):
        program = fn((
            BasicBlock(0, (
                Instruction("CONST_INT", 3),
                Instruction("STORE_LOCAL", 0),
                Instruction("KILL_LOCAL", 0),
                Instruction("LOAD_LOCAL", 0),
            ), Instruction("RETURN")),
        ), locals_=("Int",))
        with self.assertRaisesRegex(CFGValidationError, "uninitialized"):
            verify_cfg(program)

    def test_kill_local_then_store_reinitializes_local(self):
        program = fn((
            BasicBlock(0, (
                Instruction("CONST_INT", 3),
                Instruction("STORE_LOCAL", 0),
                Instruction("KILL_LOCAL", 0),
                Instruction("CONST_INT", 9),
                Instruction("STORE_LOCAL", 0),
                Instruction("LOAD_LOCAL", 0),
            ), Instruction("RETURN")),
        ), locals_=("Int",))
        self.assertTrue(verify_cfg(program))

    def test_reject_unexpected_operand_for_zero_operand_instruction(self):
        program = fn((
            BasicBlock(0, (
                Instruction("CONST_INT", 1),
                Instruction("CONST_INT", 2),
                Instruction("ADD", 99),
            ), Instruction("RETURN")),
        ))
        with self.assertRaisesRegex(CFGValidationError, "Unexpected operand"):
            verify_cfg(program)

    def test_reject_malformed_instruction_and_terminator_records(self):
        malformed_instruction = fn((
            BasicBlock(0, (object(),), Instruction("RETURN")),
        ))
        with self.assertRaisesRegex(CFGValidationError, "Malformed instruction"):
            verify_cfg(malformed_instruction)
        malformed_terminator = fn((
            BasicBlock(0, (), object()),
        ))
        with self.assertRaisesRegex(CFGValidationError, "Malformed block"):
            verify_cfg(malformed_terminator)

    def test_parameter_slots_are_initialized(self):
        program = fn((
            BasicBlock(0, (Instruction("LOAD_LOCAL", 0),), Instruction("RETURN")),
        ), locals_=("Int",), params=("Int",))
        self.assertTrue(verify_cfg(program))


    def test_branch_join_intersects_initialized_locals(self):
        # Both predecessors initialize slot 0: the join may load it.
        program = fn((
            BasicBlock(0, (Instruction("CONST_BOOL", True),), Instruction("BRANCH", (1, 2))),
            BasicBlock(1, (Instruction("CONST_INT", 11), Instruction("STORE_LOCAL", 0)), Instruction("JUMP", 3)),
            BasicBlock(2, (Instruction("CONST_INT", 22), Instruction("STORE_LOCAL", 0)), Instruction("JUMP", 3)),
            BasicBlock(3, (Instruction("LOAD_LOCAL", 0),), Instruction("RETURN")),
        ), locals_=("Int",))
        self.assertTrue(verify_cfg(program))

    def test_branch_join_rejects_one_predecessor_kill(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_INT", 1), Instruction("STORE_LOCAL", 0),
                           Instruction("CONST_BOOL", True)), Instruction("BRANCH", (1, 2))),
            BasicBlock(1, (), Instruction("JUMP", 3)),
            BasicBlock(2, (Instruction("KILL_LOCAL", 0),), Instruction("JUMP", 3)),
            BasicBlock(3, (Instruction("LOAD_LOCAL", 0),), Instruction("RETURN")),
        ), locals_=("Int",))
        with self.assertRaisesRegex(CFGValidationError, "uninitialized"):
            verify_cfg(program)

    def test_branch_join_store_reinitializes_after_join(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_INT", 1), Instruction("STORE_LOCAL", 0),
                           Instruction("CONST_BOOL", True)), Instruction("BRANCH", (1, 2))),
            BasicBlock(1, (), Instruction("JUMP", 3)),
            BasicBlock(2, (Instruction("KILL_LOCAL", 0),), Instruction("JUMP", 3)),
            BasicBlock(3, (Instruction("CONST_INT", 8), Instruction("STORE_LOCAL", 0),
                           Instruction("LOAD_LOCAL", 0)), Instruction("RETURN")),
        ), locals_=("Int",))
        self.assertTrue(verify_cfg(program))

    def test_nested_branch_join_definite_initialization(self):
        program = fn((
            BasicBlock(0, (Instruction("CONST_BOOL", True),), Instruction("BRANCH", (1, 5))),
            BasicBlock(1, (Instruction("CONST_BOOL", False),), Instruction("BRANCH", (2, 3))),
            BasicBlock(2, (Instruction("CONST_INT", 2), Instruction("STORE_LOCAL", 0)), Instruction("JUMP", 4)),
            BasicBlock(3, (Instruction("CONST_INT", 3), Instruction("STORE_LOCAL", 0)), Instruction("JUMP", 4)),
            BasicBlock(4, (), Instruction("JUMP", 6)),
            BasicBlock(5, (Instruction("CONST_INT", 6), Instruction("STORE_LOCAL", 0)), Instruction("JUMP", 6)),
            BasicBlock(6, (Instruction("LOAD_LOCAL", 0),), Instruction("RETURN")),
        ), locals_=("Int",))
        self.assertTrue(verify_cfg(program))

    def test_loop_back_edge_fixed_point_converges(self):
        program = fn((
            BasicBlock(0, (), Instruction("JUMP", 1)),
            BasicBlock(1, (Instruction("CONST_INT", 1), Instruction("STORE_LOCAL", 0),
                           Instruction("CONST_BOOL", True)), Instruction("BRANCH", (2, 3))),
            BasicBlock(2, (Instruction("KILL_LOCAL", 0), Instruction("CONST_INT", 9),
                           Instruction("STORE_LOCAL", 0)), Instruction("JUMP", 1)),
            BasicBlock(3, (Instruction("LOAD_LOCAL", 0),), Instruction("RETURN")),
        ), locals_=("Int",))
        self.assertTrue(verify_cfg(program))

    def test_loop_back_edge_cannot_hide_uninitialized_exit(self):
        program = fn((
            BasicBlock(0, (), Instruction("JUMP", 1)),
            BasicBlock(1, (Instruction("CONST_BOOL", True),), Instruction("BRANCH", (2, 3))),
            BasicBlock(2, (Instruction("CONST_INT", 9), Instruction("STORE_LOCAL", 0)), Instruction("JUMP", 1)),
            BasicBlock(3, (Instruction("LOAD_LOCAL", 0),), Instruction("RETURN")),
        ), locals_=("Int",))
        with self.assertRaisesRegex(CFGValidationError, "uninitialized"):
            verify_cfg(program)



if __name__ == "__main__":
    unittest.main()
