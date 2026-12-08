# MX-ATOM P0-010 S1A — Independent parser review

**Mission:** `MX-ATOM-P0-010-S1A-INDEPENDENT-REVIEW`  
**Recommendation: ACCEPT (S1A parser fix only).** No blocking parser correctness findings or observed valid-source regressions. This is not Owner acceptance or merger authorization, and does not accept the full P0-010 mission, change MXBC 2.0, or close String folding work.

## Reviewed revision and complete diff

- Implementation branch: `mission/atom-parser-s1a-p0-010`
- Exact reviewed HEAD: `6cec568c534fc29d1d63b684010b93094a08d271`
- Exact base and merge-base: `a3f2ca382c31e10b2793b927e277d8729c82476f`
- [Pinned comparison](https://github.com/cleanheart/mx-nexus-atom/compare/a3f2ca382c31e10b2793b927e277d8729c82476f...6cec568c534fc29d1d63b684010b93094a08d271): three commits ahead, zero behind. Comparing expected SHA to the actual branch ref returned identical. The comparison lists exactly the two authorized files.
- Independently fetched both versions of each file, matched Git blob SHA-1, reconstructed and read the complete unified diff. SHA-256 of the reconstructed diff (labels `base/<path>`, `head/<path>`): `71c90d4e83f83a6647858b8c056d610bb00542acbecc180709412641f9597834`.

| Path | Base blob → HEAD blob | Full diff counts |
|---|---|---:|
| `mx/parser_v2.py` | `4b09ebabaccf8506996e2d06f21aa8984b3207cc` → `c91df9cc5033a299b7d952d2dc222db2b3edc1f1` | +12 / −5 |
| `tests/test_for_loop_p010.py` | `161dc1474dd35f353126dd5a777969464d799992` → `b80b4c927f41c6bb4eb8680699f4f051bff4076b` | +37 / −1 |

External dependencies were staged only to execute the approved tests. No lexer, compiler, VM or other file was treated as an additional changed review target.

## Static review

- [Symbol inventory](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L18-L18) and [accept/expect](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L61-L71): structural services now require both token kind and exact spelling. Expected punctuation uses SYMBOL; structural words use IDENT. A failed match does not advance; `expect` keeps the rejected token's original span.
- [separator scan](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L85-L88), [statement dispatch/lookahead](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L145-L158), [Pratt infix and unary prefix](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L220-L237): all direct structural `.text` checks are gated by kind. Remaining spelling reads concern already typed tokens or their semantic payload. The IDENT checks for declarations/Bool and literal selection remain distinct ([mx/parser_v2.py](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L73-L78), [mx/parser_v2.py](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L243-L267)).
- [formals](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L106-L124), [for header](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L165-L199), [call actuals](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L254-L263): punctuation routes through kind-aware helpers. AST shape/scoping and for control-flow implementation were not changed. [span conversion](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L35-L51) itself is unchanged; LF/CRLF Unicode span checks below independently exercise it.

## CI verification (GitHub, not independent execution)

[Run #236](https://github.com/cleanheart/mx-nexus-atom/actions/runs/48065818630), [compiler job and raw log](https://github.com/cleanheart/mx-nexus-atom/actions/runs/48065818630/job/147475438362), job ID `147475438362`. Exact-SHA push workflow lookup returned SUCCESS; both raw checkout and the end-of-job revision record name `6cec568c534fc29d1d63b684010b93094a08d271`. Linux x86_64, CPython 3.11.18. Full `python -m unittest discover -s tests -v`: **477 OK**. Focused `python -m unittest tests.test_for_loop_p010 -v`: **23 OK**. Focused is an overlapping subset; counts are not additive. CI scope/result do not alone establish S1A correctness.

## Independent test evidence

Isolated source export (29 fetched blobs matched), Linux x86_64 kernel 6.18.64 / glibc 2.41, CPython 3.12.16. `head/` holds exact HEAD source/tests and fixtures; `base/` holds exact base copies of the two changed files. The Appendix loads the base parser against unchanged HEAD dependencies and runs source/AST-only comparisons. Run from the parent of those directories:

```sh
export PYTHONPATH="$PWD/head" PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
python3 -m unittest discover -s head/tests -p test_for_loop_p010.py -v
python3 -m unittest discover -s head/tests -p test_language_v2.py -v
python3 -m unittest discover -s head/tests -p test_string_constant_folding_p007.py -v
python3 -m unittest discover -s head/tests -p test_source_scope_p0_004.py -v
python3 evidence/probes.py
```

| Independently executed | Actual |
|---|---:|
| P0-010 focused | 23/23 OK |
| ATOM language v0.2 | 17/17 OK |
| String constant folding p007 | 14/14 OK |
| Source scope and spans p0-004 | 12/12 OK |
| Supplemental source cases (appendix) | 14/14 valid HEAD; 18/18 negative HEAD rejected; all assertions passed |

Of 14 positive HEAD cases, 10 had identical ASTs on base; four valid strings newly parsed correctly: punctuation comparison, operator-spelling concatenation, standalone quoted opener, and standalone quoted equals. The initial harness incorrectly expected every valid HEAD case also to parse on base; it stopped on the base rejecting the valid punctuation comparison. Revised test explicitly records base rejection only for the string cases. The base accepted all eight quoted header variants (four positions × two line endings); HEAD rejected all eight and reported the exact quoted token. The other ten negatives cover both comma contexts, keywords, separators, assignment lookahead, unary/infix operator tokens, grouping, and missing header semicolon. For parameter and argument commas the half-open byte span matched the quoted comma. These are intentionally tiny grammar controls, not runtime bytecode-conformance probes.

Each rejected header below contains NFC `café`. Full syntax error spans from actual output (byte ranges half-open, line/columns 1-indexed):

| Quoted token position | Line | Columns | LF bytes | CRLF bytes |
|---|---:|---|---|---|
| Opening parenthesis | 2 | [7,10) | [25,28) | [26,29) |
| First semicolon | 2 | [24,27) | [43,46) | [44,47) |
| Second semicolon | 2 | [32,35) | [52,55) | [53,56) |
| Closing parenthesis | 2 | [45,48) | [67,70) | [68,71) |

Probe log SHA-256 `d16d7061b799f1a023337b0354503fcb8bccfa128ce0f09ce031c0939bffdb2f`. Script SHA-256 `ffc1887d891d91bee5387412bf6df8d8ad0bfb9c83cf01c40440584a6303377e` (UTF-8, LF, as executed). Four independent scoped agent slots: token-kind audit, grammar audit, span audit and CI/evidence audit. Coordinator executed the independent tests above; agents did not separately run test suites.

## Findings and limits

| ID | Severity | Finding / disposition |
|---|---|---|
| S1A-01 | LOW | Repo coverage at [direct helper and String positive tests](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/tests/test_for_loop_p010.py#L226-L240) confirms helpers, but does not individually pin full header/formal/argument punctuation variants. [span test](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/tests/test_for_loop_p010.py#L242-L260) covers downstream TypeCheckError start with multiline Unicode, not the full same-line quoted-token ParseError. The independent appendix covers these contexts. Recommend eventually adding representative grammar/span cases to permanent tests in a separately approved change. Not a product correctness blocker. |
| S1A-02 | INFO | [Local symbol inventory](https://github.com/cleanheart/mx-nexus-atom/blob/6cec568c534fc29d1d63b684010b93094a08d271/mx/parser_v2.py#L18-L18) currently agrees with the existing lexer interface, and all current helper callers are covered. Future punctuation must keep this duplicated inventory synchronized; explicit-kind helpers or a shared definition can be considered separately. No observed current regression. |
| S1A-03 | INFO | Some previously misclassified invalid sources now raise a different diagnostic at an earlier token. The new tests require correct token location for the delimiter contexts, not legacy error strings for malformed operator/keyword usages. |

No CRITICAL/HIGH/MEDIUM findings. No independent full repository rerun (full suite evidence is CI); no new profile, exhaustive Unicode normalization across scripts, or CR-only guarantee claimed. Valid String content here means parser/AST acceptance; the existing loop folding issue is separate. Running the focused loop tests does not change frozen MXBC contract or establish frozen cyclic artifact compliance.

## Appendix: exact temporary probe source

Save below as `evidence/probes.py` with one trailing LF. It is review documentation, not product source.

```python
import importlib.util, pathlib, platform, sys
from mx import parser_v2 as head
base_path=pathlib.Path(__file__).resolve().parents[1]/"base"/"mx"/"parser_v2.py"
spec=importlib.util.spec_from_file_location("mx._review_base_parser",base_path)
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
valid={
 "for-counted":"fn main() -> Int { let s: Int = 0; for (let i: Int = 0; i < 3; i = i + 1) { s = s + i }; return s }",
 "assign-while":"fn main() -> Int { let i: Int = 0; while (i < 2) { i = i + 1 }; return i }",
 "function-and-call-commas":"fn add(a: Int, b: Int) -> Int { return a + b }\nfn main() -> Int { return add(1, 2) }",
 "real-infix-unary-group":"fn main() -> Int { return -(1 + 2) * +3 }",
 "actual-if-keywords":"fn main() -> Bool { if (true) { return false } else { return true } }",
 "string-punct-comparison":'fn main() -> Bool { return "(" == ")" }',
 "string-arithmetic-spellings":'fn main() -> Bool { return "+" + "-" == "+-" }',
 **{"string-content-"+x:f'fn main() -> String {{ return "{x}" }}' for x in ["(",")",";",",","return","true","="]},
}
bad={
 "for-open":'for "(" let café: Int=0; café<1; café=café+1) {}',
 "for-semicolon-one":'for (let café: Int=0 ";" café<1; café=café+1) {}',
 "for-semicolon-two":'for (let café: Int=0; café<1 ";" café=café+1) {}',
 "for-close":'for (let café: Int=0; café<1; café=café+1 ")" {}',
}
other={
 "parameter-comma":'fn add(a: Int "," b: Int) -> Int { return a }',
 "argument-comma":'fn add(a: Int,b: Int) -> Int { return a }\nfn main() -> Int { return add(1 "," 2) }',
 "top-level-keyword":'"fn" main() -> Int { return 1 }',
 "statement-keyword":'fn main() -> Int { "return" 1 }',
 "statement-separator":'fn main() -> Int { let a: Int = 1 ";" return a }',
 "assignment-lookahead":'fn main() -> Int { let a: Int = 1; a "=" 2; return a }',
 "infix-operator":'fn main() -> Int { return 1 "+" 2 }',
 "prefix-operator":'fn main() -> Int { return "-" 2 }',
 "group-open":'fn main() -> Int { return "(" 2) }',
 "missing-header-semicolon":'fn main() -> Int { for (let i: Int=0 i<1; i=i+1) {} return 0 }',
}
print("ENV",sys.version.replace("\n"," "),platform.platform())
eq, corrected=0,0
for tag,s in valid.items():
    a=head.parse_v2(s)
    try:
        b=base.parse_v2(s)
    except base.ParseError as e:
        assert tag.startswith("string-"),tag
        corrected+=1
        print("VALID_HEAD_BASE_REJECT",tag,str(e))
    else:
        assert a==b,tag
        eq+=1
        print("VALID_EQUAL",tag)
    if tag.startswith("string-content-"): assert a.functions[0].body[0].value.value==tag.removeprefix("string-content-")
accepts=0
for nl in ("\n","\r\n"):
    for tag,h in bad.items():
        line="  "+h
        s=nl.join(["fn main() -> Int {",line,"  return 0","}"])
        try: base.parse_v2(s)
        except base.ParseError: pass
        else: accepts+=1
        col=line.index('"')+1
        idx=s.index('"')
        exp=(len(s[:idx].encode()),len(s[:idx+3].encode()),2,col,2,col+3)
        try: head.parse_v2(s)
        except head.ParseError as e:
            z=e.span
            got=(z.start_offset,z.end_offset,z.line,z.column,z.end_line,z.end_column)
            assert got==exp,(tag,got,exp)
            assert "^^^" in e.format_diagnostic()
            print("QUOTED_HEADER_REJECT",repr(nl),tag,got)
        else: raise AssertionError(tag)
assert accepts==8,accepts
for tag,s in other.items():
    try: head.parse_v2(s)
    except head.ParseError as e:
        if tag.endswith("comma"):
            i=s.index('"')
            assert (e.span.start_offset,e.span.end_offset)==(len(s[:i].encode()),len(s[:i+3].encode()))
        print("NEGATIVE_REJECT",tag,str(e))
    else: raise AssertionError(tag)
print("SUMMARY",len(valid),"valid HEAD;",eq,"AST equal;",corrected,"BASE rejected;",8+len(other),"HEAD negatives rejected;",accepts,"BASE quoted headers accepted")
```
