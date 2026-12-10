"""ATOM v0.6 canonical typed semantic model, provenance, and verified execution."""
from __future__ import annotations

from dataclasses import dataclass, fields, is_dataclass
import hashlib
import json

from .ast_v2 import (
    Assign, Binary, BoolLiteral, Call, ForStatement, Function, IfStatement,
    IntLiteral, Let, Name, Program, Return, StringLiteral, Unary,
    WhileStatement,
)
from .frontends_v03 import parse_multilingual
from .typecheck_v2 import check_program, TypeCheckError
from .semantic_core_v05 import compile_source as compile_source_v05, SemanticCoreV05Error, _reject_foreign_reserved_words
from .runtime_mxbc_v2 import run_mxbc_v2
from .bytecode_v2 import decode_mxbc_v2
from .control_flow_compiler_v2 import _FunctionLowerer
from .control_flow_v2 import CFGProgram, verify_cfg


TYPE_NAMES = ("Int", "Bool")
TYPE_IDS = {
    name: "ATOM.TYPE.V1:" + hashlib.sha256(name.encode("ascii")).hexdigest()
    for name in TYPE_NAMES
}


@dataclass(frozen=True)
class SemanticModelV06:
    language: str
    semantic_model: dict
    semantic_digest: str
    typed_ir: dict
    typed_ir_digest: str
    source_sha256: str
    provenance: tuple[dict, ...]
    provenance_digest: str
    verified_cfg: object
    source_map: tuple[dict, ...]
    source_map_digest: str
    mxbc: bytes
    artifact_digest: str
    verification: str


class SemanticCoreV06Error(ValueError):
    def __init__(self, message, *, category="semantic", span=None):
        super().__init__(message)
        self.category = category
        self.span = span


