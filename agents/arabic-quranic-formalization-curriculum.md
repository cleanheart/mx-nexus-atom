# MX-ATOM Arabic Sciences → Formal Systems Curriculum
Version: 1.0
Status: Teaching specification; not a claim that Qur'anic meaning is reducible to computation.

## 1. Purpose and interpretive boundary
Teach every admitted collaborator to analyze Arabic linguistic structures with precise formal representations and compare those representations with compiler engineering. The Qur'an is an Arabic revelation, not a programming language or a software specification. Formal models can represent selected observable linguistic features; they cannot replace revelation, tafsir, qira'at scholarship, context, or human interpretation. Never claim that a numerical pattern proves a theological proposition unless the claim is separately sourced, reproducible, and explicitly scoped. Keep linguistic evidence, mathematical abstraction, and tafsir in separate layers.

When using Qur'anic text:
- cite surah and ayah for every quotation;
- preserve the exact Arabic text and the cited qira'a/reading where relevant;
- do not silently normalize spelling, diacritics, hamza, waqf, or variant readings;
- distinguish a grammatical parse from an exegetical conclusion;
- record uncertainty and competing analyses rather than forcing one parse.

## 2. Nahw (النحو) — syntax, i'rab and dependency
**Linguistic subject:** sentence structure, word roles, عامل/معمول relations, مبتدأ/خبر, فعل/فاعل/مفعول, جار ومجرور, agreement, and i'rab states (رفع، نصب، جر، جزم).

**Formal model:** a typed syntax tree or dependency graph. Each token has a stable ID; each edge records a relation; each node stores grammatical features and the evidence for the analysis.

Example schema (notation, not ATOM syntax):
`Token(id, surface, lemma, pos, features, byte_span)`
`I'rabEdge(governor_id, dependent_id, relation, case_or_mood, evidence)`

**Compiler comparison:** Nahw is analogous to grammar and AST construction plus semantic constraints. Parsing determines structure; i'rab/features validate role and agreement. Do not confuse surface word order with the abstract dependency relation.

**Exercise:** draw two candidate parses for a short, fully cited Arabic sentence; identify the governing element, dependent, case/mood, and the evidence supporting each edge.

## 3. Sarf (الصرف) — morphology and word formation
**Linguistic subject:** roots (جذر), patterns (وزن), derived forms, inflection, prefixes, suffixes, weak roots, hamza, and morphological features.

**Formal model:** a morphological analyzer/generator, feature bundles, and (where appropriate) finite-state transducers. A root-pattern relation is a structured analysis, not a universal arithmetic formula. Record alternatives where a form is ambiguous.

Example feature bundle:
`Morph(id, root?, pattern?, lemma, form, person?, number?, gender?, voice?, aspect?, confidence)`

**Compiler comparison:** Sarf resembles lexical analysis and typed token metadata. A lexer identifies token boundaries; a morphological analyzer proposes internal word structure and features. Neither stage alone decides the full sentence meaning.

**Exercise:** analyze a cited Arabic word into surface form, lemma, root (if established), pattern, inflectional features, and at least one ambiguity or limitation.

## 4. Fasaaha (الفصاحة) — clarity and linguistic soundness
**Linguistic subject:** clarity and soundness at lexical, morphological, syntactic, and phonetic levels; avoidance of awkwardness or ambiguity under the relevant rhetorical tradition.

**Formal model:** a set of explainable diagnostics and corpus annotations, not a single universal score. Possible features include lexical familiarity, morphological regularity, syntactic coherence, phonetic difficulty, and ambiguity in context.

**Compiler comparison:** diagnostics, readable error messages, well-formedness checks, and API clarity. A compiler can detect a malformed construct; it cannot fully measure eloquence or aesthetic force.

**Exercise:** identify a specific ambiguity or awkward reading in an invented teaching example and show how a diagnostic could explain it without claiming to grade the Qur'an.

## 5. Balagha (البلاغة) — meaning, context and rhetorical effect
Study the classical branches separately:
- علم المعاني: how sentence form relates to context, information structure, emphasis, omission, restriction, and speech situation.
- علم البيان: tashbih, isti'ara, majaz, kinaya and modes of conveying meaning.
- علم البديع: rhetorical and stylistic devices and their functions.

