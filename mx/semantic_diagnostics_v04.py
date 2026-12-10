"""Recoverable semantic diagnostics for the ATOM v0.4 typed AST subset.

This pass is diagnostic-only: it accumulates independent statement/expression
errors and never produces compiler IR. Compilation must stop when it returns
one or more error diagnostics.
"""
from __future__ import annotations

import re

from .ast_v2 import (
    Assign, Binary, BoolLiteral, Call, ForStatement, IfStatement, IntLiteral,
    Let, Name, Return, StringLiteral, Unary, WhileStatement,
)
from .diagnostics_v04 import DiagnosticBagV04


def collect_semantic_diagnostics_v04(program, source_map, diagnostic_bag=None):
    bag = diagnostic_bag or DiagnosticBagV04()
    signatures = {}
    source_lines = source_map.original.splitlines()

    def emit(code, category, message, span=None, symbol=None, cascade=False):
        location = None
        if span is not None:
            try:
                location = source_map.map_utf8_span(span.start_offset, span.end_offset)
            except (ValueError, AttributeError):
                location = None
        bag.add(code, category, message, location=location,
                symbol=symbol, cascade=cascade, phase="semantic")

    for fn in program.functions:
        if fn.name in signatures:
            emit("V04-FN-DUP-001", "duplicate", f"Duplicate function {fn.name!r}", fn.span)
        else:
            signatures[fn.name] = (
                tuple(param.type_name.name for param in fn.parameters),
                fn.return_type.name,
            )

    def clone_scopes(scopes):
        return [{name: (value.copy() if isinstance(value, dict) else value)
                 for name, value in scope.items()} for scope in scopes]

    def binding(scopes, name):
        return next((scope[name] for scope in reversed(scopes) if name in scope), None)

    def constant_value(expr, scopes):
        if isinstance(expr, IntLiteral):
            return expr.value
        if isinstance(expr, BoolLiteral):
            return expr.value
        if isinstance(expr, Name):
            found = binding(scopes, expr.identifier)
            return found.get("constant_value") if found else None
        if isinstance(expr, Unary):
            value = constant_value(expr.operand, scopes)
            if isinstance(value, int) and expr.operator == "-":
                return -value
            return None
        if isinstance(expr, Binary):
            left = constant_value(expr.left, scopes)
            right = constant_value(expr.right, scopes)
            if left is None or right is None:
                return None
            try:
                if expr.operator == "+": return left + right
                if expr.operator == "-": return left - right
                if expr.operator == "*": return left * right
                if expr.operator == "/" and right != 0: return left // right
                if expr.operator == "%" and right != 0: return left % right
                if expr.operator == "==": return left == right
                if expr.operator == "!=": return left != right
                if expr.operator == "<": return left < right
                if expr.operator == "<=": return left <= right
                if expr.operator == ">": return left > right
                if expr.operator == ">=": return left >= right
            except (TypeError, ZeroDivisionError):
                return None
        return None

    def infer(expr, scopes, function_name):
        if isinstance(expr, IntLiteral):
            return "Int"
        if isinstance(expr, BoolLiteral):
            return "Bool"
        if isinstance(expr, StringLiteral):
            return "String"
        if isinstance(expr, Name):
            found = binding(scopes, expr.identifier)
            if found is None:
                emit("V04-NAME-001", "name",
                     f"Undefined variable {expr.identifier!r}", expr.span,
                     symbol=expr.identifier, cascade=True)
                return None
            if found.get("invalid"):
                return None
            if not found["initialized"]:
                found["reported_uninitialized"] = True
                emit("V04-FLOW-UNINITIALIZED-001", "control-flow",
                     f"Variable {expr.identifier!r} may be uninitialized", expr.span)
                return None
            return found["type"]
        if isinstance(expr, Unary):
            actual = infer(expr.operand, scopes, function_name)
            if actual is not None and actual != "Int":
                emit("V04-TYPE-UNARY-001", "type", "Unary arithmetic requires Int", expr.span)
                return None
            return "Int" if actual == "Int" else None
        if isinstance(expr, Binary):
            left = infer(expr.left, scopes, function_name)
            right = infer(expr.right, scopes, function_name)
            if left is None or right is None:
                return None
            if expr.operator in ("==", "!="):
                if left != right:
                    emit("V04-TYPE-EQUALITY-001", "type",
                         "Equality operands must have the same type", expr.span)
                    return None
                return "Bool"
            if expr.operator in ("<", "<=", ">", ">="):
                if left != "Int" or right != "Int":
                    emit("V04-TYPE-ORDER-001", "type",
                         "Ordering requires Int operands", expr.span)
                    return None
                return "Bool"
            if expr.operator == "+" and left == right == "String":
                return "String"
            if expr.operator in ("+", "-", "*", "/", "%"):
                if left != "Int" or right != "Int":
                    emit("V04-TYPE-ARITH-001", "type",
                         "Arithmetic requires Int operands", expr.span)
                    return None
                return "Int"
            emit("V04-EXPR-UNSUPPORTED-001", "unsupported",
                 f"Unsupported binary operator {expr.operator!r}", expr.span)
            return None
        if isinstance(expr, Call):
            actual = tuple(infer(arg, scopes, function_name) for arg in expr.arguments)
            signature = signatures.get(expr.function)
            if signature is None:
                emit("V04-CALL-UNDEFINED-001", "name",
                     f"Undefined function {expr.function!r}", expr.span)
                return None
            expected, result = signature
            if len(actual) != len(expected):
                emit("V04-CALL-ARITY-001", "type",
                     f"Function {expr.function!r} expects {len(expected)} arguments, got {len(actual)}",
                     expr.span)
                return None
            if any(item is None for item in actual):
                return None
            if actual != expected:
                emit("V04-CALL-TYPE-001", "type",
                     f"Function {expr.function!r} argument types do not match", expr.span)
                return None
            return result
        emit("V04-EXPR-UNSUPPORTED-002", "unsupported",
             f"Unsupported expression {type(expr).__name__}", getattr(expr, "span", None))
        return None

    def is_const(span):
        if span is None:
            return False
        try:
            line = source_map.map_utf8_span(span.start_offset, span.end_offset).line
        except (ValueError, AttributeError):
            return False
        if not 1 <= line <= len(source_lines):
            return False
        return bool(re.match(r"^\s*(?:const|ধ্রুব|ثابت)\s+", source_lines[line - 1]))

    def walk(statements, parent_scopes, fn_name, return_type):
        local = {}
        scopes = parent_scopes + [local]
        terminated = False
        for node in statements:
            if terminated:
                emit("V04-FLOW-UNREACHABLE-001", "control-flow",
                     "Statement is unreachable after a guaranteed return", node.span)
            returns = False
            if isinstance(node, Let):
                if node.name in local:
                    emit("V04-SCOPE-DUPLICATE-001", "scope",
                         f"Variable {node.name!r} already declared in this scope", node.span)
                    actual = infer(node.value, scopes, fn_name)
                    continue
                declared = node.type_name.name
                if node.value is None:
                    local[node.name] = {
                        "type": declared, "mutable": not is_const(node.span),
                        "initialized": False, "reported_uninitialized": False,
                        "span": node.span,
                    }
                    continue
                actual = infer(node.value, scopes, fn_name)
                if actual is None:
                    local[node.name] = {"type": None, "mutable": False,
                                        "initialized": False, "invalid": True}
                elif actual != declared:
                    emit("V04-TYPE-DECLARATION-001", "type",
                         f"Variable {node.name!r}: expected {declared}, got {actual}", node.span)
                    local[node.name] = {"type": declared, "mutable": False,
                                        "initialized": False, "invalid": True}
                else:
                    local[node.name] = {
                        "type": declared, "mutable": not is_const(node.span),
                        "initialized": True,
                        "constant_value": constant_value(node.value, scopes),
                    }
            elif isinstance(node, Assign):
                target = binding(scopes, node.name)
                actual = infer(node.value, scopes, fn_name)
                if target is None:
                    emit("V04-NAME-ASSIGN-001", "name",
                         f"Undefined assignment target {node.name!r}", node.span,
                         symbol=node.name, cascade=True)
                elif target.get("invalid"):
                    pass
                elif not target["mutable"]:
                    emit("V04-MUTABILITY-001", "immutability",
                         f"Cannot assign to immutable constant {node.name!r}", node.span)
                elif actual is not None and actual != target["type"]:
                    emit("V04-TYPE-ASSIGN-001", "type",
                         f"Assignment to {node.name!r}: expected {target['type']}, got {actual}",
                         node.span)
                    target["invalid"] = True
                elif actual is not None:
                    target["initialized"] = True
                    value = constant_value(node.value, scopes)
                    if value is None:
                        target.pop("constant_value", None)
                    else:
                        target["constant_value"] = value
            elif isinstance(node, Return):
                actual = infer(node.value, scopes, fn_name)
                if actual is not None and actual != return_type:
                    emit("V04-TYPE-RETURN-001", "type",
                         f"Return: expected {return_type}, got {actual}", node.span)
                returns = True
            elif isinstance(node, IfStatement):
                condition = infer(node.condition, scopes, fn_name)
                if condition is not None and condition != "Bool":
                    emit("V04-TYPE-CONDITION-001", "type",
                         "if condition must be Bool", node.condition.span)
                then_scopes = clone_scopes(scopes)
                else_scopes = clone_scopes(scopes)
                then_returns = walk(node.then_block.statements, then_scopes, fn_name, return_type)
                else_returns = walk(node.else_block.statements, else_scopes, fn_name, return_type)
                # Merge only paths that can reach the statement after the
                # branch. A branch that definitely returns is not a predecessor
                # of the join and must not weaken definite-assignment facts.
                for base, then_state, else_state in zip(scopes, then_scopes, else_scopes):
                    for name, binding_state in base.items():
                        left = then_state.get(name, binding_state)
                        right = else_state.get(name, binding_state)
                        if then_returns and not else_returns:
                            reachable_states = (right,)
                        elif else_returns and not then_returns:
                            reachable_states = (left,)
                        elif then_returns and else_returns:
                            reachable_states = ()
                        else:
                            reachable_states = (left, right)
                        if reachable_states:
                            binding_state["initialized"] = all(
                                state.get("initialized", False)
                                for state in reachable_states
                            )
                            if any(state.get("invalid") for state in reachable_states):
                                binding_state["invalid"] = True
                        if then_returns and else_returns:
                            # No path reaches the join; return completeness is
                            # handled by the enclosing walk's termination flag.
                            binding_state["initialized"] = True
                returns = then_returns and else_returns
            elif isinstance(node, WhileStatement):
                condition = infer(node.condition, scopes, fn_name)
                if condition is not None and condition != "Bool":
                    emit("V04-TYPE-CONDITION-002", "type",
                         "while condition must be Bool", node.condition.span)
                body_returns = walk(node.body.statements, clone_scopes(scopes),
                                    fn_name, return_type)
                if constant_value(node.condition, scopes) is True and body_returns:
                    returns = True
            elif isinstance(node, ForStatement):
                loop_scope = {}
                loop_scopes = scopes + [loop_scope]
                initializer = node.initializer
                if isinstance(initializer, Let):
                    actual = infer(initializer.value, scopes, fn_name)
                    declared = initializer.type_name.name
                    if actual is None:
                        loop_scope[initializer.name] = {
                            "type": None, "mutable": False,
                            "initialized": False, "invalid": True,
                        }
                    elif actual != declared:
                        emit("V04-TYPE-FOR-INIT-001", "type",
                             f"For initializer: expected {declared}, got {actual}", initializer.span)
                        loop_scope[initializer.name] = {
                            "type": declared, "mutable": False,
                            "initialized": False, "invalid": True,
                        }
                    else:
                        loop_scope[initializer.name] = {
                            "type": declared, "mutable": not is_const(initializer.span),
                            "initialized": True,
                            "constant_value": constant_value(initializer.value, scopes),
                        }
                elif isinstance(initializer, Assign):
                    target = binding(scopes, initializer.name)
                    actual = infer(initializer.value, scopes, fn_name)
                    if target is None:
                        emit("V04-NAME-FOR-INIT-001", "name",
                             f"Undefined For initializer target {initializer.name!r}", initializer.span)
                    elif not target["mutable"]:
                        emit("V04-MUTABILITY-FOR-INIT-001", "immutability",
                             f"Cannot assign to immutable constant {initializer.name!r}", initializer.span)
                    elif actual is not None and actual != target["type"]:
                        emit("V04-TYPE-FOR-INIT-002", "type",
                             "For initializer assignment type mismatch", initializer.span)
                    elif actual is not None:
                        target["initialized"] = True
                        value = constant_value(initializer.value, scopes)
                        if value is None:
                            target.pop("constant_value", None)
                        else:
                            target["constant_value"] = value
                condition = infer(node.condition, loop_scopes, fn_name)
                if condition is not None and condition != "Bool":
                    emit("V04-TYPE-FOR-CONDITION-001", "type",
                         "For condition must be Bool", node.condition.span)
                update_target = binding(loop_scopes, node.update.name)
                update_type = infer(node.update.value, loop_scopes, fn_name)
                if update_target is None:
                    emit("V04-NAME-FOR-UPDATE-001", "name",
                         f"Undefined For update target {node.update.name!r}", node.update.span)
                elif not update_target["mutable"]:
                    emit("V04-MUTABILITY-FOR-UPDATE-001", "immutability",
                         f"Cannot assign to immutable constant {node.update.name!r}", node.update.span)
                elif update_type is not None and update_type != update_target["type"]:
                    emit("V04-TYPE-FOR-UPDATE-001", "type",
                         "For update type mismatch", node.update.span)
                guaranteed_entry = constant_value(node.condition, loop_scopes) is True
                body_scopes = clone_scopes(loop_scopes)
                body_returns = walk(node.body.statements, body_scopes, fn_name, return_type)
                if guaranteed_entry and body_returns:
                    returns = True
                elif guaranteed_entry:
                    # A statically true first condition proves one body entry.
                    # No break/continue nodes exist in this AST subset, so an
                    # initialized outer binding remains initialized afterward.
                    for base, body_state in zip(scopes, body_scopes):
                        for name, binding_state in base.items():
                            after_body = body_state.get(name, binding_state)
                            binding_state["initialized"] = after_body.get("initialized", False)
                            if after_body.get("invalid"):
                                binding_state["invalid"] = True
                            if "constant_value" in after_body:
                                binding_state["constant_value"] = after_body["constant_value"]
                            else:
                                binding_state.pop("constant_value", None)
            else:
                emit("V04-STMT-UNSUPPORTED-001", "unsupported",
                     f"Unsupported statement {type(node).__name__}", getattr(node, "span", None))
            if returns:
                terminated = True
        for name, binding_state in local.items():
            if (not binding_state.get("initialized", False)
                    and not binding_state.get("invalid", False)
                    and not binding_state.get("reported_uninitialized", False)):
                emit("V04-FLOW-UNINITIALIZED-001", "control-flow",
                     f"Variable {name!r} is never definitely initialized", binding_state.get("span"))
        return terminated

    for fn in program.functions:
        params = {}
        for param in fn.parameters:
            if param.type_name.name not in ("Int", "Bool", "String"):
                emit("V04-TYPE-PARAM-001", "type",
                     f"Unknown parameter type {param.type_name.name!r}", param.type_name.span)
            if param.name in params:
                emit("V04-PARAM-DUPLICATE-001", "duplicate",
                     f"Duplicate parameter {param.name!r}", param.span)
            else:
                params[param.name] = {
                    "type": param.type_name.name, "mutable": False, "initialized": True,
                }
        if fn.return_type.name not in ("Int", "Bool", "String"):
            emit("V04-TYPE-RETURN-002", "type",
                 f"Unknown return type {fn.return_type.name!r}", fn.return_type.span)
        returned = walk(fn.body, [params], fn.name, fn.return_type.name)
        if not returned:
            emit("V04-FLOW-RETURN-001", "control-flow",
                 f"Function {fn.name!r} has a reachable path without return", fn.span)

    return bag.diagnostics
