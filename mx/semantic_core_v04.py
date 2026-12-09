"""Additive ATOM v0.4 semantic analysis layer.

This module does not alter the v0.2 checker or compiler contracts. It provides
scope-aware declaration identities, mutability, source mapping and deterministic
semantic serialization for the currently supported typed AST subset.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from .ast_v2 import (
    Assign, Binary, BoolLiteral, Call, Function, IfStatement, IntLiteral,
    Let, Name, Return, StringLiteral, Unary, WhileStatement, ForStatement,
)
from .native_grammar_v03 import lower_indentation_source
from .parser_v2 import parse_v2
from .typecheck_v2 import TypeCheckError


@dataclass(frozen=True)
class Declaration:
    declaration_id: str
    name: str
    type_name: str
    mutable: bool
    scope_id: str
    kind: str


@dataclass(frozen=True)
class SemanticResult:
    semantic_ir: dict
    semantic_digest: str
    declarations: tuple[Declaration, ...]
    references: tuple[dict, ...]
    source_map: tuple[dict, ...]


class SemanticCoreError(ValueError):
    def __init__(self, message, *, span=None, category="semantic"):
        super().__init__(message)
        self.message, self.span, self.category = message, span, category


def _stable_id(kind, path, ordinal, name):
    payload = json.dumps([kind, path, ordinal, name], ensure_ascii=False, separators=(",", ":"))
    return kind.upper() + "_" + hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def infer_expression_type(expr, scope, signatures):
    """Infer an expression's primitive type; scope maps names to type strings."""
    if isinstance(expr, IntLiteral): return "Int"
    if isinstance(expr, BoolLiteral): return "Bool"
    if isinstance(expr, StringLiteral): return "String"
    if isinstance(expr, Name):
        if expr.identifier not in scope:
            raise SemanticCoreError(f"Undefined variable {expr.identifier!r}", span=expr.span, category="name")
        return scope[expr.identifier].type_name
    if isinstance(expr, Unary):
        if infer_expression_type(expr.operand, scope, signatures) != "Int":
            raise SemanticCoreError("Unary arithmetic requires Int", span=expr.span, category="type")
        return "Int"
    if isinstance(expr, Binary):
        left = infer_expression_type(expr.left, scope, signatures)
        right = infer_expression_type(expr.right, scope, signatures)
        if expr.operator in ("==", "!="):
            if left != right: raise SemanticCoreError("Equality operands must have the same type", span=expr.span, category="type")
            return "Bool"
        if expr.operator in ("<", "<=", ">", ">="):
            if left != "Int" or right != "Int": raise SemanticCoreError("Ordering requires Int operands", span=expr.span, category="type")
            return "Bool"
        if expr.operator in ("+", "-", "*", "/", "%"):
            if expr.operator == "+" and left == right == "String": return "String"
            if left != "Int" or right != "Int": raise SemanticCoreError("Arithmetic requires Int operands", span=expr.span, category="type")
            return "Int"
    if isinstance(expr, Call):
        if expr.function not in signatures:
            raise SemanticCoreError(f"Undefined function {expr.function!r}", span=expr.span, category="name")
        params, result = signatures[expr.function]
        actual = tuple(infer_expression_type(arg, scope, signatures) for arg in expr.arguments)
        if actual != params:
            raise SemanticCoreError(f"Invalid call to {expr.function!r}: expected {params}, got {actual}", span=expr.span, category="type")
        return result
    raise SemanticCoreError(f"Unsupported expression {type(expr).__name__}", span=getattr(expr, "span", None))


