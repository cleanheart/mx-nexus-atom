"""Experimental indentation-native multilingual grammar for ATOM v0.3.

This frontend lowers three surface grammars into the existing v0.2 AST, then
uses the existing type checker and verified CFG compiler. v0.1/v0.2 files are
not modified. The lowering map records generated-to-original line identity.
"""
from __future__ import annotations
from dataclasses import dataclass
import re
import unicodedata
from .parser_v2 import parse_v2
from .ast_v2 import Assign, IfStatement, WhileStatement, ForStatement, Let, Block
from .typecheck_v2 import check_program, TypeCheckError
from .control_flow_compiler_v2 import compile_cfg_v2

KEYWORDS = {
    "en": {"fn":"fn", "let":"let", "const":"let", "return":"return",
           "if":"if", "else":"else", "while":"while", "for":"for", "Int":"Int",
           "Bool":"Bool", "true":"true", "false":"false"},
    "bn": {"কাজ":"fn", "ধরি":"let", "ধ্রুব":"let", "ফেরত":"return",
           "যদি":"if", "নাহলে":"else", "যতক্ষণ":"while", "প্রতিবার":"for",
           "পূর্ণসংখ্যা":"Int", "বুলিয়ান":"Bool", "সত্য":"true", "মিথ্যা":"false"},
    "ar": {"دالة":"fn", "متغير":"let", "ثابت":"let", "أرجع":"return",
           "إذا":"if", "وإلا":"else", "طالما":"while", "لكل":"for",
           "عدد_صحيح":"Int", "منطقي":"Bool", "صحيح":"true", "خطأ":"false"},
}
_WORDS = sorted({k for table in KEYWORDS.values() for k in table if k not in ("fn","let","const","return","if","else","while","Int","Bool","true","false")}, key=len, reverse=True)
@dataclass(frozen=True)
class LoweredSource:
    text: str
    language: str
    generated_to_original_line: tuple[int, ...]
    original_source: str

class GrammarError(ValueError):
    def __init__(self, message, line, column=1):
        super().__init__(message)
        self.line, self.column = line, column

def _translate(line: str, language: str) -> str:
    table = KEYWORDS[language]
    # Translate only complete lexical words; strings/comments are left intact
    # by scanning their boundaries before keyword substitution.
    out=[]; i=0; quote=False; escape=False
    while i < len(line):
        ch=line[i]
        if quote:
            out.append(ch)
            if escape: escape=False
            elif ch=="\\": escape=True
            elif ch=='"': quote=False
            i+=1; continue
        if ch=='"':
            quote=True; out.append(ch); i+=1; continue
        if ch=="#":
            out.append(line[i:]); break
        match=None
        if ch=="_" or ch.isalpha() or __import__("unicodedata").category(ch).startswith("L"):
            j=i+1
            while j<len(line) and (line[j]=="_" or line[j].isalnum() or __import__("unicodedata").category(line[j]).startswith("M")): j+=1
            word=line[i:j]; match=table.get(word,word); out.append(match); i=j
        elif ch=="،":
            out.append(","); i+=1
        elif ch.isdecimal():
            out.append(str(unicodedata.decimal(ch))); i+=1
        else:
            out.append(ch); i+=1
    return "".join(out)

