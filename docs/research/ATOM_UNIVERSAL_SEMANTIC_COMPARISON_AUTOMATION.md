# ATOM Universal Semantic Comparison Automation
## Research Design Proposal — Mission MX-ATOM-ULSC-001

**Status:** Research proposal; not an implemented compiler/runtime feature  
**Target:** ATOM Language Project  
**Branch:** `research/atom-universal-semantic-comparison-001`  
**Owner authority:** Owner-approved isolated research artifact only

## 1. Purpose

Design an automation pipeline that compares sentences expressing the same intended meaning across languages and across regional, dialectal, grammatical, and stylistic variants. The system must preserve semantic relations even when word order, grammatical subject, topic position, voice, or sentence construction changes.

The objective is not word-for-word translation. It is meaning-preserving analysis and controlled realization in each target language.

## 2. Core invariant: preserve relations, not positions

ATOM must not assume that the first noun is always the subject, that grammatical subject is always the semantic agent, or that grammatical categories in one language map one-to-one onto another.

For each sentence, distinguish at least:

- **Semantic predicate:** the event, state, or relation being expressed.
- **Semantic participants/roles:** who or what performs, experiences, receives, or is characterized by the predicate.
- **Grammatical relations:** subject, object, complement, agreement, case, voice, and language-specific relations.
- **Information structure:** topic, focus, given/new information, emphasis.
- **Language-specific construction:** word order, morphology, particles, copula presence/absence, and ellipsis.
- **Pragmatic context:** speaker intention, register, dialect, and discourse context.

Arabic terms such as *mubtadaʾ* (مبتدأ), *khabar* (خبر), *musnad ilayhi* (مسند إليه), and *musnad* (مسند) must be represented with language- and grammar-specific labels. They are related concepts, but must not be treated as universally interchangeable or mechanically mapped onto English subject/predicate.

## 3. Illustrative contrast

### A. Predicate relation across languages

- Bengali: `আল্লাহ ক্ষমাশীল।`
- Arabic: `اللَّهُ غَفُورٌ`
- English: `Allah is forgiving.`

A candidate semantic representation:

```json
{
  "predicate": "BE_CHARACTERIZED_AS",
  "participants": {
    "entity": {"concept": "ALLAH", "semantic_role": "ENTITY"},
    "attribute": {"concept": "FORGIVING", "semantic_role": "ATTRIBUTE"}
  },
  "polarity": "positive",
  "tense_aspect_mood": {"value": "present", "confidence": "language-dependent"},
  "information_structure": {"topic": "entity", "focus": "attribute"},
  "context_id": "example-characterization-001"
}
```

This is an illustrative proposal, not a frozen ATOM syntax or semantic contract. The Arabic nominal sentence may express the relation without an overt copula; English ordinarily uses one. The Bengali realization has its own conventions. These differences must remain visible in each language analysis.

### B. Word order and voice can change while semantic roles remain

- Active: `Sara read the book.`
- Passive: `The book was read by Sara.`

The grammatical subject changes, but the semantic roles remain:
- `Sara` = READER / AGENT
- `the book` = THEME / READ-ENTITY
- predicate = READ

ATOM must preserve those roles and separately record each sentence's grammatical structure and information focus.

## 4. Automated pipeline

1. **Sentence intake:** store the original sentence, language tag, locale/dialect, source, author or source type, context, and usage rights.
2. **Translation provenance:** store each translation independently with translator/model identity, method, timestamp, confidence, and human-review status. Never label a machine translation "reliable" solely because it was generated.
3. **Language identification:** identify language and, where possible, script, locale, dialect, and register. Allow human correction.
4. **Morphological analysis:** tokenize and analyze lemmas, affixes, inflection, clitics, particles, case, agreement, and relevant grammatical features.
5. **Syntactic analysis:** produce a language-specific dependency/constituency representation; retain original token order and grammatical labels.
6. **Semantic role analysis:** identify predicates, participants, semantic roles, attributes, scope, negation, modality, tense/aspect, and coreference.
7. **Discourse analysis:** identify topic, focus, emphasis, presupposition, and context-sensitive meaning when evidence supports it.
8. **Canonical semantic candidate:** map analyses into a versioned, language-neutral semantic representation while retaining links to every source token and language-specific feature.
9. **Alignment:** compare the semantic candidates across sentences. Do not collapse distinctions when analyses disagree.
10. **Counterexample and ambiguity detection:** flag polysemy, idioms, omitted arguments, scope ambiguity, cultural concepts, dialect mismatches, and uncertain role assignments.
11. **Cross-agent review:** assign separate agents to analyze different languages and have other agents challenge the semantic alignment. Model agreement is not ground truth.
12. **Human validation:** route low-confidence, disputed, culturally sensitive, or high-impact examples to qualified language reviewers.
13. **Test generation:** create positive equivalence tests, near-miss negative tests, word-order permutations, active/passive alternations, and dialect/register cases.
14. **Evidence report:** emit source provenance, parser outputs, semantic graphs, differences, reviewer decisions, confidence, test results, and unresolved issues.

