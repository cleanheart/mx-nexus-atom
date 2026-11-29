"""MX Native Language v0.1: a narrow, safe, explainable prototype.
Arabic labels are surface syntax; execution semantics are MX-defined.
No eval, exec, imports or external API calls.
"""
from __future__ import annotations
from dataclasses import dataclass
import re
from .lexer import lex, LexError

KEYS=("جذر","مدخل","صيغة","شرط","نتيجة","تحقيق","حكم")
SAFE_IDENT=re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z")
MAX_SOURCE=4096

class MXError(ValueError): pass

@dataclass(frozen=True)
class MXProgram:
    root: str
    input_name: str
    input_type: str
    pattern: str
    condition: str
    result_type: str
    reference: str
    status: str
    source: str

def parse(source: str) -> MXProgram:
    try:
        tokens = lex(source)
    except LexError as exc:
        raise MXError(str(exc)) from exc
    rows = []
    row = []
    for token in tokens:
        if token.kind in ("NEWLINE", "EOF"):
            if row:
                rows.append(row)
                row = []
        else:
            row.append(token)
    if len(rows) != len(KEYS):
        raise MXError(f"Expected exactly {len(KEYS)} declarations")
    fields = {}
    for expected, row in zip(KEYS, rows):
        head = row[0]
        if head.kind != "KEYWORD" or head.text != expected or len(row) < 2:
            raise MXError(f"Expected declaration: {expected}")
        gap = source[head.end:row[1].start]
        if not gap.startswith(" ") or any(c not in " \t" for c in gap):
            raise MXError(f"Expected declaration separator: {expected}")
        fields[expected] = source[row[1].start:row[-1].end]
    input_match=re.fullmatch(r"([A-Za-z][A-Za-z0-9_]*): (List<Int>)",fields["مدخل"])
    if input_match is None: raise MXError("Only named List<Int> input supported")
    if not SAFE_IDENT.fullmatch(fields["جذر"]): raise MXError("Invalid root identifier")
    if not SAFE_IDENT.fullmatch(fields["صيغة"]): raise MXError("Invalid pattern identifier")
    reference=fields["تحقيق"]
    if not reference.startswith("reference: ") or not SAFE_IDENT.fullmatch(reference[11:]):
        raise MXError("Expected verification reference identifier")
    if fields["حكم"] not in {"موقوف","مقبول","مردود"}: raise MXError("Unknown status")
    if fields["جذر"]!="SUM_EVEN" or fields["صيغة"]!="FILTER_EVEN_THEN_SUM":
        raise MXError("Unsupported operation/pattern; fail closed")
    if fields["شرط"]!="item % 2 == 0" or fields["نتيجة"]!="Int":
        raise MXError("Unsupported condition/result type; fail closed")
    return MXProgram(fields["جذر"],input_match.group(1),input_match.group(2),
        fields["صيغة"],fields["شرط"],fields["نتيجة"],reference[11:],
        fields["حكم"],source)

def execute(program: MXProgram, values: list[int]) -> dict:
    from .ir import lower, Operation
    ir = lower(program)
    if type(values) is not list or len(values)>10000 or any(type(x) is not int or abs(x)>10**15 for x in values):
        raise MXError("Input must be a bounded List<Int> (bool forbidden)")
    if ir.operation is not Operation.SUM_EVEN:
        raise MXError("Unsupported execution")
    selected=[x for x in values if x%2==0]
    result=sum(selected)
    return {
        "result":result,
        "trace":[
            {"stage":"جذر","rule":"SUM_EVEN","meaning":"sum the even integers"},
            {"stage":"صيغة","rule":program.pattern,"input_count":len(values)},
            {"stage":"شرط","rule":program.condition,"selected":selected},
            {"stage":"نتيجة","type":"Int","value":result},
            {"stage":"تحقيق","reference":ir.reference,"status":"UNVERIFIED_EXTERNAL_REFERENCE"},
            {"stage":"حكم","status":"موقوف","reason":"runtime output does not certify independent verification"},
        ]
    }

EXAMPLE="""جذر SUM_EVEN
مدخل values: List<Int>
صيغة FILTER_EVEN_THEN_SUM
شرط item % 2 == 0
نتيجة Int
تحقيق reference: EVEN_SUM_SPEC_V1
حكم موقوف"""
