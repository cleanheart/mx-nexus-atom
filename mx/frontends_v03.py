"""Experimental multilingual syntax adapters for the shared ATOM v0.2 core.

Token values are adapted without rewriting source text or offsets. This keeps
source diagnostics anchored to original UTF-8 input while reusing one parser,
AST, type checker, compiler, and VM.
"""
from dataclasses import replace
from hashlib import sha256
import json
import unicodedata
from .lexer_v2 import lex_v2
from .parser_v2 import Parser
from .ast_v2 import (
    Assign, Binary, BoolLiteral, Call, IfStatement, IntLiteral, Let, Name,
    Program, Return, StringLiteral, Unary, WhileStatement, ForStatement,
)

_KEYWORDS = {
    "en": {},
    "bn": {"কাজ": "fn", "ধরি": "let", "ফেরত": "return", "যদি": "if",
           "নাহলে": "else", "যতক্ষণ": "while", "প্রতিবার": "for",
           "পূর্ণসংখ্যা": "Int", "সত্য": "true", "মিথ্যা": "false"},
    "ar": {"دالة": "fn", "متغير": "let", "أرجع": "return", "إذا": "if",
           "وإلا": "else", "طالما": "while", "لكل": "for",
           "عدد_صحيح": "Int", "صحيح": "true", "خطأ": "false"},
}


def _prepare_source(source: str) -> str:
    """Normalize code punctuation/digits outside strings/comments, preserving indices."""
    out = []
    in_string = False
    in_comment = False
    escaped = False
    for ch in source:
        if in_comment:
            out.append(ch)
            if ch in "\\r\\n":
                in_comment = False
            continue
        if in_string:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == "#":
            in_comment = True
            out.append(ch)
        elif ch == '"':
            in_string = True
            out.append(ch)
        elif ch == "،":
            out.append(",")
        elif ch.isdecimal():
            out.append(str(unicodedata.decimal(ch)))
        else:
            out.append(ch)
    return "".join(out)


def parse_multilingual(source: str, language: str = "en") -> Program:
    """Parse en/bn/ar source into the exact shared canonical AST node classes."""
    if language not in _KEYWORDS:
        raise ValueError("language must be one of: en, bn, ar")
    prepared = _prepare_source(source)
    parser = Parser(prepared)
    aliases = _KEYWORDS[language]
    parser.tokens = tuple(
        replace(token, text=aliases.get(token.text, token.text)
                if token.kind == "IDENT" else token.text)
        for token in parser.tokens
    )
    # One-codepoint substitutions preserve token character indices. Compute
    # byte offsets and line/column against the original source, not prepared text.
    parser.source = source
    return parser.parse()


def canonical_ast(program: Program) -> dict:
    """Span-free alpha-normalized semantic structure for equivalence tests."""
    function_names = {fn.name: f"$fn{i}" for i, fn in enumerate(program.functions)}
    functions = []
    for fi, fn in enumerate(program.functions):
        env = {p.name: f"$p{fi}_{i}" for i, p in enumerate(fn.parameters)}
        local_index = [0]

        def expr(node):
            if isinstance(node, IntLiteral): return ["int", node.value]
            if isinstance(node, BoolLiteral): return ["bool", node.value]
            if isinstance(node, StringLiteral): return ["string", node.value]
            if isinstance(node, Name): return ["name", env.get(node.identifier, "$unresolved")]
            if isinstance(node, Unary): return ["unary", node.operator, expr(node.operand)]
            if isinstance(node, Binary): return ["binary", node.operator, expr(node.left), expr(node.right)]
            if isinstance(node, Call):
                return ["call", function_names.get(node.function, "$unresolved"),
                        [expr(arg) for arg in node.arguments]]
            raise TypeError(f"Unsupported expression: {type(node).__name__}")

        def statements(items, scope):
            output = []
            for item in items:
                if isinstance(item, Let):
                    value = expr(item.value)
                    name = f"$v{fi}_{local_index[0]}"
                    local_index[0] += 1
                    scope[item.name] = name
                    output.append(["let", name, item.type_name.name, value])
                elif isinstance(item, Assign):
                    output.append(["assign", scope.get(item.name, "$unresolved"), expr(item.value)])
                elif isinstance(item, Return):
                    output.append(["return", expr(item.value)])
                elif isinstance(item, IfStatement):
                    output.append(["if", expr(item.condition),
                                   statements(item.then_block.statements, dict(scope)),
                                   statements(item.else_block.statements, dict(scope))])
                elif isinstance(item, WhileStatement):
                    output.append(["while", expr(item.condition),
                                   statements(item.body.statements, dict(scope))])
                elif isinstance(item, ForStatement):
                    loop_scope = dict(scope)
                    init = statements((item.initializer,), loop_scope)
                    condition = expr(item.condition)
                    update = statements((item.update,), loop_scope)
                    body = statements(item.body.statements, dict(loop_scope))
                    output.append(["for", init, condition, update, body])
                else:
                    raise TypeError(f"Unsupported statement: {type(item).__name__}")
            return output

        functions.append({
            "name": function_names[fn.name],
            "parameters": [[env[p.name], p.type_name.name] for p in fn.parameters],
            "return": fn.return_type.name,
            "body": statements(fn.body, env),
        })
    return {"version": 1, "functions": functions}


def semantic_digest(program: Program) -> str:
    payload = json.dumps(canonical_ast(program), ensure_ascii=False,
                         sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256(payload).hexdigest()