## 5. Comparison and acceptance rules

A sentence pair may be marked:

- **Equivalent:** same relevant proposition and compatible context, with no material semantic loss.
- **Equivalent with pragmatic shift:** core proposition preserved but topic, focus, politeness, emphasis, or register differs.
- **Partially equivalent:** some semantic content overlaps, but a participant, modality, scope, or other meaning component differs.
- **Not equivalent:** predicate or participant relations materially differ.
- **Undetermined:** evidence or context is insufficient.

No single similarity score may determine equivalence. The decision must consider predicate identity, participant-role mapping, polarity, modality, tense/aspect, quantification, scope, reference, context, and pragmatic differences.

## 6. Dataset record requirements

Every example should include:

- stable example ID and dataset version;
- original sentence and language/locale/dialect tags;
- source and rights/provenance metadata;
- independently recorded translation(s);
- morphology and syntax outputs with tool/model versions;
- semantic predicate and participant-role graph;
- language-specific grammatical labels;
- topic/focus and context annotations where known;
- confidence and uncertainty reasons;
- human reviewer identity/qualification where available;
- cross-agent disagreements and resolution;
- expected equivalence class and regression-test ID.

Keep raw source text immutable. Store corrections as versioned annotations rather than silently overwriting originals.

## 7. Agent collaboration protocol

- Each participating agent must begin its first visible mission response with the exact Bengali word `বিসমিল্লাহ`; otherwise mark it `DISQUALIFIED` for this mission.
- Record model/provider identity, version, run ID, task, output hash, and evidence.
- Distinct sessions of the same model do not count as distinct independent models.
- One agent's analysis must be challenged by a different agent; the verifier must check evidence and examples, not merely agree.
- Preserve dissent and uncertainty. Do not manufacture consensus or quorum.
- Never pass model-generated code or data directly into production execution without validation.

## 8. Initial evaluation set

Start with a small, human-reviewed set covering:
- Bengali, Arabic, and English;
- at least one additional language with substantially different word order or morphology;
- active/passive alternation;
- topic-fronting and focus variation;
- nominal sentences with and without overt copula;
- omitted arguments and pro-drop;
- negation, modality, tense/aspect;
- idioms and context-dependent expressions;
- regional/dialectal alternatives within one language.

Expand only after the annotation guide and inter-reviewer agreement are measured.

## 9. Metrics

Track separately:
- language identification accuracy;
- morphological feature accuracy;
- syntactic relation accuracy;
- semantic role assignment precision/recall/F1;
- predicate and participant alignment accuracy;
- equivalence-class precision/recall;
- false-equivalence rate (critical);
- ambiguity detection recall;
- human-review disagreement rate;
- provenance completeness;
- regression stability across model/parser versions.

Do not report one aggregate score without the per-language and per-phenomenon breakdown.

## 10. Safety, scope, and non-goals

This artifact is a research design proposal only. It does not change ATOM grammar, compiler, VM, bytecode, production behavior, or frozen contracts. No merge, release, deployment, or automatic promotion is authorized by this document.

External linguistic datasets and parsers may be used as research references or baselines, but ATOM's semantic representation and language-processing architecture must remain independently specified, versioned, and testable. Dataset licenses and privacy constraints must be checked before ingestion.

## 11. First implementation milestone

Build a read-only research prototype that:
1. accepts a small curated multilingual sentence set;
2. stores source and translation provenance;
3. records language-specific syntax separately;
4. produces a candidate semantic-role graph;
5. compares role/predicate invariants across variants;
6. flags uncertain or contradictory analyses;
7. generates a human-readable comparison report and machine-readable evidence bundle.

Acceptance requires a reproducible run, test fixtures, known counterexamples, per-language results, and independent review. Until then, this proposal is not an implemented capability.

## 12. Central design principle

**ATOM preserves what a sentence means separately from how each language chooses to say it.** Word order and grammatical labels are evidence about meaning, not substitutes for semantic relations.