def analyze_native(source: str, language: str = "en") -> SemanticResult:
    lowered = lower_indentation_source(source, language)
    program = parse_v2(lowered.text)
    const_keyword = {"en": "const", "bn": "ধ্রুব", "ar": "ثابت"}[language]
    const_lines = {
        line_no for line_no, line in enumerate(source.splitlines(), 1)
        if re.match(r"^\s*" + re.escape(const_keyword) + r"\s+", line)
    }

    signatures = {}
    for fn in program.functions:
        if fn.name in signatures: raise SemanticCoreError(f"Duplicate function {fn.name!r}", span=fn.span, category="duplicate")
        signatures[fn.name] = (tuple(p.type_name.name for p in fn.parameters), fn.return_type.name)

    declarations, references, semantic_functions, source_map = [], [], [], []
    def original_line(span):
        if span is None or span.line < 1 or span.line > len(lowered.generated_to_original_line): return None
        return lowered.generated_to_original_line[span.line - 1]

    def expr_ir(expr, scopes, fn_signatures):
        if isinstance(expr, Name):
            binding = next((scope[expr.identifier] for scope in reversed(scopes) if expr.identifier in scope), None)
            if binding is None: raise SemanticCoreError(f"Undefined variable {expr.identifier!r}", span=expr.span, category="name")
            references.append({"name": expr.identifier, "declaration_id": binding.declaration_id, "source_line": original_line(expr.span)})
            return {"kind":"NameRef","declaration_id":binding.declaration_id}
        if isinstance(expr, IntLiteral): return {"kind":"IntLiteral","value":expr.value}
        if isinstance(expr, BoolLiteral): return {"kind":"BoolLiteral","value":expr.value}
        if isinstance(expr, StringLiteral): return {"kind":"StringLiteral","value":expr.value}
        if isinstance(expr, Unary): return {"kind":"Unary","operator":expr.operator,"operand":expr_ir(expr.operand,scopes,fn_signatures)}
        if isinstance(expr, Binary): return {"kind":"Binary","operator":expr.operator,"left":expr_ir(expr.left,scopes,fn_signatures),"right":expr_ir(expr.right,scopes,fn_signatures)}
        if isinstance(expr, Call):
            if expr.function not in fn_signatures: raise SemanticCoreError(f"Undefined function {expr.function!r}",span=expr.span,category="name")
            args=[expr_ir(a,scopes,fn_signatures) for a in expr.arguments]
            actual=tuple(infer_expression_type(a,{k:v for scope in scopes for k,v in scope.items()},fn_signatures) for a in expr.arguments)
            expected,result=fn_signatures[expr.function]
            if actual != expected: raise SemanticCoreError(f"Invalid call to {expr.function!r}",span=expr.span,category="type")
            return {"kind":"Call","function":expr.function,"arguments":args}
        raise SemanticCoreError(f"Unsupported expression {type(expr).__name__}",span=getattr(expr,"span",None))

    def block_ir(statements, parent_scopes, path, fn, fn_signatures, expected_return):
        local, nodes = {}, []
        scopes = parent_scopes + [local]
        for index, node in enumerate(statements):
            if isinstance(node, Let):
                if node.name in local: raise SemanticCoreError(f"Duplicate declaration {node.name!r}",span=node.span,category="duplicate")
                value_ir=expr_ir(node.value,scopes,fn_signatures)
                visible={k:v for scope in scopes for k,v in scope.items()}
                inferred=infer_expression_type(node.value,visible,fn_signatures)
                declared=node.type_name.name
                if declared != inferred: raise SemanticCoreError(f"Type mismatch for {node.name!r}: expected {declared}, got {inferred}",span=node.span,category="type")
                source_line=original_line(node.span)
                mutable=source_line not in const_lines
                decl=Declaration(_stable_id("decl",path,index,node.name),node.name,declared,mutable,_stable_id("scope",path,0,fn.name),"local")
                local[node.name]=decl; declarations.append(decl)
                nodes.append({"kind":"VariableDeclaration","declaration_id":decl.declaration_id,"name":node.name,"type":declared,"mutable":mutable,"value":value_ir})
            elif isinstance(node, Assign):
                binding=next((scope[node.name] for scope in reversed(scopes) if node.name in scope),None)
                if binding is None: raise SemanticCoreError(f"Undefined variable {node.name!r}",span=node.span,category="name")
                if not binding.mutable: raise SemanticCoreError(f"Cannot assign to immutable constant {node.name!r}",span=node.span,category="immutability")
                value_ir=expr_ir(node.value,scopes,fn_signatures)
                visible={k:v for scope in scopes for k,v in scope.items()}
                inferred=infer_expression_type(node.value,visible,fn_signatures)
                if inferred != binding.type_name: raise SemanticCoreError(f"Assignment type mismatch for {node.name!r}",span=node.span,category="type")
                nodes.append({"kind":"Assignment","declaration_id":binding.declaration_id,"value":value_ir})
            elif isinstance(node, Return):
                value_ir=expr_ir(node.value,scopes,fn_signatures)
                visible={k:v for scope in scopes for k,v in scope.items()}
                inferred=infer_expression_type(node.value,visible,fn_signatures)
                if inferred != expected_return: raise SemanticCoreError("Return type mismatch",span=node.span,category="type")
                nodes.append({"kind":"Return","value":value_ir})
            elif isinstance(node, IfStatement):
                cond=expr_ir(node.condition,scopes,fn_signatures)
                visible={k:v for scope in scopes for k,v in scope.items()}
                if infer_expression_type(node.condition,visible,fn_signatures)!="Bool": raise SemanticCoreError("if condition must be Bool",span=node.span,category="type")
                then_ir=block_ir(node.then_block.statements,scopes,path+f"/if{index}/then",fn,fn_signatures,expected_return)
                else_ir=block_ir(node.else_block.statements,scopes,path+f"/if{index}/else",fn,fn_signatures,expected_return)
                nodes.append({"kind":"If","condition":cond,"then":then_ir,"else":else_ir})
            elif isinstance(node, WhileStatement):
                cond=expr_ir(node.condition,scopes,fn_signatures)
                visible={k:v for scope in scopes for k,v in scope.items()}
                if infer_expression_type(node.condition,visible,fn_signatures)!="Bool": raise SemanticCoreError("while condition must be Bool",span=node.span,category="type")
                body=block_ir(node.body.statements,scopes,path+f"/while{index}",fn,fn_signatures,expected_return)
                nodes.append({"kind":"While","condition":cond,"body":body})
            elif isinstance(node, ForStatement):
                loop_scope = {}
                loop_scopes = scopes + [loop_scope]
                initializer = node.initializer
                if isinstance(initializer, Let):
                    if initializer.name in loop_scope:
                        raise SemanticCoreError(f"Duplicate loop declaration {initializer.name!r}", span=initializer.span, category="duplicate")
                    init_ir = expr_ir(initializer.value, scopes, fn_signatures)
                    visible = {k: v for scope in scopes for k, v in scope.items()}
                    inferred = infer_expression_type(initializer.value, visible, fn_signatures)
                    declared = initializer.type_name.name
                    if declared != inferred:
                        raise SemanticCoreError(f"Loop initializer type mismatch: expected {declared}, got {inferred}", span=initializer.span, category="type")
                    source_line = original_line(initializer.span)
                    mutable = source_line not in const_lines
                    decl = Declaration(_stable_id("decl", path + f"/for{index}", 0, initializer.name),
                                       initializer.name, declared, mutable,
                                       _stable_id("scope", path + f"/for{index}", 0, fn.name), "loop_local")
                    loop_scope[initializer.name] = decl
                    declarations.append(decl)
                    init_node = {"kind":"VariableDeclaration","declaration_id":decl.declaration_id,
                                 "name":decl.name,"type":decl.type_name,"mutable":decl.mutable,"value":init_ir}
                elif isinstance(initializer, Assign):
                    binding = next((scope[initializer.name] for scope in reversed(scopes) if initializer.name in scope), None)
                    if binding is None:
                        raise SemanticCoreError(f"Undefined loop initializer binding {initializer.name!r}", span=initializer.span, category="name")
                    if not binding.mutable:
                        raise SemanticCoreError(f"Cannot assign to immutable constant {initializer.name!r}", span=initializer.span, category="immutability")
                    init_ir = expr_ir(initializer.value, scopes, fn_signatures)
                    visible = {k: v for scope in scopes for k, v in scope.items()}
                    actual = infer_expression_type(initializer.value, visible, fn_signatures)
                    if actual != binding.type_name:
                        raise SemanticCoreError("For initializer assignment type mismatch", span=initializer.span, category="type")
                    init_node = {"kind":"Assignment","declaration_id":binding.declaration_id,"value":init_ir}
                else:
                    raise SemanticCoreError("Unsupported For initializer", span=node.span, category="unsupported")
                visible_loop = {k: v for scope in loop_scopes for k, v in scope.items()}
                condition_ir = expr_ir(node.condition, loop_scopes, fn_signatures)
                if infer_expression_type(node.condition, visible_loop, fn_signatures) != "Bool":
                    raise SemanticCoreError("For condition must be Bool", span=node.condition.span, category="type")
                update = node.update
                binding = next((scope[update.name] for scope in reversed(loop_scopes) if update.name in scope), None)
                if binding is None:
                    raise SemanticCoreError(f"Undefined For update binding {update.name!r}", span=update.span, category="name")
                if not binding.mutable:
                    raise SemanticCoreError(f"Cannot assign to immutable constant {update.name!r}", span=update.span, category="immutability")
                update_ir = expr_ir(update.value, loop_scopes, fn_signatures)
                update_type = infer_expression_type(update.value, visible_loop, fn_signatures)
                if update_type != binding.type_name:
                    raise SemanticCoreError("For update type mismatch", span=update.span, category="type")
                body_ir = block_ir(node.body.statements, loop_scopes, path+f"/for{index}/body", fn,
                                   fn_signatures, expected_return)
                nodes.append({"kind":"For","initializer":init_node,"condition":condition_ir,
                              "update":{"kind":"Assignment","declaration_id":binding.declaration_id,"value":update_ir},
                              "body":body_ir})
            else:
                raise SemanticCoreError(f"Unsupported statement {type(node).__name__}",span=getattr(node,"span",None),category="unsupported")
            if node.span:
                source_map.append({"semantic_path":path+f"/{index}","original_line":original_line(node.span),"original_column":node.span.column})
        return nodes

    for fn_index, fn in enumerate(program.functions):
        param_scope={}
        for p_index,p in enumerate(fn.parameters):
            decl=Declaration(_stable_id("decl",f"fn:{fn.name}/params",p_index,p.name),p.name,p.type_name.name,False,_stable_id("scope",f"fn:{fn.name}",0,fn.name),"parameter")
            param_scope[p.name]=decl; declarations.append(decl)
        body=block_ir(fn.body,[param_scope],f"fn:{fn.name}",fn,signatures,fn.return_type.name)
        semantic_functions.append({"kind":"Function","name":fn.name,"parameters":[{"name":p.name,"type":p.type_name.name} for p in fn.parameters],"return_type":fn.return_type.name,"body":body})
    semantic_ir={"schema":"ATOM-SEMANTIC-IR-0.4-draft","functions":semantic_functions}
    encoded=json.dumps(semantic_ir,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    digest=hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    return SemanticResult(semantic_ir,digest,tuple(declarations),tuple(references),tuple(source_map))
