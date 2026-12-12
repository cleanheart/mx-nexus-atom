"""Lower structured ATOM v0.2 control flow into verified CFG IR.

While loops lower to BRANCH/JUMP back-edges; the existing CFG fixed-point
verifier and VM instruction budget provide cyclic-flow safety.
This is an additive path. The legacy linear IR and MXBC v1 compiler remain unchanged.
"""
from dataclasses import dataclass

from .ast_v2 import Assign, Binary, BoolLiteral, Call, IntLiteral, Let, Name, Return, Unary, IfStatement, WhileStatement, ForStatement
from .control_flow_v2 import BasicBlock, CFGFunction, CFGProgram, verify_cfg
from .ir_v2 import Instruction
from .typecheck_v2 import check_program
from .constant_folding_v2 import fold_string_constants


class CFGCompileError(ValueError):
    pass


@dataclass(frozen=True)
class VerifiedIR:
    """A CFG program that has passed the structural and typed-state verifier."""
    program: CFGProgram


_BINOPS = {
    "+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD",
    "==": "EQ", "!=": "NE", "<": "LT", "<=": "LE", ">": "GT", ">=": "GE",
}


class _FunctionLowerer:
    def __init__(self, fn, signatures):
        self.fn = fn
        self.signatures = signatures
        self.blocks = []
        self.local_types = [p.type_name.name for p in fn.parameters]
        self.parameter_scope = {p.name: i for i, p in enumerate(fn.parameters)}

    def new_block(self):
        block_id = len(self.blocks)
        self.blocks.append({"instructions": [], "terminator": None})
        return block_id

    def emit(self, block_id, opcode, operand=None):
        if block_id is None or self.blocks[block_id]["terminator"] is not None:
            raise CFGCompileError("Cannot emit into a terminated block")
        self.blocks[block_id]["instructions"].append(Instruction(opcode, operand))

    def terminate(self, block_id, opcode, operand=None):
        if block_id is None or self.blocks[block_id]["terminator"] is not None:
            raise CFGCompileError("Block already terminated")
        self.blocks[block_id]["terminator"] = Instruction(opcode, operand)

    def expression(self, expr, block_id, scopes):
        if isinstance(expr, IntLiteral):
            self.emit(block_id, "CONST_INT", expr.value)
        elif isinstance(expr, BoolLiteral):
            self.emit(block_id, "CONST_BOOL", expr.value)
        elif isinstance(expr, Name):
            slot = None
            for scope in reversed(scopes):
                if expr.identifier in scope:
                    slot = scope[expr.identifier]
                    break
            if slot is None:
                raise CFGCompileError(f"Unknown local {expr.identifier!r}")
            self.emit(block_id, "LOAD_LOCAL", slot)
        elif isinstance(expr, Unary):
            self.expression(expr.operand, block_id, scopes)
            self.emit(block_id, "NEG" if expr.operator == "-" else "POS")
        elif isinstance(expr, Binary):
            self.expression(expr.left, block_id, scopes)
            self.expression(expr.right, block_id, scopes)
            try:
                self.emit(block_id, _BINOPS[expr.operator])
            except KeyError as exc:
                raise CFGCompileError(f"Unsupported operator {expr.operator!r}") from exc
        elif isinstance(expr, Call):
            for arg in expr.arguments:
                self.expression(arg, block_id, scopes)
            if expr.function not in self.signatures:
                raise CFGCompileError(f"Unknown function {expr.function!r}")
            self.emit(block_id, "CALL", (expr.function, len(expr.arguments)))
        else:
            raise CFGCompileError(f"Unsupported expression {type(expr).__name__}")

    def lower_block(self, statements, current, scopes):
        local_scope = {}
        local_slots = []
        nested_scopes = scopes + [local_scope]
        for statement in statements:
            if current is None:
                raise CFGCompileError("Unreachable statement reached lowering")
            if isinstance(statement, Let):
                self.expression(statement.value, current, nested_scopes)
                slot = len(self.local_types)
                self.local_types.append(statement.type_name.name)
                local_scope[statement.name] = slot
                local_slots.append(slot)
                self.emit(current, "STORE_LOCAL", slot)
            elif isinstance(statement, Assign):
                slot = None
                for scope in reversed(nested_scopes):
                    if statement.name in scope:
                        slot = scope[statement.name]
                        break
                if slot is None:
                    raise CFGCompileError(f"Unknown local {statement.name!r}")
                self.expression(statement.value, current, nested_scopes)
                self.emit(current, "STORE_LOCAL", slot)
            elif isinstance(statement, Return):
                self.expression(statement.value, current, nested_scopes)
                self.terminate(current, "RETURN")
                current = None
            elif isinstance(statement, ForStatement):
                # A counted loop routes each normally completed body path through
                # its update block before returning to the condition block.
                loop_scope = {}
                loop_scopes = nested_scopes + [loop_scope]
                initializer = statement.initializer
                loop_slots = []
                if isinstance(initializer, Let):
                    self.expression(initializer.value, current, nested_scopes)
                    slot = len(self.local_types)
                    self.local_types.append(initializer.type_name.name)
                    loop_scope[initializer.name] = slot
                    loop_slots.append(slot)
                    self.emit(current, "STORE_LOCAL", slot)
                elif isinstance(initializer, Assign):
                    slot = None
                    for scope in reversed(nested_scopes):
                        if initializer.name in scope:
                            slot = scope[initializer.name]
                            break
                    if slot is None:
                        raise CFGCompileError(f"Unknown local {initializer.name!r}")
                    self.expression(initializer.value, current, nested_scopes)
                    self.emit(current, "STORE_LOCAL", slot)
                else:
                    raise CFGCompileError("Unsupported for initializer")

                condition_id = self.new_block()
                body_id = self.new_block()
                self.terminate(current, "JUMP", condition_id)
                self.expression(statement.condition, condition_id, loop_scopes)
                body_exit = self.lower_block(statement.body.statements, body_id, loop_scopes)
                if body_exit is not None:
                    update_id = self.new_block()
                    self.terminate(body_exit, "JUMP", update_id)
                    update = statement.update
                    slot = None
                    for scope in reversed(loop_scopes):
                        if update.name in scope:
                            slot = scope[update.name]
                            break
                    if slot is None:
                        raise CFGCompileError(f"Unknown local {update.name!r}")
                    self.expression(update.value, update_id, loop_scopes)
                    self.emit(update_id, "STORE_LOCAL", slot)
                    self.terminate(update_id, "JUMP", condition_id)
                exit_id = self.new_block()
                self.terminate(condition_id, "BRANCH", (body_id, exit_id))
                for slot in reversed(loop_slots):
                    self.emit(exit_id, "KILL_LOCAL", slot)
                current = exit_id
            elif isinstance(statement, WhileStatement):
                # A loop is a CFG cycle: current -> condition -> body/exit,
                # with every non-returning body path jumping back to condition.
                condition_id = self.new_block()
                body_id = self.new_block()
                exit_id = self.new_block()
                self.terminate(current, "JUMP", condition_id)
                self.expression(statement.condition, condition_id, nested_scopes)
                self.terminate(condition_id, "BRANCH", (body_id, exit_id))
                body_exit = self.lower_block(statement.body.statements, body_id, nested_scopes)
                if body_exit is not None:
                    self.terminate(body_exit, "JUMP", condition_id)
                current = exit_id
            elif isinstance(statement, IfStatement):
                self.expression(statement.condition, current, nested_scopes)
                # Allocate the complete then-region before the else-region.
                # This makes block IDs follow the normative source traversal order.
                then_id = self.new_block()
                then_exit = self.lower_block(statement.then_block.statements, then_id, nested_scopes)
                else_id = self.new_block()
                self.terminate(current, "BRANCH", (then_id, else_id))
                else_exit = self.lower_block(statement.else_block.statements, else_id, nested_scopes)
                if then_exit is None and else_exit is None:
                    current = None
                else:
                    merge_id = self.new_block()
                    if then_exit is not None:
                        self.terminate(then_exit, "JUMP", merge_id)
                    if else_exit is not None:
                        self.terminate(else_exit, "JUMP", merge_id)
                    current = merge_id
            else:
                raise CFGCompileError(f"Unsupported statement {type(statement).__name__}")
        # Lexical locals cease to exist at block exit. KILL_LOCAL is a verifier-only
        # lifetime marker; it is removed before a future executable bytecode encoding.
        if current is not None:
            for slot in reversed(local_slots):
                self.emit(current, "KILL_LOCAL", slot)
        return current

    def lower(self):
        entry = self.new_block()
        final = self.lower_block(self.fn.body, entry, [self.parameter_scope])
        if final is not None:
            raise CFGCompileError("Function has a reachable path without return")
        blocks = []
        for block_id, data in enumerate(self.blocks):
            if data["terminator"] is None:
                raise CFGCompileError(f"Block {block_id} has no terminator")
            blocks.append(BasicBlock(block_id, tuple(data["instructions"]), data["terminator"]))
        return CFGFunction(
            self.fn.name,
            tuple(p.type_name.name for p in self.fn.parameters),
            self.fn.return_type.name,
            tuple(self.local_types),
            entry,
            tuple(blocks),
        )


def compile_cfg_v2(program, entry=None):
    """Compile source AST to CFG and reject it unless the CFG verifier accepts it."""
    check_program(program)
    program = fold_string_constants(program)
    names = {fn.name for fn in program.functions}
    if entry is None:
        entry = program.functions[-1].name
    if entry not in names:
        raise CFGCompileError(f"Unknown entry function {entry!r}")
    signatures = {fn.name: (tuple(p.type_name.name for p in fn.parameters), fn.return_type.name)
                  for fn in program.functions}
    functions = tuple(_FunctionLowerer(fn, signatures).lower() for fn in program.functions)
    result = CFGProgram(2, functions, entry)
    verify_cfg(result)
    return result


def compile_verified_ir_v2(program, entry=None):
    """Return an explicitly marked IR value only after successful CFG verification."""
    return VerifiedIR(compile_cfg_v2(program, entry=entry))
