# ATOM Qur'anic Text Numerical Analysis — Research Specification

**Mission:** MX-ATOM-QNUM-001  
**Status:** Research design only; no numerical-pattern claim is validated by this document.  
**Parent:** MX-ATOM-ULSC-PROTOTYPE-001

## 1. Objective

Define a reproducible ATOM research layer for examining numerical properties of the Qur'anic text: surah/ayah structure, words, letters, orthographic forms, repeated tokens, roots, positions, and explicitly defined mathematical relations.

The system must distinguish observations about a declared text representation from theological interpretation. It must not assume in advance that a chosen number pattern exists.

## 2. Source-text integrity

Every analysis run MUST identify and preserve:

- exact source corpus, publisher/editor, edition, retrieval date, and cryptographic hash;
- riwāyah/qirā'ah and the specific textual representation used;
- Uthmani rasm versus imla'i/normalized spelling;
- whether basmalah is included in a count and how it is treated for each surah;
- ayah numbering convention and treatment of verse separators;
- treatment of diacritics, shaddah, madd signs, hamzah forms, alif variants, alif maqṣūrah, tā' marbūṭah, and orthographic symbols;
- whether waqf/recitation marks and decorative Unicode marks are excluded;
- tokenization and segmentation rules, including attached conjunctions, prepositions, articles, and pronouns.

Raw source text is immutable. Normalized forms are derived views with versioned transformation rules. Never overwrite the source with normalized text.

## 3. Separate count domains

ATOM MUST NOT collapse these into one generic 'letter count':

1. **Unicode code points:** raw encoded characters.
2. **Grapheme clusters:** user-perceived written units.
3. **Orthographic letters:** letters under a declared Arabic orthography policy.
4. **Rasm units:** letter skeleton under a declared rasm policy.
5. **Phonological units:** sounds/segments, only when a documented recitation/transcription model is selected.
6. **Tokens/words:** under a declared tokenization policy.
7. **Morphemes/clitics:** segmentation under a declared morphological analysis.
8. **Lemmas and roots:** lexical/morphological counts, with analyzer and review provenance.
9. **Ayahs and surahs:** canonical structural units under a declared numbering convention.

A result must name its count domain and rule-set ID.

## 4. Mathematical analysis operations

Supported exploratory operations may include:

- frequency and distribution tables;
- positional indexes and interval/distance analysis;
- sums, differences, ratios, divisibility, prime factorization;
- repeated-pattern and sequence analysis;
- symmetry and structural comparison;
- correlations and statistical tests, with assumptions and multiple-testing controls;
- comparison across surahs, ayahs, sections, and declared corpus subsets.

Every result must include the exact input scope, algorithm, parameters, software version, output, and reproducibility metadata.

## 5. Hypothesis discipline

Each proposed numerical pattern MUST be registered before confirmatory testing with:

- hypothesis ID and precise claim;
- corpus and text representation;
- counting domain and normalization/tokenization rules;
- inclusion/exclusion rules (including basmalah and verse markers);
- expected result and acceptable tolerance;
- test statistic and null model, where applicable;
- alternative explanations and known degrees of freedom;
- independent replication plan.

Exploratory findings must be labelled exploratory. If many numbers, ranges, spellings, subsets, or counting rules are tried, report the search space and correct for multiple comparisons where appropriate. Do not select only successful variants and present them as a pre-specified result.

## 6. Evidence labels

Use only these states:

- **RAW_OBSERVATION:** directly reproducible count or structural fact under a named rule-set.
- **REPLICATED_RESULT:** independently reproduced from the same declared source and rules.
- **ROBUST_RESULT:** remains stable under pre-declared reasonable alternative representations.
- **EXPLORATORY_PATTERN:** discovered after searching; hypothesis not independently confirmed.
- **UNSUPPORTED_CLAIM:** cannot be reproduced or depends on undocumented choices.
- **INTERPRETATION:** theological, literary, or philosophical meaning proposed by a human author; not a numerical measurement.

A mathematical pattern does not by itself prove a theological conclusion. Conversely, the research engine must not suppress a reproducible observation because its interpretation is disputed.

## 7. Machine-readable record contract

Each analysis record should contain:

- `record_id`, `surah`, `ayah`, and source span;
- `source_corpus_id`, `source_hash`, `qiraah_or_riwayah`;
- `text_representation` and `count_domain`;
- `normalization_rule_id`, `tokenization_rule_id`, `morphology_model_id`;
- `included_units`, `excluded_units`, and explicit boundary decisions;
- `operation`, `parameters`, `result`, and `evidence_state`;
- `provenance`, reviewer notes, and reproducibility artifact hashes.

Missing or disputed metadata must produce UNDETERMINED, not an inferred default.

## 8. Required adversarial tests

Before any result can be called robust, test whether it changes when:

- Uthmani and imla'i representations are compared;
- diacritics and recitation marks are included/excluded;
- hamzah/alif and alif maqṣūrah policies vary;
- basmalah inclusion policy changes;
- verse numbering or boundary conventions differ;
- attached clitics are counted as part of a word or separately;
- Unicode code points are confused with Arabic letters;
- alternative accepted readings are represented;
- one surah or a subset is omitted;
- an analyst searches many candidate numbers and reports only a match.

## 9. Human review

Arabic orthography, rasm, qirā'āt, morphology, and verse-boundary decisions require qualified domain review. Disagreements must be stored as attributed alternative annotations, not silently flattened.

## 10. Safety and project boundaries

This is a read-only research specification. It authorizes no changes to ATOM compiler, VM, MXBC, production data, or main branch. No PR merge, release, or deployment is implied. A numerical claim is not validated until its source, rule-set, tests, independent replication, and evidence artifacts are available.