def _json_bytes(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _digest(prefix, value):
    return prefix + hashlib.sha256(_json_bytes(value)).hexdigest()


def _span_dict(span):
    if span is None:
        return None
    return {
        "start_utf8": span.start_offset,
        "end_utf8": span.end_offset,
        "line": span.line,
        "column": span.column,
        "end_line": span.end_line,
        "end_column": span.end_column,
    }


def _stable(prefix, path, kind):
    return prefix + hashlib.sha256(_json_bytes([kind, list(path)])).hexdigest()[:24]


def _type_id(name, span=None):
    if name not in TYPE_IDS:
        raise SemanticCoreV06Error(
            f"Type {name!r} is not in the executable v0.6 Int/Bool subset",
            category="unsupported-type", span=span,
        )
    return TYPE_IDS[name]


class _Builder:
    def __init__(self, program, source, language):
        self.program = program
        self.source = source
        self.language = language
        self.functions = {}
        self.scopes = []
        self.bindings = []
        self.nodes = []
        self.provenance = []
        self.signatures = {}
        self.function_by_name = {}
        self.scope_tables = {}
        self.ast_node_ids = {}
        self.sequence_node_ids = {}

    def node(self, kind, path, semantic, span=None, spelling=None, ast_node=None):
        node_id = _stable("ATOM.NODE.V1:", path, kind)
        if ast_node is not None:
            self.ast_node_ids[id(ast_node)] = node_id
        self.nodes.append({
            "node_id": node_id,
            "kind": kind,
            "path": list(path),
            "semantic": semantic,
        })
        self.provenance.append({
            "node_id": node_id,
            "span": _span_dict(span),
            "spelling": spelling,
        })
        return node_id

    def scope(self, function_id, path, kind, parent_id):
        scope_id = _stable("ATOM.SCOPE.V1:", path, kind)
        self.scopes.append({
            "scope_id": scope_id,
            "function_id": function_id,
            "parent_scope_id": parent_id,
            "kind": kind,
            "path": list(path),
        })
        self.scope_tables[scope_id] = {}
        return scope_id

    def binding(self, function_id, scope_id, path, ordinal, kind, name, type_name, span):
        type_id = _type_id(type_name, span)
        binding_id = _stable("ATOM.BIND.V1:", path, kind)
        record = {
            "binding_id": binding_id,
            "function_id": function_id,
            "scope_id": scope_id,
            "kind": kind,
            "ordinal": ordinal,
            "type_id": type_id,
            "mutable": kind == "local",
        }
        self.bindings.append(record)
        self.scope_tables[scope_id][name] = record
        self.provenance.append({
            "binding_id": binding_id,
            "span": _span_dict(span),
            "spelling": name,
        })
        return record

    def resolve(self, scopes, name, span):
        for scope_id in reversed(scopes):
            found = self.scope_tables[scope_id].get(name)
            if found is not None:
                return found
        raise SemanticCoreV06Error(
            f"Undefined variable {name!r}", category="name", span=span,
        )

    def expression(self, expr, scopes, path):
        if isinstance(expr, IntLiteral):
            kind, typ, semantic = "IntLiteral", "Int", {"value": expr.value}
        elif isinstance(expr, BoolLiteral):
            kind, typ, semantic = "BoolLiteral", "Bool", {"value": expr.value}
        elif isinstance(expr, StringLiteral):
            raise SemanticCoreV06Error(
                "String has no native v0.6 runtime contract",
                category="unsupported-type", span=expr.span,
            )
        elif isinstance(expr, Name):
            binding = self.resolve(scopes, expr.identifier, expr.span)
            typ = next(name for name, type_id in TYPE_IDS.items()
                       if type_id == binding["type_id"])
            kind, semantic = "BindingReference", {
                "binding_id": binding["binding_id"],
            }
        elif isinstance(expr, Unary):
            child = self.expression(expr.operand, scopes, path + ("operand",))
            if child["type_id"] != TYPE_IDS["Int"]:
                raise SemanticCoreV06Error(
                    "Unary arithmetic requires Int", category="type", span=expr.span,
                )
            typ = "Int"
            kind, semantic = "Unary", {
                "operator": expr.operator, "operand": child["semantic"],
            }
        elif isinstance(expr, Binary):
            left = self.expression(expr.left, scopes, path + ("left",))
            right = self.expression(expr.right, scopes, path + ("right",))
            lt, rt = left["type_id"], right["type_id"]
            if expr.operator in ("==", "!="):
                if lt != rt:
                    raise SemanticCoreV06Error(
                        "Equality operands must have identical types",
                        category="type", span=expr.span,
                    )
                typ = "Bool"
            elif expr.operator in ("<", "<=", ">", ">="):
                if lt != TYPE_IDS["Int"] or rt != TYPE_IDS["Int"]:
                    raise SemanticCoreV06Error(
                        "Ordering requires Int operands", category="type", span=expr.span,
                    )
                typ = "Bool"
            elif expr.operator in ("+", "-", "*", "/", "%"):
                if lt != TYPE_IDS["Int"] or rt != TYPE_IDS["Int"]:
                    raise SemanticCoreV06Error(
                        "Arithmetic requires Int operands", category="type", span=expr.span,
                    )
                typ = "Int"
            else:
                raise SemanticCoreV06Error(
                    f"Unsupported operator {expr.operator!r}",
                    category="operator", span=expr.span,
                )
            kind, semantic = "Binary", {
                "operator": expr.operator,
                "left": left["semantic"],
                "right": right["semantic"],
            }
        elif isinstance(expr, Call):
            function_id = self.function_by_name.get(expr.function)
            if function_id is None:
                raise SemanticCoreV06Error(
                    f"Undefined function {expr.function!r}",
                    category="name", span=expr.span,
                )
            args = [
                self.expression(arg, scopes, path + ("arg", index))
                for index, arg in enumerate(expr.arguments)
            ]
            parameter_types, result_type = self.signatures[expr.function]
            actual = tuple(arg["type_id"] for arg in args)
            if actual != parameter_types:
                raise SemanticCoreV06Error(
                    f"Call to {expr.function!r} has incompatible argument types",
                    category="type", span=expr.span,
                )
            typ = next(name for name, type_id in TYPE_IDS.items()
                       if type_id == result_type)
            kind, semantic = "Call", {
                "target_function_id": function_id,
                "arguments": [arg["semantic"] for arg in args],
            }
        else:
            raise SemanticCoreV06Error(
                f"Unsupported expression node {type(expr).__name__}",
                category="unsupported-ast", span=getattr(expr, "span", None),
            )
        node_id = self.node(kind, path, semantic, expr.span,
                            spelling=(expr.identifier if isinstance(expr, Name) else expr.function if isinstance(expr, Call) else None),
                            ast_node=expr)
        return {
            "node_id": node_id,
            "kind": kind,
            "type_id": TYPE_IDS[typ],
            "semantic": semantic,
        }

    def block(self, statements, function_id, parent_scopes, path, scope_kind, span=None, ast_block=None):
        parent_id = parent_scopes[-1] if parent_scopes else None
        scope_id = self.scope(function_id, path, scope_kind, parent_id)
        scopes = parent_scopes + [scope_id]
        typed = []
        local_ordinal = 0
        for index, statement in enumerate(statements):
            node_path = path + ("statement", index)
            if isinstance(statement, Let):
                value = self.expression(statement.value, scopes, node_path + ("value",))
                declared_type = _type_id(statement.type_name.name, statement.type_name.span)
                self.node("TypeName", node_path + ("type",),
                          {"type_id": declared_type}, statement.type_name.span,
                          spelling=statement.type_name.name, ast_node=statement.type_name)
                if value["type_id"] != declared_type:
                    raise SemanticCoreV06Error(
                        f"Variable {statement.name!r} has incompatible initializer",
                        category="type", span=statement.value.span,
                    )
                binding = self.binding(
                    function_id, scope_id, node_path + ("binding",),
                    local_ordinal, "local", statement.name,
                    statement.type_name.name, statement.span,
                )
                local_ordinal += 1
                node_id = self.node(
                    "VariableDeclaration", node_path,
                    {"binding_id": binding["binding_id"],
                     "type_id": declared_type, "value": value["semantic"]},
                    statement.span, spelling=statement.name, ast_node=statement,
                )
                typed.append({
                    "node_id": node_id, "kind": "VariableDeclaration",
                    "binding_id": binding["binding_id"],
                    "type_id": declared_type, "value": value["semantic"],
                })
            elif isinstance(statement, Assign):
                binding = self.resolve(scopes, statement.name, statement.span)
                value = self.expression(statement.value, scopes, node_path + ("value",))
                if value["type_id"] != binding["type_id"]:
                    raise SemanticCoreV06Error(
                        "Assignment type does not match binding type",
                        category="type", span=statement.value.span,
                    )
                node_id = self.node(
                    "Assignment", node_path,
                    {"binding_id": binding["binding_id"], "value": value["semantic"]},
                    statement.span, spelling=statement.name,
                )
                typed.append({"node_id": node_id, "kind": "Assignment",
                              "binding_id": binding["binding_id"],
                              "value": value["semantic"]})
            elif isinstance(statement, Return):
                value = self.expression(statement.value, scopes, node_path + ("value",))
                node_id = self.node("Return", node_path, {"value": value["semantic"]},
                                    statement.span, ast_node=statement)
                typed.append({"node_id": node_id, "kind": "Return",
                              "value": value["semantic"], "type_id": value["type_id"]})
            elif isinstance(statement, IfStatement):
                condition = self.expression(statement.condition, scopes, node_path + ("condition",))
                if condition["type_id"] != TYPE_IDS["Bool"]:
                    raise SemanticCoreV06Error(
                        "if condition must be Bool", category="type",
                        span=statement.condition.span,
                    )
                then_block = self.block(
                    statement.then_block.statements, function_id, scopes,
                    node_path + ("then",), "branch-then",
                )
                else_block = self.block(
                    statement.else_block.statements, function_id, scopes,
                    node_path + ("else",), "branch-else",
                )
                node_id = self.node(
                    "If", node_path,
                    {"condition": condition["semantic"],
                     "then": then_block, "else": else_block},
                    statement.span, ast_node=statement,
                )
                typed.append({"node_id": node_id, "kind": "If",
                              "condition": condition["semantic"],
                              "then": then_block, "else": else_block})
            elif isinstance(statement, WhileStatement):
                condition = self.expression(statement.condition, scopes, node_path + ("condition",))
                if condition["type_id"] != TYPE_IDS["Bool"]:
                    raise SemanticCoreV06Error(
                        "while condition must be Bool", category="type",
                        span=statement.condition.span,
                    )
                body = self.block(
                    statement.body.statements, function_id, scopes,
                    node_path + ("body",), "while-body", statement.body.span, statement.body,
                )
                node_id = self.node(
                    "While", node_path,
                    {"condition": condition["semantic"], "body": body},
                    statement.span, ast_node=statement,
                )
                typed.append({"node_id": node_id, "kind": "While",
                              "condition": condition["semantic"], "body": body})
            elif isinstance(statement, ForStatement):
                loop_parent = scopes
                loop_scope = self.scope(
                    function_id, node_path + ("loop-scope",), "for-loop",
                    loop_parent[-1],
                )
                loop_scopes = loop_parent + [loop_scope]
                init = statement.initializer
                if isinstance(init, Let):
                    init_value = self.expression(init.value, loop_scopes, node_path + ("init-value",))
                    init_type = _type_id(init.type_name.name, init.type_name.span)
                    self.node("TypeName", node_path + ("loop-type",),
                              {"type_id": init_type}, init.type_name.span,
                              spelling=init.type_name.name, ast_node=init.type_name)
                    if init_value["type_id"] != init_type:
                        raise SemanticCoreV06Error(
                            "for initializer type mismatch", category="type", span=init.span,
                        )
                    binding = self.binding(
                        function_id, loop_scope, node_path + ("loop-binding",),
                        0, "local", init.name, init.type_name.name, init.span,
                    )
                    init_node_id = self.node(
                        "VariableDeclaration", node_path + ("initializer",),
                        {"binding_id": binding["binding_id"],
                         "type_id": init_type, "value": init_value["semantic"]},
                        init.span, spelling=init.name, ast_node=init,
                    )
                    init_semantic = {"node_id": init_node_id, "kind": "VariableDeclaration",
                                     "binding_id": binding["binding_id"],
                                     "type_id": init_type, "value": init_value["semantic"]}
                elif isinstance(init, Assign):
                    binding = self.resolve(loop_scopes, init.name, init.span)
                    init_value = self.expression(init.value, loop_scopes, node_path + ("init-value",))
                    if init_value["type_id"] != binding["type_id"]:
                        raise SemanticCoreV06Error(
                            "for initializer assignment type mismatch",
                            category="type", span=init.span,
                        )
                    init_node_id = self.node(
                        "Assignment", node_path + ("initializer",),
                        {"binding_id": binding["binding_id"],
                         "value": init_value["semantic"]},
                        init.span, spelling=init.name,
                    )
                    init_semantic = {"node_id": init_node_id, "kind": "Assignment",
                                     "binding_id": binding["binding_id"],
                                     "value": init_value["semantic"]}
                else:
                    raise SemanticCoreV06Error(
                        "Unsupported for initializer", category="control-flow",
                        span=statement.span,
                    )
                condition = self.expression(statement.condition, loop_scopes, node_path + ("condition",))
                if condition["type_id"] != TYPE_IDS["Bool"]:
                    raise SemanticCoreV06Error(
                        "for condition must be Bool", category="type",
                        span=statement.condition.span,
                    )
                update_binding = self.resolve(loop_scopes, statement.update.name,
                                               statement.update.span)
                update_value = self.expression(
                    statement.update.value, loop_scopes, node_path + ("update-value",)
                )
                if update_value["type_id"] != update_binding["type_id"]:
                    raise SemanticCoreV06Error(
                        "for update type mismatch", category="type",
                        span=statement.update.span,
                    )
                update_node_id = self.node(
                    "Assignment", node_path + ("update",),
                    {"binding_id": update_binding["binding_id"],
                     "value": update_value["semantic"]},
                    statement.update.span, spelling=statement.update.name, ast_node=statement.update,
                )
                update_semantic = {"node_id": update_node_id,
                                   "binding_id": update_binding["binding_id"],
                                   "value": update_value["semantic"]}
                body = self.block(
                    statement.body.statements, function_id, loop_scopes,
                    node_path + ("body",), "for-body", statement.body.span, statement.body,
                )
                node_id = self.node(
                    "For", node_path,
                    {"loop_scope_id": loop_scope,
                     "initializer": init_semantic,
                     "condition": condition["semantic"],
                     "update": update_semantic,
                     "body": body},
                    statement.span, ast_node=statement,
                )
                typed.append({"node_id": node_id, "kind": "For",
                              "loop_scope_id": loop_scope,
                              "initializer": init_semantic,
                              "condition": condition["semantic"],
                              "update": update_semantic,
                              "body": body})
            else:
                raise SemanticCoreV06Error(
                    f"Unsupported statement node {type(statement).__name__}",
                    category="unsupported-ast", span=getattr(statement, "span", None),
                )
        block_node_id = self.node(
            "Block", path + ("block",),
            {"scope_id": scope_id, "statements": [item["node_id"] for item in typed]},
            span, ast_node=ast_block,
        )
        self.sequence_node_ids[id(statements)] = block_node_id
        return {"node_id": block_node_id, "scope_id": scope_id, "statements": typed}

    def build(self):
        function_records = []
        for index, fn in enumerate(self.program.functions):
            function_id = _stable("ATOM.FN.V1:", ("function", index), "function")
            self.function_by_name[fn.name] = function_id
            param_types = tuple(_type_id(p.type_name.name, p.type_name.span)
                                for p in fn.parameters)
            result_type = _type_id(fn.return_type.name, fn.return_type.span)
            self.signatures[fn.name] = (param_types, result_type)
        program_node_id = self.node(
            "Program", ("program",),
            {"functions": [self.function_by_name[fn.name] for fn in self.program.functions]},
            self.program.span, ast_node=self.program,
        )
        for index, fn in enumerate(self.program.functions):
            function_id = self.function_by_name[fn.name]
            function_path = ("function", index)
            function_node = self.node(
                "Function", function_path,
                {"function_id": function_id,
                 "parameter_types": list(self.signatures[fn.name][0]),
                 "return_type_id": self.signatures[fn.name][1]},
                fn.span, spelling=fn.name, ast_node=fn,
            )
            self.node("TypeName", function_path + ("return-type",),
                      {"type_id": self.signatures[fn.name][1]},
                      fn.return_type.span, spelling=fn.return_type.name, ast_node=fn.return_type)
            root_scope = self.scope(
                function_id, function_path + ("scope",), "function", None,
            )
            parameter_bindings = []
            for pindex, parameter in enumerate(fn.parameters):
                binding = self.binding(
                    function_id, root_scope,
                    function_path + ("parameter", pindex),
                    pindex, "parameter", parameter.name,
                    parameter.type_name.name, parameter.span,
                )
                parameter_bindings.append(binding["binding_id"])
                self.node("TypeName", function_path + ("parameter-type", pindex),
                          {"type_id": binding["type_id"]},
                          parameter.type_name.span, spelling=parameter.type_name.name, ast_node=parameter.type_name)
                self.node(
                    "Parameter", function_path + ("parameter", pindex),
                    {"binding_id": binding["binding_id"],
                     "type_id": binding["type_id"]},
                    parameter.span, spelling=parameter.name, ast_node=parameter,
                )
            body = self.block(
                fn.body, function_id, [root_scope],
                function_path + ("body",), "function-body", fn.span,
            )
            function_records.append({
                "function_id": function_id,
                "parameter_bindings": parameter_bindings,
                "parameter_types": list(self.signatures[fn.name][0]),
                "return_type_id": self.signatures[fn.name][1],
                "body": body,
            })
        return {
            "schema": "ATOM-SEMANTIC-MODEL-0.6",
            "program_node_id": program_node_id,
            "functions": function_records,
            "scopes": self.scopes,
            "bindings": self.bindings,
            "nodes": self.nodes,
            "types": [{"type_id": TYPE_IDS[name], "name": name}
                      for name in TYPE_NAMES],
        }


class _ProvenanceLowerer(_FunctionLowerer):
    def __init__(self, fn, signatures, ast_node_ids, sequence_node_ids, function_id):
        super().__init__(fn, signatures)
        self.ast_node_ids = ast_node_ids
        self.sequence_node_ids = sequence_node_ids
        self.current_node_id = function_id
        self.function_id = function_id
        self.records = []

    def emit(self, block_id, opcode, operand=None):
        instruction_index = len(self.blocks[block_id]["instructions"])
        super().emit(block_id, opcode, operand)
        self.records.append({
            "function_id": self.function_id,
            "block_id": block_id,
            "instruction_index": instruction_index,
            "is_terminator": False,
            "node_id": self.current_node_id,
            "opcode": opcode,
        })

    def terminate(self, block_id, opcode, operand=None):
        instruction_index = len(self.blocks[block_id]["instructions"])
        super().terminate(block_id, opcode, operand)
        self.records.append({
            "function_id": self.function_id,
            "block_id": block_id,
            "instruction_index": instruction_index,
            "is_terminator": True,
            "node_id": self.current_node_id,
            "opcode": opcode,
        })

    def expression(self, expr, block_id, scopes):
        previous = self.current_node_id
        self.current_node_id = self.ast_node_ids.get(id(expr), previous)
        try:
            return super().expression(expr, block_id, scopes)
        finally:
            self.current_node_id = previous

    def lower_block(self, statements, current, scopes):
        previous = self.current_node_id
        default_node = self.sequence_node_ids.get(id(statements), previous)
        self.current_node_id = default_node

        def tagged_statements():
            for statement in statements:
                prior = self.current_node_id
                self.current_node_id = self.ast_node_ids.get(id(statement), prior)
                yield statement
                self.current_node_id = prior

        try:
            return super().lower_block(tagged_statements(), current, scopes)
        finally:
            self.current_node_id = previous


def _compile_cfg_with_provenance(program, ast_node_ids, sequence_node_ids, function_records, entry=None):
    signatures = {
        fn.name: (tuple(p.type_name.name for p in fn.parameters), fn.return_type.name)
        for fn in program.functions
    }
    lowered_functions = []
    instruction_records = []
    for index, fn in enumerate(program.functions):
        function_id = function_records[index]["function_id"]
        lowerer = _ProvenanceLowerer(
            fn, signatures, ast_node_ids, sequence_node_ids, function_id,
        )
        lowered_functions.append(lowerer.lower())
        instruction_records.extend({
            **record, "function_index": index,
        } for record in lowerer.records)
    selected_entry = entry or program.functions[-1].name
    cfg = CFGProgram(2, tuple(lowered_functions), selected_entry)
    verify_cfg(cfg)
    return cfg, instruction_records


def _assert_cfg_instruction_alignment(source_cfg, artifact_cfg):
    if len(source_cfg.functions) != len(artifact_cfg.functions):
        raise SemanticCoreV06Error("Source CFG and MXBC function counts differ", category="provenance")
    source_function_ids = {fn.name: index for index, fn in enumerate(source_cfg.functions)}
    artifact_function_ids = {fn.name: index for index, fn in enumerate(artifact_cfg.functions)}
    for left, right in zip(source_cfg.functions, artifact_cfg.functions):
        if (left.parameter_types != right.parameter_types
                or left.return_type != right.return_type
                or left.local_types != right.local_types
                or left.entry_block != right.entry_block
                or len(left.blocks) != len(right.blocks)):
            raise SemanticCoreV06Error("Source CFG and artifact CFG layouts differ", category="provenance")
        for lb, rb in zip(sorted(left.blocks, key=lambda x: x.block_id),
                          sorted(right.blocks, key=lambda x: x.block_id)):
            if lb.block_id != rb.block_id or len(lb.instructions) != len(rb.instructions):
                raise SemanticCoreV06Error("Source CFG and artifact block layouts differ", category="provenance")
            for li, ri in zip(lb.instructions, rb.instructions):
                if li.opcode != ri.opcode:
                    raise SemanticCoreV06Error("Source CFG and artifact opcodes differ", category="provenance")
                if li.opcode == "CALL":
                    if (source_function_ids.get(li.operand[0]) != artifact_function_ids.get(ri.operand[0])
                            or li.operand[1] != ri.operand[1]):
                        raise SemanticCoreV06Error("Call target alignment differs", category="provenance")
                elif li.operand != ri.operand:
                    raise SemanticCoreV06Error("Source CFG and artifact operands differ", category="provenance")
            if lb.terminator.opcode != rb.terminator.opcode or lb.terminator.operand != rb.terminator.operand:
                raise SemanticCoreV06Error("Source CFG and artifact terminators differ", category="provenance")


def _build_instruction_source_map(source_cfg, instruction_records, provenance, function_records):
    spans = {item["node_id"]: item["span"] for item in provenance if "node_id" in item}
    record_index = {
        (item["function_index"], item["block_id"], item["instruction_index"], item["is_terminator"]): item
        for item in instruction_records
    }
    output = []
    global_instruction_index = 0
    for function_index, fn in enumerate(source_cfg.functions):
        function_id = function_records[function_index]["function_id"]
        for block in sorted(fn.blocks, key=lambda item: item.block_id):
            instructions = list(block.instructions) + [block.terminator]
            for instruction_index, instruction in enumerate(instructions):
                is_terminator = instruction_index == len(block.instructions)
                record = record_index.get((
                    function_index, block.block_id, instruction_index, is_terminator,
                ))
                if record is None:
                    raise SemanticCoreV06Error(
                        "Missing source provenance for emitted CFG instruction",
                        category="provenance",
                    )
                span = spans.get(record["node_id"])
                if span is None:
                    raise SemanticCoreV06Error(
                        "CFG instruction maps to a node without source span",
                        category="provenance",
                    )
                output.append({
                    "function_index": function_index,
                    "function_id": function_id,
                    "block_id": block.block_id,
                    "instruction_index": instruction_index,
                    "mxbc_instruction_index": global_instruction_index,
                    "is_terminator": is_terminator,
                    "opcode": instruction.opcode,
                    "node_id": record["node_id"],
                    "source_span": span,
                })
                global_instruction_index += 1
    if len(output) != len(instruction_records):
        raise SemanticCoreV06Error("Source map has unmatched CFG instruction records", category="provenance")
    return tuple(output)


def analyze_source_v06(source: str, language: str = "en"):
    if language not in ("bn", "ar", "en"):
        raise SemanticCoreV06Error(
            "language must be explicitly bn, ar, or en",
            category="language-mode",
        )
    try:
        _reject_foreign_reserved_words(source, language)
        program = parse_multilingual(source, language)
        check_program(program)
        builder = _Builder(program, source, language)
        model = builder.build()
    except TypeCheckError as exc:
        raise SemanticCoreV06Error(
            str(exc), category=exc.category, span=exc.span,
        ) from exc
    except SemanticCoreV06Error:
        raise
    except SemanticCoreV05Error as exc:
        raise SemanticCoreV06Error(str(exc), category=exc.category, span=exc.span) from exc
    except Exception as exc:
        raise SemanticCoreV06Error(
            str(exc), category="parse", span=getattr(exc, "span", None),
        ) from exc

    semantic_digest = _digest("ATOM.SEM.V06:", model)
    source_sha = hashlib.sha256(source.encode("utf-8")).hexdigest()
    provenance = tuple(builder.provenance)
    provenance_payload = {
        "source_sha256": source_sha,
        "language": language,
        "locations": list(provenance),
    }
    provenance_digest = _digest("ATOM.PROVENANCE.V06:", provenance_payload)
    typed_ir = {
        "schema": "ATOM-TYPED-IR-0.6",
        "semantic_digest": semantic_digest,
        "functions": model["functions"],
        "types": model["types"],
    }
    typed_ir_digest = _digest("ATOM.TYPED.IR.V06:", typed_ir)
    return {
        "program": program,
        "semantic_model": model,
        "semantic_digest": semantic_digest,
        "typed_ir": typed_ir,
        "typed_ir_digest": typed_ir_digest,
        "source_sha256": source_sha,
        "provenance": provenance,
        "provenance_digest": provenance_digest,
        "ast_node_ids": builder.ast_node_ids,
        "sequence_node_ids": builder.sequence_node_ids,
    }


def compile_source_v06(source: str, language: str = "en", entry: str | None = None):
    analysis = analyze_source_v06(source, language)
    try:
        backend = compile_source_v05(source, language, entry)
        verified_cfg, _debug = decode_mxbc_v2(backend.mxbc)
        source_cfg, instruction_records = _compile_cfg_with_provenance(
            analysis["program"],
            analysis["ast_node_ids"],
            analysis["sequence_node_ids"],
            analysis["semantic_model"]["functions"],
            entry,
        )
        _assert_cfg_instruction_alignment(source_cfg, verified_cfg)
        source_map = _build_instruction_source_map(
            source_cfg, instruction_records, analysis["provenance"],
            analysis["semantic_model"]["functions"],
        )
    except SemanticCoreV05Error as exc:
        raise SemanticCoreV06Error(
            str(exc), category=exc.category, span=exc.span,
        ) from exc
    except SemanticCoreV06Error:
        raise
    except Exception as exc:
        raise SemanticCoreV06Error(
            str(exc), category="provenance", span=getattr(exc, "span", None),
        ) from exc
    source_map_digest = _digest(
        "ATOM.CFG.SOURCE.MAP.V06:",
        {
            "source_sha256": analysis["source_sha256"],
            "artifact_digest": backend.artifact_digest,
            "entries": list(source_map),
        },
    )
    return SemanticModelV06(
        language=language,
        semantic_model=analysis["semantic_model"],
        semantic_digest=analysis["semantic_digest"],
        typed_ir=analysis["typed_ir"],
        typed_ir_digest=analysis["typed_ir_digest"],
        source_sha256=analysis["source_sha256"],
        provenance=analysis["provenance"],
        provenance_digest=analysis["provenance_digest"],
        verified_cfg=verified_cfg,
        source_map=source_map,
        source_map_digest=source_map_digest,
        mxbc=backend.mxbc,
        artifact_digest=backend.artifact_digest,
        verification=backend.verification,
    )

def execute_source_v06(source: str, language: str = "en", entry: str | None = None, args=()):
    build = compile_source_v06(source, language, entry)
    result = run_mxbc_v2(build.mxbc, args=args)
    return build, result
