import unittest
from unittest.mock import patch

from mx.ir_v2 import (
    Instruction, IRFunction, IRProgram, IRValidationError,
    MAX_STACK_DEPTH, validate_ir,
)
from mx.runtime_v2 import run_ir_v2, RuntimeV2Error


def I(op, operand=None):
    return Instruction(op, operand)


def fn(name="main", params=(), ret="Int", locals_=(), ins=()):
    return IRFunction(name, tuple(params), ret, tuple(locals_), tuple(ins))


def prog(*functions, entry="main"):
    return IRProgram(2, tuple(functions), entry)


class IRTypeSafetyTests(unittest.TestCase):
    def assert_rejected(self, program):
        with self.assertRaises(IRValidationError):
            validate_ir(program)
        with self.assertRaises(IRValidationError):
            run_ir_v2(program)

    def test_accept_valid_int_return(self):
        p = prog(fn(ins=(I("CONST_INT", 42), I("RETURN"))))
        validate_ir(p)
        self.assertEqual(run_ir_v2(p)["value"], 42)

    def test_reject_int_local_store_bool(self):
        self.assert_rejected(prog(fn(locals_=("Int",), ins=(
            I("CONST_BOOL", True), I("STORE_LOCAL", 0),
            I("CONST_INT", 0), I("RETURN"),
        ))))

    def test_reject_bool_local_store_int(self):
        self.assert_rejected(prog(fn(ret="Bool", locals_=("Bool",), ins=(
            I("CONST_INT", 9), I("STORE_LOCAL", 0),
            I("CONST_BOOL", True), I("RETURN"),
        ))))

    def test_reject_uninitialized_local_read(self):
        self.assert_rejected(prog(fn(locals_=("Int",), ins=(
            I("LOAD_LOCAL", 0), I("RETURN"),
        ))))

    def test_accept_initialized_local_read(self):
        p = prog(fn(locals_=("Int",), ins=(
            I("CONST_INT", 12), I("STORE_LOCAL", 0),
            I("LOAD_LOCAL", 0), I("RETURN"),
        )))
        self.assertEqual(run_ir_v2(p)["value"], 12)

    def test_reject_return_type_mismatch(self):
        self.assert_rejected(prog(fn(ins=(I("CONST_BOOL", True), I("RETURN")))))

    def test_reject_operand_type_mismatch(self):
        self.assert_rejected(prog(fn(ins=(
            I("CONST_BOOL", True), I("CONST_INT", 1),
            I("ADD"), I("RETURN"),
        ))))

    def test_reject_call_argument_type_mismatch(self):
        callee = fn("callee", ("Bool",), "Bool", ("Bool",), (
            I("LOAD_LOCAL", 0), I("RETURN"),
        ))
        main = fn(ins=(I("CONST_INT", 1), I("CALL", ("callee", 1)), I("RETURN")))
        self.assert_rejected(prog(main, callee))

    def test_reject_wrong_call_arity(self):
        callee = fn("callee", ("Int",), "Int", ("Int",), (
            I("LOAD_LOCAL", 0), I("RETURN"),
        ))
        main = fn(ins=(I("CONST_INT", 1), I("CALL", ("callee", 0)), I("RETURN")))
        self.assert_rejected(prog(main, callee))

    def test_reject_invalid_local_slot(self):
        self.assert_rejected(prog(fn(locals_=("Int",), ins=(
            I("LOAD_LOCAL", 1), I("RETURN"),
        ))))

    def test_reject_stack_underflow(self):
        self.assert_rejected(prog(fn(ins=(I("ADD"), I("RETURN")))))

    def test_reject_excessive_stack_depth(self):
        ins = tuple([I("CONST_INT", n) for n in range(MAX_STACK_DEPTH + 1)]
                    + [I("RETURN")])
        self.assert_rejected(prog(fn(ins=ins)))

    def test_reject_parameter_local_type_mismatch(self):
        self.assert_rejected(prog(fn(
            params=("Bool",), ret="Bool", locals_=("Int",),
            ins=(I("LOAD_LOCAL", 0), I("RETURN")),
        )))

    def test_reject_extra_stack_value_at_return(self):
        self.assert_rejected(prog(fn(ins=(
            I("CONST_INT", 1), I("CONST_INT", 2), I("RETURN"),
        ))))

    def test_reject_incompatible_repeated_local_stores(self):
        self.assert_rejected(prog(fn(locals_=("Int",), ins=(
            I("CONST_BOOL", True), I("STORE_LOCAL", 0),
            I("CONST_INT", 7), I("STORE_LOCAL", 0),
            I("LOAD_LOCAL", 0), I("RETURN"),
        ))))

    def test_reject_nested_call_argument_type_mismatch(self):
        inner = fn("inner", ("Int",), "Int", ("Int",), (
            I("LOAD_LOCAL", 0), I("RETURN"),
        ))
        middle = fn("middle", (), "Int", (), (
            I("CONST_BOOL", True), I("CALL", ("inner", 1)), I("RETURN"),
        ))
        main = fn(ins=(I("CALL", ("middle", 0)), I("RETURN")))
        self.assert_rejected(prog(main, middle, inner))

    def test_reject_implicit_int_bool_conversion(self):
        self.assert_rejected(prog(fn(ins=(
            I("CONST_BOOL", True), I("CONST_INT", 1),
            I("ADD"), I("RETURN"),
        ))))

    def test_reject_malformed_instruction_record(self):
        self.assert_rejected(prog(fn(ins=(None,))))

    def test_stack_depth_boundary(self):
        for depth in (MAX_STACK_DEPTH - 1, MAX_STACK_DEPTH):
            with self.subTest(depth=depth):
                ins = ([I("CONST_INT", 1)] * depth
                       + [I("ADD")] * (depth - 1)
                       + [I("RETURN")])
                p = prog(fn(ins=tuple(ins)))
                validate_ir(p)
                self.assertEqual(run_ir_v2(p)["value"], depth)

        over = ([I("CONST_INT", 1)] * (MAX_STACK_DEPTH + 1)
                + [I("ADD")] * MAX_STACK_DEPTH
                + [I("RETURN")])
        self.assert_rejected(prog(fn(ins=tuple(over))))

    def test_bool_equality_and_inequality_semantics(self):
        cases = (
            (True, True, "EQ", True),
            (False, False, "EQ", True),
            (True, False, "EQ", False),
            (False, True, "EQ", False),
            (True, False, "NE", True),
            (False, False, "NE", False),
        )
        for left, right, opcode, expected in cases:
            with self.subTest(left=left, right=right, opcode=opcode):
                p = prog(fn(ret="Bool", ins=(
                    I("CONST_BOOL", left), I("CONST_BOOL", right),
                    I(opcode), I("RETURN"),
                )))
                validate_ir(p)
                self.assertIs(run_ir_v2(p)["value"], expected)

    def test_reject_mixed_int_bool_equality(self):
        for opcode in ("EQ", "NE"):
            with self.subTest(opcode=opcode):
                self.assert_rejected(prog(fn(ret="Bool", ins=(
                    I("CONST_INT", 1), I("CONST_BOOL", True),
                    I(opcode), I("RETURN"),
                ))))

    def test_runtime_defensively_enforces_stack_depth(self):
        p = prog(fn(ins=tuple(
            [I("CONST_INT", 1)] * (MAX_STACK_DEPTH + 1) + [I("RETURN")]
        )))
        with patch("mx.runtime_v2.validate_ir"):
            with self.assertRaisesRegex(RuntimeV2Error, "Maximum operand stack depth"):
                run_ir_v2(p)

    def test_reject_invalid_function_signature(self):
        self.assert_rejected(prog(fn(
            name="", params=("Float",), ret="Void", locals_=("Float",),
            ins=(I("CONST_INT", 1), I("RETURN")),
        ), entry=""))

    def test_runtime_defensively_rechecks_store_local_type(self):
        p = prog(fn(locals_=("Int",), ins=(
            I("CONST_BOOL", True), I("STORE_LOCAL", 0),
            I("CONST_INT", 0), I("RETURN"),
        )))
        with patch("mx.runtime_v2.validate_ir"):
            with self.assertRaisesRegex(RuntimeV2Error, "Stored value has wrong local type"):
                run_ir_v2(p)

    def test_runtime_defensively_rechecks_load_local_type(self):
        p = prog(fn(params=("Int",), ret="Int", locals_=("Bool",), ins=(
            I("LOAD_LOCAL", 0), I("RETURN"),
        )))
        with patch("mx.runtime_v2.validate_ir"):
            with self.assertRaisesRegex(RuntimeV2Error, "Local value has wrong declared type"):
                run_ir_v2(p, [7])

    def test_runtime_defensively_rechecks_call_argument_type(self):
        callee = fn("callee", ("Int",), "Int", ("Int",), (
            I("LOAD_LOCAL", 0), I("RETURN"),
        ))
        main = fn(ins=(I("CONST_BOOL", True), I("CALL", ("callee", 1)), I("RETURN")))
        with patch("mx.runtime_v2.validate_ir"):
            with self.assertRaisesRegex(RuntimeV2Error, "Argument 0 of 'callee' has wrong type"):
                run_ir_v2(prog(main, callee))

    def test_runtime_defensively_rechecks_return_type(self):
        p = prog(fn(ins=(I("CONST_BOOL", True), I("RETURN"))))
        with patch("mx.runtime_v2.validate_ir"):
            with self.assertRaisesRegex(RuntimeV2Error, "Return value has wrong type"):
                run_ir_v2(p)



    def test_accept_kill_initialized_local_and_continue(self):
        p = prog(fn(locals_=("Int",), ins=(
            I("CONST_INT", 5), I("STORE_LOCAL", 0), I("KILL_LOCAL", 0),
            I("CONST_INT", 9), I("RETURN"),
        )))
        validate_ir(p)
        self.assertEqual(run_ir_v2(p)["value"], 9)

    def test_reject_kill_uninitialized_local(self):
        self.assert_rejected(prog(fn(locals_=("Int",), ins=(
            I("KILL_LOCAL", 0), I("CONST_INT", 1), I("RETURN"),
        ))))

    def test_reject_read_after_kill(self):
        self.assert_rejected(prog(fn(locals_=("Int",), ins=(
            I("CONST_INT", 5), I("STORE_LOCAL", 0), I("KILL_LOCAL", 0),
            I("LOAD_LOCAL", 0), I("RETURN"),
        ))))

    def test_runtime_defensively_checks_all_local_indices(self):
        cases = (
            (I("LOAD_LOCAL", -1),),
            (I("LOAD_LOCAL", 1),),
            (I("LOAD_LOCAL", True),),
            (I("LOAD_LOCAL", "0"),),
            (I("CONST_INT", 1), I("STORE_LOCAL", -1)),
        )
        for instructions in cases:
            p = prog(fn(params=("Int",), locals_=("Int",), ins=tuple(instructions) + (
                I("CONST_INT", 0), I("RETURN"),
            )))
            with self.subTest(instructions=instructions):
                with patch("mx.runtime_v2.validate_ir"):
                    with self.assertRaisesRegex(RuntimeV2Error, "Invalid local slot"):
                        run_ir_v2(p, [4])


if __name__ == "__main__":
    unittest.main()
