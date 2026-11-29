"""MX Native Language v0.1: a narrow, safe, explainable prototype.
Arabic labels are surface syntax; execution semantics are MX-defined.
No eval, exec, imports or external API calls.
"""
from __future__ import annotations
from dataclasses import dataclass
import re
import unicodedata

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
    if not isinstance(source,str) or not source or len(source)>MAX_SOURCE:
        raise MXError("Source must contain between 1 and 4096 characters")
    if unicodedata.normalize("NFC",source)!=source:
        raise MXError("Source must use NFC Unicode normalization")
    # MX v0.1 lexical boundary: only LF/CRLF, ASCII space and tab.
    source_lines = source.replace("\r\n", "\n")
    for index, char in enumerate(source_lines):
        if char in "\n\t ":
            continue
        if unicodedata.category(char)[0] in {"C", "Z"}:
            raise MXError(f"Forbidden source character U+{ord(char):04X} at offset {index}")
    lines=[x.strip(" \t") for x in source_lines.split("\n")
           if x.strip(" \t") and not x.lstrip(" \t").startswith("#")]
    if len(lines)!=len(KEYS): raise MXError(f"Expected exactly {len(KEYS)} declarations")
    fields={}
    for expected,line in zip(KEYS,lines):
        head,sep,value=line.partition(" ")
        if head!=expected or not sep or not value.strip(): raise MXError(f"Expected declaration: {expected}")
        fields[expected]=value.strip()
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
    if type(values) is not list or len(values)>10000 or any(type(x) is not int or abs(x)>10**15 for x in values):
        raise MXError("Input must be a bounded List<Int> (bool forbidden)")
    if program.root!="SUM_EVEN" or program.pattern!="FILTER_EVEN_THEN_SUM":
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
            {"stage":"تحقيق","reference":program.reference,"status":"UNVERIFIED_EXTERNAL_REFERENCE"},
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
