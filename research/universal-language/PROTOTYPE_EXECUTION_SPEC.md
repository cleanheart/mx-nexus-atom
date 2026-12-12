# MX-ATOM ULSC Seed Prototype — Execution Specification

**Mission:** MX-ATOM-ULSC-PROTOTYPE-001  
**Status:** Research prototype specification and seed fixtures; not production implementation  
**Parent research:** PR #18, commit `e1b282666c2004907bbf0d51c524ddf4b38eebc8`

## Objective

Build a reproducible, read-only comparator that tests whether sentence variants preserve predicate/participant relations while retaining each language's own morphology, syntax, grammar labels, and information structure.

## Non-negotiable data model

Do not store a single universal "subject" field as the semantic truth. Keep these layers separate:

1. **Surface form:** original text, token sequence, token positions, script, punctuation.
2. **Language-specific grammar:** each language's own syntactic functions and morphology. Arabic includes Naḥw, Ṣarf, Iʿrāb, and Balāghah annotations.
3. **Rhetorical predication:** Musnad (المسند) and Musnad ilayhi (المسند إليه), when the analysis framework supports those labels.
4. **Semantic graph:** predicate plus typed participant roles (AGENT, EXPERIENCER, THEME, PATIENT, RECIPIENT, ATTRIBUTE, LOCATION, etc.).
5. **Discourse/pragmatics:** topic, focus, emphasis, presupposition, register, and context.
6. **Provenance:** source, translator/annotator, model/tool version, timestamp, confidence, reviewer, and rights.

The Arabic grammatical function فاعل (fāʿil) must not be confused with the English word "file". It must also not be globally equated with Musnad ilayhi, grammatical subject, or semantic AGENT. Store the distinct labels and link them only when the specific construction justifies the relation.

## Comparator algorithm

For each sentence:
- preserve the raw source and token order;
- run or import a language-specific morphological and syntactic analysis;
- annotate predicate, participants, semantic roles, polarity, modality, tense/aspect, scope, and reference;
- attach discourse/context annotations separately;
- produce a candidate semantic graph with links back to source spans.

For each pair/group of sentences:
- compare predicate identity and argument-role mappings;
- compare polarity, modality, tense/aspect, quantification, scope, and reference;
- detect missing or additional arguments;
- compare topic/focus and voice separately from proposition identity;
- return one of: EQUIVALENT, EQUIVALENT_WITH_PRAGMATIC_SHIFT, PARTIAL, NOT_EQUIVALENT, UNDETERMINED;
- explain every mismatch and retain uncertainty.

No embedding cosine score or machine translation similarity score may independently establish equivalence.

## Arabic grammar coverage for prototype

The Arabic analysis adapter must preserve:
- الجملة الاسمية / الجملة الفعلية;
- مبتدأ / خبر;
- فعل / فاعل / نائب الفاعل;
- مفعول به and other complements;
- اسم كان / خبر كان;
- اسم إن / خبر إن;
- إضافة، نعت، عطف، توكيد، بدل;
- جار ومجرور، حال، تمييز، استثناء;
- تقديم وتأخير، حذف وتقدير;
- رفع، نصب، جر، جزم, محل الإعراب, البناء;
- roots/patterns, derivation, verb forms, voice, attached pronouns and clitics;
- rhetorical annotations from المعاني، البيان، البديع where context supports them.

These are coverage requirements for research, not a claim that a parser or grammar theory can resolve every disputed analysis automatically. Store competing analyses with attribution where qualified grammarians disagree.

## First automated checks

1. Same predicate and same semantic roles, with different surface word order -> do not mark non-equivalent merely because positions differ.
2. Arabic object-fronting with resumptive pronoun -> preserve object role and separately record topic/focus.
3. Active/passive pair with explicit agent phrase -> preserve semantic roles while recording changed grammatical subject and voice.
4. A passive that omits the agent -> do not hallucinate an explicit agent; classify as partial or context-dependent if compared with an active clause naming the agent.
5. Negation, modality, tense/aspect, scope, or quantifier changes -> detect as semantic mismatch where material.
6. Ambiguous or disputed parse -> UNDETERMINED until sufficient evidence or qualified review.
7. Arabic labels must remain language-specific; no forced one-to-one English mapping.

## First prototype outputs

- machine-readable sentence/analysis records;
- aligned semantic graphs;
- pairwise comparison decision and reason codes;
- source-span mappings;
- unresolved ambiguity queue;
- test report and reproducible run metadata.

## Evidence and quality gate

Before any PASS:
- validate fixture JSON against a declared schema;
- test all expected positive and negative cases;
- include adversarial counterexamples;
- report per-language and per-construction results;
- obtain independent review from a competent Arabic grammarian and relevant Bengali/English reviewers;
- record exact commit SHA and test artifact hashes.

No merge, release, deployment, main-branch changes, compiler/VM changes, or Frozen MXBC changes are authorized by this research task.