## 13. Arabic grammar as a first-class language system

Arabic grammar must have full representational space inside ATOM's language architecture. It must not be reduced to English grammatical labels or treated as a thin translation layer.

### 13.1 Important clarification: musnad ilayhi and fāʿil

The intended Arabic term is **فَاعِل (fāʿil)**, not a computer file. In a verbal sentence such as `كَتَبَ زَيْدٌ الدَّرْسَ`, `زَيْدٌ` is the **fāʿil** (فاعل), and it is also the entity about which the verbal predication is made (المسند إليه) in the relevant rhetorical analysis. In a nominal sentence such as `زَيْدٌ قَائِمٌ`, `زَيْدٌ` is the **mubtadaʾ** (مبتدأ), while `قَائِمٌ` is the **khabar** (خبر). The grammatical labels are construction-dependent; ATOM must preserve the exact analysis rather than globally equating fāʿil, mubtadaʾ, grammatical subject, agent, and musnad ilayhi.

### 13.2 Arabic analysis layers

The Arabic adapter/research module must be able to represent, with source-token alignment and uncertainty:

- **Naḥw (النحو):** الجملة الاسمية والجملة الفعلية; مبتدأ وخبر; فعل وفاعل ونائب الفاعل; مفعول به and other objects/complements; اسم كان وخبر كان; اسم إن وخبر إن; إضافة; نعت وعطف وتوكيد وبدل; جار ومجرور; حال وتمييز واستثناء; شرط وجواب الشرط; نفي واستفهام ونداء; تقديم وتأخير; حذف وتقدير; and العامل والمعمول where relevant.
- **Iʿrāb (الإعراب):** رفع، نصب، جر، جزم; overt and estimated case/mood signs; محل الإعراب; البناء; agreement and governing relations.
- **Ṣarf (الصرف):** roots and patterns where applicable; derivation; verb forms; tense/aspect/voice; person, number and gender; inflection; weak/hamzated/geminate forms; and attached pronouns/clitics.
- **Balāghah (البلاغة):** المعاني، البيان، البديع; emphasis, restriction, ellipsis, fronting/postponement, metaphor, metonymy, simile, and rhetorical effects, with context and interpretive confidence.
- **Qirāʾāt and orthographic/recitation variation:** where the research scope and source authority support it, preserve the reading/recitation identifier and do not silently normalize variants.
- **Lexical and contextual interpretation:** root/lemma, polysemy, collocation, idiom, register, classical/modern usage, and dialect distinctions.

This is a research coverage list, not a claim that every category has already been implemented or that all Arabic schools of grammatical analysis agree on one annotation.

### 13.3 No forced one-to-one mapping

ATOM must maintain separate but linked fields for:
1. Arabic grammatical function (e.g. فاعل، مبتدأ، نائب الفاعل);
2. rhetorical predication relation (e.g. مسند إليه، مسند);
3. semantic role (e.g. AGENT، EXPERIENCER، THEME، ATTRIBUTE);
4. discourse role (e.g. TOPIC، FOCUS);
5. surface position and morphological case.

For example, a fāʿil is often an agent in a prototypical active clause, but not every semantic agent is expressed as a fāʿil, and not every fāʿil should be blindly labelled AGENT without examining predicate meaning and construction. Passive constructions, copular/nominal clauses, كان وأخواتها, إن وأخواتها, and fronting/ellipsis must be tested separately.

### 13.4 Arabic-specific acceptance tests

The prototype test set must include:
- `كَتَبَ زَيْدٌ الدَّرْسَ` versus `كُتِبَ الدَّرْسُ` (active/passive role and case changes);
- `زَيْدٌ قَائِمٌ` (mubtadaʾ/khabar and nominal predication);
- `كَانَ زَيْدٌ قَائِمًا` (كان construction and case marking);
- `إِنَّ زَيْدًا قَائِمٌ` (إن construction and case marking);
- fronting/postponement, attached pronouns, omitted arguments, negation, question, condition, and at least one context-sensitive rhetorical example.

Each test must be reviewed by a competent Arabic grammarian. Store variant analyses when legitimate grammatical traditions differ; do not erase disagreement.

## 14. Updated design principle

**ATOM's universal semantic core must be broad enough to preserve every language's own grammar, not narrow enough to force every language into one grammar.** Arabic Naḥw, Ṣarf, Iʿrāb, and Balāghah are first-class research domains within the system. The shared semantic representation connects language analyses; it does not replace them.
