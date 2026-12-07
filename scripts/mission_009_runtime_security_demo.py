"""Executable adversarial demonstrations for MX-ATOM Mission 009."""
import hashlib
from unittest.mock import patch

from mx.bytecode_v2 import compile_source_mxbc_v2, decode_mxbc_v2, MXBCV2Error
from mx.control_flow_v2 import BasicBlock, CFGFunction, CFGProgram, verify_cfg
from mx.ir_v2 import Instruction as I
from mx.opcodes_v2 import MAX_OPERAND_STACK_DEPTH
from mx.runtime_mxbc_v2 import run_mxbc_v2, MXBCV2RuntimeError
from mx.runtime_v2 import run_cfg_v2, RuntimeV2Error


def program(instructions, *, locals_=("Int",), params=(), entry_args=(), return_type="Int"):
    block = BasicBlock(0, tuple(instructions), I("RETURN"))
    value = CFGProgram(2, (
        CFGFunction("main", tuple(params), return_type, tuple(locals_), 0, (block,)),
    ), "main")
    return value, tuple(entry_args)


def run_forged(value, args=()):
    with patch("mx.runtime_mxbc_v2.decode_mxbc_v2", return_value=(value, ())):
        return run_mxbc_v2(b"mission-009-forged", args)


def expect_error(label, call, expected):
    try:
        call()
    except Exception as exc:
        if not isinstance(exc, expected):
            raise AssertionError(f"{label}: wrong exception {type(exc).__name__}: {exc}") from exc
        print(f"{label}: REJECTED — {type(exc).__name__}: {exc}")
        return str(exc)
    raise AssertionError(f"{label}: unexpectedly accepted")


def main():
    print("=== DEMO A — LOCAL ACCESS DEFENSE ===")
    p, a = program((I("LOAD_LOCAL", -1),), params=("Int",), entry_args=(8,))
    expect_error("Negative local index", lambda: run_forged(p, a), MXBCV2RuntimeError)
    p, a = program((I("LOAD_LOCAL", True),), params=("Int",), entry_args=(8,))
    expect_error("Boolean local index", lambda: run_forged(p, a), MXBCV2RuntimeError)
    p, a = program((I("LOAD_LOCAL", 0),), locals_=("Int",), params=("Bool",),
                   entry_args=(True,))
    expect_error("Actual Bool / declared Int", lambda: run_forged(p, a), MXBCV2RuntimeError)
    p, a = program((I("LOAD_LOCAL", 0),))
    expect_error("Uninitialized local", lambda: run_forged(p, a), MXBCV2RuntimeError)

    print("=== DEMO B — RUNTIME CONSISTENCY ===")
    p, a = program((I("LOAD_LOCAL", -1),), params=("Int",), entry_args=(8,))
    with patch("mx.control_flow_v2.verify_cfg"):
        cfg_message = expect_error("CFG Runtime", lambda: run_cfg_v2(p, a), RuntimeV2Error)
    mxbc_message = expect_error("MXBC Runtime", lambda: run_forged(p, a), MXBCV2RuntimeError)
    assert cfg_message == mxbc_message == "Invalid local slot"
    print("Contract comparison: MATCH — Invalid local slot")

    print("=== DEMO C — FORGED BYTECODE ===")
    valid = compile_source_mxbc_v2("fn main() -> Int { return 7 }")
    wrong_version = bytearray(valid)
    wrong_version[4] = 1
    expect_error("Unsupported version", lambda: decode_mxbc_v2(bytes(wrong_version)), MXBCV2Error)
    damaged = bytearray(valid)
    integrity_start = len(damaged) - 44
    damaged[32] ^= 1
    expect_error("Integrity check failure", lambda: decode_mxbc_v2(bytes(damaged)), MXBCV2Error)
    expect_error("Runtime refuses damaged artifact",
                 lambda: run_mxbc_v2(bytes(damaged)), MXBCV2Error)

    print("=== DEMO D — CALL AND RETURN SAFETY ===")
    callee = CFGFunction("callee", ("Int",), "Int", ("Int",), 0, (
        BasicBlock(0, (I("LOAD_LOCAL", 0),), I("RETURN")),
    ))
    main_fn = CFGFunction("main", (), "Int", (), 0, (
        BasicBlock(0, (I("CALL", ("callee", 0)),), I("RETURN")),
    ))
    p = CFGProgram(2, (main_fn, callee), "main")
    expect_error("Wrong call argument count", lambda: run_forged(p), MXBCV2RuntimeError)
    main_fn = CFGFunction("main", (), "Int", (), 0, (
        BasicBlock(0, (I("CONST_BOOL", True), I("CALL", ("callee", 1))), I("RETURN")),
    ))
    p = CFGProgram(2, (main_fn, callee), "main")
    expect_error("Wrong call argument type", lambda: run_forged(p), MXBCV2RuntimeError)
    p, a = program((I("CONST_BOOL", True),), return_type="Int")
    expect_error("Wrong return type", lambda: run_forged(p, a), MXBCV2RuntimeError)

    print("=== DEMO E — STACK AND CFG SAFETY ===")
    depth = MAX_OPERAND_STACK_DEPTH
    p, a = program(
        tuple(I("CONST_INT", 1) for _ in range(depth)) +
        tuple(I("STORE_LOCAL", n) for n in range(depth - 1)),
        locals_=("Int",) * (depth - 1)
    )
    result = run_forged(p, a)
    print(f"Stack depth {depth}: ACCEPTED — result={result['value']}")
    p, a = program(tuple(I("CONST_INT", 1) for _ in range(depth + 1)))
    expect_error("Stack depth 1025", lambda: run_forged(p, a), MXBCV2RuntimeError)

    missing = CFGProgram(2, (CFGFunction("main", (), "Int", (), 0, (
        BasicBlock(0, (I("CONST_BOOL", True),), I("BRANCH", (1, 99))),
        BasicBlock(1, (I("CONST_INT", 1),), I("RETURN")),
    )),), "main")
    expect_error("Invalid branch target", lambda: verify_cfg(missing), ValueError)
    join = CFGProgram(2, (CFGFunction("main", (), "Int", (), 0, (
        BasicBlock(0, (I("CONST_BOOL", True),), I("BRANCH", (1, 2))),
        BasicBlock(1, (I("CONST_INT", 1),), I("JUMP", 3)),
        BasicBlock(2, (), I("JUMP", 3)),
        BasicBlock(3, (), I("RETURN")),
    )),), "main")
    expect_error("Stack join mismatch", lambda: verify_cfg(join), ValueError)
    print("All five Mission 009 demonstrations completed.")


if __name__ == "__main__":
    main()
