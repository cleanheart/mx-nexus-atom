بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# ATOM v0.1 Compiler Compatibility Audit — Reconciled

**Original mission:** MX-ATOM-CLEANHEART-002  
**Reconciliation mission:** MX-ATOM-CLEANHEART-003  
**Branch:** `research/atom-semantic-prototype-001`  
**PR:** #19 — OPEN, DRAFT, unmerged  
**Pre-reconciliation HEAD audited:** `7588a37cd1f2c1376cc95eb23eeb9062c9255d27`  
**PR changed-file count at that exact baseline:** 11  
**Expected historical checkpoint:** `76f7b2a4e93b734b26b6beb720c275a71d63b125`  
**Reconciliation note:** the expected checkpoint is a historical commit, not the PR head at the time of this audit.

## 1. Repository state reconciliation

The previous version of this audit incorrectly labelled `7cc15fa3b1f5de89efce62efb083a3f5675196c6` as the audited head and stated seven changed files. Those values were stale.

The correct PR #19 baseline at the start of MX-ATOM-CLEANHEART-003 was:

- HEAD: `7588a37cd1f2c1376cc95eb23eeb9062c9255d27`
- PR changed files: 11
- PR state: OPEN
- Draft: true
- Merged: false
- Base: `main`
- Branch: `research/atom-semantic-prototype-001`

The PR changed-file count and HEAD are time-specific. Later commits in this mission increase the changed-file count and move HEAD; see the MX-ATOM-CLEANHEART-003 verification record and current PR metadata for the final values.

## 2. Actual v0.1 implementation inspected

Source files inspected at the audited baseline:

- `mx/lexer.py`: token scanner, token kinds, source offsets, line/column, NFC check, source length bound, restricted Arabic/ASCII token pattern.
- `mx/native.py`: line-oriented parser and the only currently accepted operation.
- `mx/ir.py`: typed bootstrap IR with `Operation.SUM_EVEN`, `List<Int>` input and `Int` result.
- `mx/semantics.py`: deterministic even-integer filter and sum, bounded input checks.
- `mx/atom_language.py`: exact Basmalah + LF prefix check, delegates to the narrow parser, records source SHA-256 and recompiles the exact source before execution.
- `mx/sacred_protocol.py`: exact source fingerprint and a narrow Unicode-codepoint measurement; not authentication, authorization, or religious verification.

### Implemented subset

The parser accepts exactly seven ordered declarations:

1. `جذر SUM_EVEN`
2. `مدخل <ASCII_identifier>: List<Int>`
3. `صيغة FILTER_EVEN_THEN_SUM`
4. `شرط item % 2 == 0`
5. `نتيجة Int`
6. `تحقيق reference: <ASCII_identifier>`
7. `حكم موقوف|مقبول|مردود`

The runtime supports the even-integer filter followed by sum. Its trace explicitly leaves the external reference unverified.

### Not implemented as a general language

There is no demonstrated general-purpose compiler pipeline for the proposed CleanHeart block syntax. The existing `MXProgram` and `AtomIR` are narrow bootstrap structures, not a general AST or general type system. The proposed EBNF, autonomous CleanHeart Agent, Qur'anic corpus validator, permission controller, and full VM compatibility remain unimplemented.

## 3. Compatibility matrix

| Feature | v0.1 status | Decision |
|---|---|---|
| UTF-8 source digest | Implemented for valid Python strings | Exact byte hash, no source rewrite |
| NFC check | Implemented in lexer/text fingerprint | Rejects non-NFC; does not normalize |
| Arabic keyword tokens | Fixed set only | Not arbitrary Arabic identifiers |
| Seven-declaration grammar | Implemented | Exact order and fixed supported values |
| General CleanHeart EBNF | Not implemented | Specification only |
| General AST | Not evidenced | Narrow `MXProgram` / `AtomIR` |
| General type system | Not implemented | `List<Int>` to `Int` only |
| Evidence JSON Schema validation | External contract only | Must be validated by JSON Schema validator |
| Agent execution receipt | Not previously implemented | Added as a separate schema in mission 003 |
| Qur'anic corpus validation | Not implemented | Corpus admission is a separate workflow |
| Permission/approval controller | Not evidenced in runtime | Architecture requirement only |
| General CleanHeart Agent | Not implemented | Design/specification only |

## 4. Arabic and Unicode boundary

The lexer scans Arabic-range code points U+0600–U+06FF and is not a complete Qur'anic Arabic text parser. It does not cover all Arabic-script combining marks and Qur'anic annotation signs as a general corpus parser. Preserve the source as exact UTF-8 bytes and use a separate versioned corpus layer for analysis. Never execute raw Qur'anic corpus text as ATOM code.

The exact Basmalah prefix check is a document-format gate only. It does not authenticate a user, authorize an action, sign a source, or provide supernatural or complete software protection.

## 5. Test verification boundary

Test source files are not test results. A test is PASS only when a real test runner reports success for an identified commit and the result is traceable to a GitHub Actions run or a reproducible execution log. A missing workflow run/status is BLOCKED, not PASS.

MX-ATOM-CLEANHEART-003 adds real JSON Schema validator cases, Arabic UTF-8/hash cases, current parser rejection cases, agent receipt validation, and a branch-scoped CI workflow. Final results must be taken from the workflow run attached to the exact tested commit.

## 6. Decision

**Compiler compatibility:** only the narrow seven-declaration `SUM_EVEN` bootstrap program is supported. The proposed CleanHeart block syntax remains unsupported and must fail closed.

**Security:** the existing source integrity utilities are limited controls. A complete CleanHeart security agent and approval controller are not evidenced.

**Release boundary:** keep PR #19 DRAFT and unmerged. No main, Production, compiler, VM, MXBC, release, deployment, or canonical freeze changes are authorized.
