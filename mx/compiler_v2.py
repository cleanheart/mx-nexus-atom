"""Lower the checked ATOM v0.2 AST into versioned stack IR."""
from .ast_v2 import Binary, BoolLiteral, Call, IntLiteral, Let, Name, Return, Unary
from .ir_v2 import Instruction, IRFunction, IRProgram, validate_ir
from .typecheck_v2 import check_program
from .constant_folding_v2 import fold_string_constants


class CompileError(ValueError):
    pass


_BINOPS = {
    "+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD",
    "==": "EQ", "!=": "NE", "<": "LT", "<=": "LE", ">": "GT", ">=": "GE",
}


def compile_v2(program, entry=None):
    check_program(program)
    program = fold_string_constants(program)
    names = {fn.name for fn in program.functions}
    if entry is None:
        entry = program.functions[-1].name
    if entry not in names:
        raise CompileError(f"Unknown entry function {entry!r}")
    signatures = {fn.name: tuple(p.type_name.name for p in fn.parameters)
                  for fn in program.functions}
    compiled = []
    for fn in program.functions:
        slots = {p.name: i for i, p in enumerate(fn.parameters)}
        local_types = [p.type_name.name for p in fn.parameters]
        code = []

        def emit_expr(expr):
            if isinstance(expr, IntLiteral):
                code.append(Instruction("CONST_INT", expr.value))
            elif isinstance(expr, BoolLiteral):
                code.append(Instruction("CONST_BOOL", expr.value))
            elif isinstance(expr, Name):
                if expr.identifier not in slots:
                    raise CompileError(f"Unknown local {expr.identifier!r}")
                code.append(Instruction("LOAD_LOCAL", slots[expr.identifier]))
            elif isinstance(expr, Unary):
                emit_expr(expr.operand)
                code.append(Instruction("NEG" if expr.operator == "-" else "POS"))
            elif isinstance(expr, Binary):
                emit_expr(expr.left)
                emit_expr(expr.right)
                try:
                    code.append(Instruction(_BINOPS[expr.operator]))
                except KeyError as exc:
                    raise CompileError(f"Unsupported operator {expr.operator!r}") from exc
            elif isinstance(expr, Call):
                for arg in expr.arguments:
                    emit_expr(arg)
                if expr.function not in signatures:
                    raise CompileError(f"Unknown function {expr.function!r}")
                code.append(Instruction("CALL", (expr.function, len(expr.arguments))))
            else:
                raise CompileError(f"Unsupported expression {type(expr).__name__}")

        for statement in fn.body:
            if isinstance(statement, Let):
                if statement.name in slots:
                    raise CompileError(f"Duplicate local {statement.name!r}")
                emit_expr(statement.value)
                slot = len(local_types)
                slots[statement.name] = slot
                local_types.append(statement.type_name.name)
                code.append(Instruction("STORE_LOCAL", slot))
            elif isinstance(statement, Return):
                emit_expr(statement.value)
                code.append(Instruction("RETURN"))
            else:
                raise CompileError(f"Unsupported statement {type(statement).__name__}")
        compiled.append(IRFunction(
            fn.name, tuple(p.type_name.name for p in fn.parameters),
            fn.return_type.name, tuple(local_types), tuple(code)
        ))
    result = IRProgram(2, tuple(compiled), entry)
    validate_ir(result)
    return result