def lower_indentation_source(source: str, language: str="en", indent_width: int=4) -> LoweredSource:
    if language not in KEYWORDS: raise ValueError("language must be en, bn, or ar")
    if not isinstance(source,str) or not source.strip(): raise GrammarError("Empty source",1)
    if "\t" in source: raise GrammarError("Tabs are forbidden; use spaces",1)
    lines=source.splitlines()
    output=[]; levels=[0]; source_lines=[]; pending_block=None
    for number, raw in enumerate(lines,1):
        if not raw.strip() or raw.lstrip().startswith("#"):
            output.append(raw); source_lines.append(number); continue
        indent=len(raw)-len(raw.lstrip(" "))
        if indent % indent_width: raise GrammarError("Indentation must use multiples of four spaces",number,indent+1)
        level=indent//indent_width
        if pending_block is not None and level != pending_block:
            raise GrammarError("Expected an indented block after block header",number,indent+1)
        if level>levels[-1]+1: raise GrammarError("Unexpected indentation increase",number,indent+1)
        while level<levels[-1]:
            output.append(" "*(levels[-1]*indent_width)+"}")
            source_lines.append(number)
            levels.pop()
        if level>levels[-1]:
            previous = next((item for item in reversed(output)
                             if item.strip() and not item.lstrip().startswith("#")), "")
            if not previous.rstrip().endswith("{"):
                raise GrammarError("Indented block has no block header",number,indent+1)
            levels.append(level)
        if pending_block is not None:
            pending_block=None
        text=_translate(raw.strip(),language)
        if text.endswith(":"):
            header=text[:-1].rstrip()
            if header=="else": text="else {"
            elif header.startswith("if "): text="if ("+header[3:].strip()+") {"
            elif header.startswith("while "): text="while ("+header[6:].strip()+") {"
            elif header.startswith("for "): text=header+" {"
            elif header.startswith("fn "): text=header+" {"
            else: raise GrammarError("Colon block header must be fn, if, else, or while",number,indent+1)
            pending_block=level+1
        output.append(" "*(level*indent_width)+text); source_lines.append(number)
    if pending_block is not None:
        raise GrammarError("Block header has no indented body",len(lines) or 1,1)
    while len(levels)>1:
        output.append(" "*(levels[-1]*indent_width)+"}")
        source_lines.append(len(lines) or 1); levels.pop()
    lowered="\n".join(output)+"\n"
    return LoweredSource(lowered,language,tuple(source_lines),source)

def _const_source_lines(source: str, language: str):
    keyword={"en":"const","bn":"ধ্রুব","ar":"ثابت"}[language]
    return {number for number,line in enumerate(source.splitlines(),1)
            if re.match(r"^\s*"+re.escape(keyword)+r"\s+",line)}

def _check_immutable_bindings(program, source_lines, generated_to_original):
    def walk(statements, scopes):
        local={}
        active=scopes+[local]
        for node in statements:
            if isinstance(node,Let):
                original_line=generated_to_original[node.span.line-1] if node.span and node.span.line <= len(generated_to_original) else -1
                local[node.name]=(original_line in source_lines)
            elif isinstance(node,Assign):
                binding=next((scope[node.name] for scope in reversed(active) if node.name in scope),None)
                if binding is True:
                    raise TypeCheckError(f"Cannot assign to immutable constant {node.name!r}",span=node.span,category="immutability")
            elif isinstance(node,IfStatement):
                walk(node.then_block.statements,active)
                walk(node.else_block.statements,active)
            elif isinstance(node,WhileStatement):
                walk(node.body.statements,active)
            elif isinstance(node,ForStatement):
                loop={}
                if isinstance(node.initializer,Let):
                    original_line=generated_to_original[node.initializer.span.line-1] if node.initializer.span and node.initializer.span.line <= len(generated_to_original) else -1
                    loop[node.initializer.name]=(original_line in source_lines)
                walk(node.body.statements,active+[loop])
                binding=next((scope[node.update.name] for scope in reversed(active+[loop]) if node.update.name in scope),None)
                if binding is True:
                    raise TypeCheckError(f"Cannot assign to immutable constant {node.update.name!r}",span=node.update.span,category="immutability")
    for fn in program.functions:
        walk(fn.body,[{p.name:False for p in fn.parameters}])

def parse_native(source: str, language: str="en"):
    lowered=lower_indentation_source(source,language)
    program=parse_v2(lowered.text)
    const_lines=_const_source_lines(source,language)
    _check_immutable_bindings(program,const_lines,lowered.generated_to_original_line)
    check_program(program)
    return program,lowered

def compile_native(source: str, language: str="en", entry: str|None=None):
    program, mapping=parse_native(source,language)
    return compile_cfg_v2(program,entry=entry),mapping