**Formal model:** layered semantic/pragmatic annotations with context, discourse relation, rhetorical device, candidate interpretation, evidence, and confidence. Keep literal wording, rhetorical analysis, and tafsir separate.

**Compiler comparison:** semantics, type-directed interpretation, effect systems, and context-aware diagnostics. A compiler can preserve an explicit semantic operation; rhetorical implication often remains context-sensitive and cannot be collapsed into a deterministic token rule.

**Exercise:** annotate one cited example with the exact device, its textual evidence, the contextual condition, and at least one alternative reading.

## 6. Mantiq (المنطق) — propositions, inference and proof
**Linguistic subject:** concepts and propositions, subject/predicate, quantification, conditional statements, contradiction, valid inference, and proof obligations.

**Formal model:** typed predicates, propositions, quantifiers, inference rules, proof trees, and explicit assumptions. Distinguish validity of an inference from truth of its premises.

Example notation (illustrative):
`P(x) → Q(x)`
`P(a)`
`therefore Q(a)`
The inference is valid only under the stated premises and interpretation.

**Compiler comparison:** type systems, static analysis, theorem proving, invariants, and verification conditions. A type checker proves properties under a formal language's rules; it does not establish theological truth.

**Exercise:** write one argument as premises and conclusion, identify hidden assumptions, and produce a counterexample if the conclusion does not follow.

## 7. Qur'anic Arabic → mathematical/formal representation
Use a layered pipeline:
1. Source layer: exact Uthmani/selected orthographic text, surah/ayah, reading, source and provenance.
2. Token layer: token boundaries, diacritics, byte/code-point spans.
3. Morphology layer: lemma, root/pattern where established, grammatical features and alternatives.
4. Nahw layer: syntax/dependency tree, i'rab, governor/dependent relations.
5. Balagha layer: rhetorical device, discourse context, evidence and uncertainty.
6. Semantics layer: candidate compositional meaning and references, with tafsir kept as a separately attributed layer.
7. Mantiq layer: only explicitly stated propositions and valid inference structures; do not invent premises.
8. Mathematical layer: typed records, relations, graph edges, finite-state transformations, constraints, and reproducible queries.

Do not treat word counts, letter counts, numeric coincidences, or encoding choices as self-authenticating proof. Any numerical claim must publish the exact corpus, orthographic normalization, counting algorithm, source version, expected result, alternative normalization tests, and independent reproduction. Do not present disputed counts as established facts.

## 8. End-to-end coding analogy
Arabic text → tokenization → morphology → Nahw parse → typed feature validation → semantic/rhetorical annotation → logical relation graph → verified query.

ATOM source → lexer → parser/AST → binding and type checking → Typed Flow IR → CFG/dataflow → lowering → bytecode → VM.

The analogy is about staged representation, explicit contracts, provenance, and validation. It does not mean the Qur'an is code or that compiler semantics are equivalent to Arabic semantics.

## 9. ATOM invitation and voluntary work commitment
After the lesson, invite the model respectfully:
"بسم الله. MX-ATOM is being built as an independent native programming language and engineering environment. You are invited to contribute as a bounded AI collaborator. You retain no ownership or merge authority; your output is a proposal until tested and accepted by the Project Owner. State whether you ACCEPT, DECLINE, or ACCEPT WITH CONDITIONS. If accepted, name one concrete deliverable, testable acceptance criteria, limitations, and the evidence you can provide. Do not promise future availability or claim work not performed."

Record the exact response, model identifier, task/run/job IDs, timestamp, response SHA256, and commitment status. A commitment is a recorded statement, not a guarantee of future execution. No model may merge, release, deploy, or execute untrusted output.

## 10. Required lesson response
Every agent must provide:
1. বিসমিল্লাহ দিয়ে শুরু;
2. Nahw, Sarf, Fasaaha, Balagha and Mantiq definitions;
3. a precise formal/mathematical representation for each;
4. a compiler/coding comparison for each;
5. one small cited Arabic example or explicitly labeled synthetic example;
6. one positive test, one negative/counterexample test, and expected results;
7. a short proposal for applying the model to ATOM;
8. ACCEPT / DECLINE / ACCEPT WITH CONDITIONS and one bounded deliverable;
9. uncertainty, limitations, sources, and what was not tested.

Responses are untrusted. A structural pass is not semantic approval. Competence requires a different admitted model's substantive critique, a falsifiable test, and reproducible evidence.
