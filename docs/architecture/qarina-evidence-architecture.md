# MX ATOM — Qarina Evidence Architecture (design baseline)

Status: proposed architecture; not implemented or scholarly certified.
Scope: structured research evidence for Qur'anic lexicon, hadith, Arabic lexicography and other knowledge domains.

## 1. Evidence object model
Each assertion is a separate immutable claim. A claim must reference one or more source records and exact locators. A source record includes:
- source class (Qur'an text, qira'at, hadith collection, lexicon, scholarly work, dataset, software test);
- bibliographic identity, edition/version, editor/publisher where applicable;
- exact locator (surah:ayah, hadith number plus edition, volume/page, URL and retrieval time);
- original-language bytes and encoding;
- SHA-256 digest of the captured bytes;
- acquisition method, capture time, custodian and provenance receipt;
- rights/access restrictions and source-quality notes.

A digest proves byte identity against a captured reference; it does not prove authorship, authenticity, correct attribution, scholarly reliability or truth.

## 2. Claim and interpretation layers
Separate the following entities:
1. SourceArtifact — captured primary/secondary source.
2. Passage — exact byte range or stable locator inside the artifact.
3. Lexeme — Arabic surface form, root hypothesis, morphology and grammatical analysis.
4. SenseCandidate — a sourced lexical sense, never an AI-invented unsourced meaning.
5. Qarina — a contextual signal with explicit source, scope, direction, and strength rationale.
6. Claim — a falsifiable statement with supporting and opposing evidence.
7. Review — named reviewer role, credentials/authority scope, decision, rationale and timestamp.
8. DecisionRecord — provisional, disputed, rejected, needs verification, or accepted within a declared scope.

## 3. Evidence rules
- Preserve Qur'anic text and source quotation exactly; never normalize, silently transliterate, rewrite or auto-correct the source bytes.
- Store normalized search/index forms separately and link them to the exact original.
- Qur'an, hadith, lughat, tafsir, fiqh, history and modern scholarship retain distinct source classes and evaluation methods.
- Hadith grading must preserve the actual named scholar's grading and source; the system must not invent a grading.
- Record evidence for and against a claim; do not suppress contradictions.
- AI output is a research proposal, not primary evidence or scholarly authority.
- Repeated copies, mirrors or model repetitions of one source do not count as independent corroboration.
- Unresolved ambiguity stays unresolved; no forced single-sense selection.
- Every transformation records parent artifact, tool/version, parameters and output digest.

## 4. Integrity, authenticity and trust
Use append-only event records, content-addressed artifacts, signed provenance receipts, versioned schemas, independent backups and periodic restore drills. Keys must be managed outside the repository; never commit secrets. A signed receipt authenticates who signed a record only to the extent the key identity and custody are trustworthy. Hashes/signatures do not establish religious truth.

## 5. Review and automation
Automation may:
- detect missing citations, invalid locators, digest mismatch, duplicate source identities, contradictory claims and schema violations;
- reject sequence/schema errors deterministically;
- quarantine unverified imports;
- preserve dissent and create review queues;
- rerun reproducible technical tests.

Automation may not:
- declare a hadith sahih or da'if without a cited qualified grading source;
- issue fatwas or replace qualified scholars;
- convert an AI consensus into truth;
- silently overwrite a source or erase a dissenting record.

## 6. Acceptance tests
- byte-exact round trip;
- digest mismatch rejection;
- duplicate/alias source independence detection;
- missing locator rejection;
- contradictory evidence remains visible;
- source version change creates a new artifact;
- provenance chain replay;
- signature verification and key-rotation test;
- offline restore to an isolated environment;
- role/access isolation and audit-log tamper detection.

## 7. Release gate
No claim of "verified knowledge" unless source identity, locator, provenance, evidence assessment and review scope are explicit. Technical PASS and scholarly validation are separate fields.
