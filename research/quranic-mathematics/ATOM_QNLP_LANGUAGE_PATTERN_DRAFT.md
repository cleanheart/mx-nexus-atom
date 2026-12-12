# ATOM QNLP — Native Language Pattern Draft

**Mission:** MX-ATOM-QNUM-002  
**Status:** Syntax/design proposal only; not yet accepted by the ATOM lexer, parser, compiler, or VM.  
**Parent:** MX-ATOM-ULSC-001 / MX-ATOM-QNUM-001  
**Branch:** `research/atom-semantic-prototype-001`

## 1. Design target

Define a readable, machine-precise ATOM-native language surface for reproducible numerical research over Qur'anic text. This is a proposed ATOM language profile, not a claim that the current compiler can execute these forms.

The profile must express:
- immutable source-corpus identity and text representation;
- explicit orthographic/counting policies;
- selected textual scope;
- typed counting units;
- mathematical operations and hypotheses;
- evidence, provenance, and reproducibility requirements.

The profile must never silently normalize source text or choose a counting convention.

## 2. Proposed source pattern

The following is **illustrative proposed syntax**. Keywords and grammar require lexer/parser design review before implementation.

```atom
research "MX-ATOM-QNUM-002" {
    domain: quranic_text_numerics
    status: exploratory
}

source quran_text {
    corpus: "QURAN-CORPUS-ID"
    edition: "EDITION-AND-PUBLISHER"
    riwayah: "HAFS_AN_ASIM"
    representation: uthmani_rasm
    source_hash: "SHA256:REPLACE_WITH_VERIFIED_HASH"
    immutable: true
}

policy orthography {
    basmalah: explicit_per_surah
    diacritics: exclude
    waqf_marks: exclude
    recitation_marks: exclude
    hamzah_alif: preserve_distinctions
    alif_maqsura: preserve_distinction
    ta_marbuta: preserve_distinction
    normalization: none
}

scope selected_text {
    surahs: all
    ayahs: all
    include_ayah_separators: false
}

count letters_written from quran_text
    using orthography
    as orthographic_letter_count

count unicode_units from quran_text
    using raw_unicode_code_points
    as unicode_code_point_count

count words from quran_text
    using tokenization "ARABIC-TOKENIZER-VERSION"
    as token_count

analyze frequency of words
    within selected_text
    group_by: exact_surface_form
    preserve_source_spans: true

hypothesis "QNUM-HYP-001" {
    claim: "WRITE_A_PRECISE_NUMERICAL_CLAIM_HERE"
    status: preregistered
    count_domain: orthographic_letter_count
    scope: selected_text
    rule_set: orthography
    expected: exact_value(0)
    null_model: "DOCUMENTED_NULL_MODEL"
    multiple_testing: report_search_space
}

verify QNUM-HYP-001 {
    reproduce: independent_run
    require_source_hash: true
    require_rule_set_hash: true
    require_parameters: true
    output: evidence_report
}
```

No placeholder above is a verified corpus identifier, hash, result, or Qur'anic numerical claim.

## 3. Core syntax categories

| Category | Proposed forms | Required semantics |
|---|---|---|
| Research unit | `research "id" { }` | Names a versioned, isolated research program |
| Source | `source name { }` | Immutable corpus identity and provenance |
| Policy | `policy name { }` | Explicit orthography/normalization decisions |
| Scope | `scope name { }` | Surah/ayah ranges and inclusion boundaries |
| Count | `count UNIT from SOURCE using POLICY` | Typed count with a named unit and rule |
| Analyze | `analyze OPERATION ...` | Deterministic analysis over declared inputs |
| Hypothesis | `hypothesis "id" { }` | Preregistered falsifiable claim |
| Verify | `verify ID { }` | Reproduction and evidence requirements |

## 4. Typed count domains

The type system must prevent accidental mixing of unlike units:

