بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# ATOM v0.1 Compiler Compatibility Audit

**Mission:** MX-ATOM-CLEANHEART-002  
**Audited PR head:** 7cc15fa3b1f5de89efce62efb083a3f5675196c6  
**Expected historical checkpoint:** 76f7b2a4e93b734b26b6beb720c275a71d63b125  
**Branch:** research/atom-semantic-prototype-001  
**Status:** SOURCE AUDIT COMPLETE; EXECUTION RE-RUN NOT AVAILABLE IN THIS CONNECTED SESSION

## 1. Repository state

PR #19 is OPEN, DRAFT, and unmerged. Its current head is 7cc15fa3b1f5de89efce62efb083a3f5675196c6, not the expected historical checkpoint. The current head commit message is "docs(cleanheart): formalize protection language specification". The PR currently reports seven changed files. No workflow run or commit status was returned for this head during this audit.

The expected checkpoint 76f7b2a4e93b734b26b6beb720c275a71d63b125 is retained as historical baseline metadata, not treated as the current head.

## 2. Actual v0.1 implementation

Source files inspected:

- `mx/lexer.py`: token scanner, token kinds, source offsets, line/column, NFC check, source length bound, restricted Arabic/ASCII token pattern.
- `mx/native.py`: line-oriented parser and the only currently accepted operation.
- `mx/ir.py`: typed bootstrap IR with Operation.SUM_EVEN, List<Int> input and Int result.
- `mx/semantics.py`: execution semantics (implementation file exists; inspect and test before changing).
- `mx/atom_language.py`: exact Basmalah + LF prefix check, then delegates to legacy parser; source SHA-256 is attached and revalidated before execution.
- `mx/sacred_protocol.py`: exact source fingerprint and a narrow Unicode-codepoint measurement; it is not an authentication or religious-verification system.

### Implemented subset

The parser accepts exactly seven ordered declarations:

1. `جذر SUM_EVEN`
2. `مدخل <ASCII_identifier>: List<Int>`
3. `صيغة FILTER_EVEN_THEN_SUM`
4. `شرط item % 2 == 0`
5. `نتيجة Int`
6. `تحقيق reference: <ASCII_identifier>`
7. `حكم موقوف|مقبول|مردود`

The current parser fails closed for unsupported root, pattern, condition, result type, and input type. The runtime's supported behavior is the even-integer filter followed by sum. The runtime does not certify the external reference; its trace marks verification pending.

### Not implemented as a general language

The audited code does not establish a general-purpose compiler pipeline for the proposed CleanHeart block syntax. The repository has a lexer and a narrow parser/typed IR path, but this audit did not find evidence of a general AST schema, general type checker, full compiler front end, or general-purpose VM supporting the proposed EBNF. Existing `MXProgram` and `AtomIR` are narrow bootstrap structures, not proof of the proposed language profile.

## 3. Compatibility matrix

| Feature | v0.1 status | Decision |
|---|---|---|
| UTF-8 source input | Partial | Python string encoded to UTF-8 for digest; lexer enforces NFC |
| ASCII identifiers | Implemented, restricted | Only regex-defined identifiers |
| Arabic keyword tokens | Implemented, fixed set | Not arbitrary Arabic identifiers |
| Arabic source quotations | Partial | Arabic-range tokens are scanned; proposed multi-line block/string syntax is unsupported |
| Seven-declaration grammar | Implemented | Exact order and exact supported values |
| General EBNF in CleanHeart draft | Not implemented | Specification only; do not pass to parser |
| General AST | Not evidenced | Narrow MXProgram/AtomIR only |
| General type system | Not implemented | List<Int> to Int for SUM_EVEN only |
| Evidence schema validation | Not implemented by compiler | Add independent schema contract and tests |
| Permission/approval controller | Not evidenced in runtime | Architecture requirement only |
| Qur'anic source corpus validation | Not implemented | Existing source fingerprint utility is not a corpus validator |
| General CleanHeart autonomous agent | Not implemented | Design/specification only |
| General VM/runtime compatibility | Not established | Existing narrow evaluator only |

## 4. Arabic and Unicode safety findings

The current lexer requires NFC input and rejects most Unicode categories beginning with C or Z except permitted whitespace. It scans Arabic-range characters U+0600–U+06FF as token runs. This is not sufficient to represent all Arabic-script combining marks and Qur'anic annotation characters across Unicode blocks as a general Arabic text parser. Source quotation integrity must therefore use the exact source string/UTF-8 bytes independently of lexer tokenization.

Do not route full Qur'anic source text through the current token grammar as executable source. Store it as inert, immutable data and analyze it with a separately versioned Unicode-aware corpus layer.

The exact Basmalah prefix check is a text-format gate only. It does not authenticate a user, authorize an action, sign a source, or provide spiritual/software protection.

## 5. Proposed CleanHeart syntax

The block syntax in `MX_ATOM_CLEANHEART_FORMAL_SPEC_V0_1.md` and `ATOM_CLEANHEART_PROTECTION_LANGUAGE_AGENT_DRAFT.md` remains `SPECIFIED_NOT_IMPLEMENTED`. Its EBNF is a target design, not an accepted grammar. Do not claim compilation or execution of that syntax until a new parser and compatibility tests are implemented in a separately approved milestone.

## 6. Micro-program acceptance boundary

The only safe compatibility candidate for a v0.1 execution check is the repository's existing `mx.native.EXAMPLE`, optionally prefixed by the exact invocation expected by `mx.atom_language.compile_invoked`. Existing tests specify the input [1, 2, 4] and expected result 6.

This is a test of the existing SUM_EVEN bootstrap operation only. It is not execution of the proposed CleanHeart grammar, an Arabic grammar engine, a Qur'anic analysis program, or a CleanHeart Agent.

## 7. Test and evidence status

The source tree contains unit tests for lexer behavior, parser integration, IR, execution gates, Basmalah integrity, Arabic evidence records, and source stores. These are test source files, not evidence that tests passed at the current audited head.

The GitHub connector returned no commit status entries and no workflow runs for the current head. This session does not expose a repository shell or workflow-dispatch action, so a fresh test execution could not be initiated here. Do not mark the current test suite PASS based solely on the existence of test files.

## 8. Required next implementation sequence

1. Add and validate a versioned evidence-record JSON Schema.
2. Add focused tests for the evidence record contract, exact Arabic source preservation, and the distinction between current supported syntax and proposed unsupported syntax.
3. Provide a repository CI workflow that runs the full unittest suite on PR updates; trigger it from a trusted base-branch workflow or run it in a repository execution environment.
4. Implement the CleanHeart grammar only after the AST, type rules, diagnostics, and source-span model are specified together.
5. Implement permission checks as a separate capability gate; do not let a parsed claim or model output grant permissions.
6. Pin a licensed Qur'anic edition and riwayah before corpus-level work.
7. Obtain real independent Arabic, compiler, mathematics, and security review receipts. Role prompts in one coordinator session do not count as independent agents.

## 9. Decision

**Compatibility decision:** Existing v0.1 supports only the narrow seven-declaration SUM_EVEN program. The proposed CleanHeart syntax is not compatible and is not executable.

**Security decision:** Source-integrity utilities are useful limited controls; no complete CleanHeart security agent or approval controller is evidenced.

**Release decision:** Keep PR #19 DRAFT and unmerged. No canonical freeze, compiler/VM/MXBC change, release, or deployment is authorized.