- `UnicodeCodePointCount`
- `GraphemeClusterCount`
- `OrthographicLetterCount<PolicyId>`
- `RasmUnitCount<PolicyId>`
- `PhonemeCount<RecitationModelId>`
- `TokenCount<TokenizerId>`
- `MorphemeCount<MorphologyModelId>`
- `LemmaCount<LexiconId>`
- `RootCount<RootAnalysisVersion>`
- `AyahCount<NumberingConvention>`
- `SurahCount<CorpusVersion>`

A sum or ratio across incompatible count domains must be a compile-time type error unless an explicit, reviewed conversion is defined. A conversion must never be inferred from a label such as "letter".

## 5. Proposed mathematical operations

The language should support typed operations such as:

```atom
let total_letters: OrthographicLetterCount<"ORTHO-V1">
    = sum(letters_written by surah)

let divisible: Boolean
    = modulo(total_letters.value, 19) == 0

let factors: PrimeFactorization
    = prime_factorize(total_letters.value)
```

These expressions are syntax proposals. The example divisor is merely an arithmetic demonstration, not an assertion about the Qur'an.

Operations must define overflow behavior, integer width, ordering, null/missing-data behavior, and deterministic serialization. Arbitrary precision may be required for aggregate counts.

## 6. Grammar sketch (EBNF-style)

```ebnf
program          = research_decl, source_decl, { policy_decl | scope_decl
                  | count_decl | analysis_decl | hypothesis_decl | verify_decl } ;
research_decl    = "research", string, "{", research_fields, "}" ;
source_decl      = "source", identifier, "{", source_fields, "}" ;
policy_decl      = "policy", identifier, "{", policy_fields, "}" ;
scope_decl       = "scope", identifier, "{", scope_fields, "}" ;
count_decl       = "count", unit, "from", identifier, "using", identifier,
                  "as", identifier ;
analysis_decl    = "analyze", identifier, "of", expression, analysis_fields ;
hypothesis_decl  = "hypothesis", string, "{", hypothesis_fields, "}" ;
verify_decl      = "verify", identifier, "{", verify_fields, "}" ;
unit             = identifier ;
expression       = identifier | string | integer | call | member_access ;
```

This is an incomplete grammar sketch, not an implementation-ready complete grammar. It deliberately leaves expression precedence, comments, escaping, error recovery, block termination, and type syntax for a formal grammar review.

## 7. Mandatory static checks

The compiler/profile checker must reject:
1. missing source hash or unspecified source edition for a reproducibility run;
2. unspecified riwāyah/qirā'ah where the selected corpus requires it;
3. unspecified text representation;
4. ambiguous or implicit normalization;
5. count operations without a declared count domain;
6. incompatible arithmetic between count-domain types;
7. hypotheses without exact scope, rules, and expected outcome;
8. claims marked confirmed without reproducible evidence;
9. output reports that omit parameters or source/rule hashes.

## 8. Runtime and evidence model

A run produces an immutable manifest containing:
- source corpus ID and source hash;
- language profile and syntax version;
- all policy, tokenizer, morphology, and scope IDs and hashes;
- compiler/runtime build IDs;
- operation graph and exact parameters;
- deterministic outputs;
- evidence state and independent replication references.

The research runtime is read-only with respect to source corpora. It may create derived indexes and reports, but must never rewrite the canonical source.

## 9. Implementation stages

1. **Language design:** settle names, tokenization, formal grammar, type rules, diagnostics.
2. **Parser prototype:** parse declarations into an AST; no numeric claims.
3. **Static checker:** enforce explicit source/policy/scope/count types.
4. **Deterministic evaluator:** implement counts and arithmetic over test fixtures.
5. **Corpus adapter:** add verified corpus only after licensing, source, and domain review.
6. **Independent replication:** separate implementation or reviewer reproduces selected results.

Each stage requires focused tests, regression tests, exact commit SHA, and evidence artifacts.

## 10. Non-goals and boundaries

- This proposal does not encode Qur'anic revelation as a programming language.
- It does not claim a hidden code, miracle, divisor, or numerical pattern has been established.
- It does not authorize changing ATOM's production lexer/parser/compiler/VM or Frozen MXBC.
- It does not authorize merging this draft or promoting it to a stable language specification.
- No model-generated annotation is authoritative without provenance and qualified review.
