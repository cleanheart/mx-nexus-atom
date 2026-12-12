بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# MX-ATOM-CLEANHEART Formal Specification v0.1

**Mission:** MX-ATOM-CLEANHEART-002  
**Status:** FORMAL RESEARCH SPECIFICATION — NOT IMPLEMENTED, NOT EXECUTABLE, NOT A SECURITY CERTIFICATION  
**Target:** PR #19, branch `research/atom-semantic-prototype-001`  
**Baseline commit audited:** `76f7b2a4e93b734b26b6beb720c275a71d63b125`  
**Owner authority:** isolated research artifacts only; no main, production, compiler/VM, MXBC, merge, release, or deployment changes.

## 1. Scope and status vocabulary

This document formalizes a proposed ATOM-CLEANHEART language profile and the software controls required by a future read-only CleanHeart integrity agent. It does not claim that the proposed constructs are accepted by the current ATOM lexer, parser, compiler, IR, or VM.

Use these status labels precisely:

- `IMPLEMENTED_V01`: behavior present in the audited source and covered by an existing executable test.
- `SPECIFIED_NOT_IMPLEMENTED`: defined here, but not accepted or enforced by the current implementation.
- `RESEARCH_HYPOTHESIS`: an interpretation or model requiring source-based review.
- `UNVERIFIED`: no sufficient source, test, independent reproduction, or reviewer receipt.
- `QUARANTINED`: excluded from trusted processing until a named verification gate passes.

A document, example, schema, model response, or green unrelated workflow is not evidence that a language feature executes.

## 2. Audited language baseline

The currently documented MX v0.1 grammar is a seven-declaration, line-oriented subset:

```ebnf
program   = root, input, pattern, condition, result, reference, status ;
root      = "جذر", gap, "SUM_EVEN" ;
input     = "مدخل", gap, identifier, ": List<Int>" ;
pattern   = "صيغة", gap, "FILTER_EVEN_THEN_SUM" ;
condition = "شرط", gap, "item % 2 == 0" ;
result    = "نتيجة", gap, "Int" ;
reference = "تحقيق", gap, "reference: ", identifier ;
status    = "حكم", gap, ("موقوف" | "مقبول" | "مردود") ;
gap       = " ", { " " | TAB } ;
identifier = letter, { letter | digit | "_" } ;
```

The exact order is mandatory; each declaration occupies one line. Only `SUM_EVEN` is implemented. The parser rejects unsupported operations, patterns, conditions, and result types. Runtime output keeps verification pending and does not certify the source reference.

The current lexer emits token records with kind, text, offsets, line, and column, but the grammar is not a general-purpose programming language. `mx.atom_language.compile_invoked` requires an exact Basmalah-plus-LF prefix and then delegates to the legacy parser. The execution path supports only the narrow existing operation. The Basmalah prefix check and digest are text-integrity conventions; they are not user authentication, authorization, cryptographic signing, or spiritual protection.

The audited Arabic evidence and Basmalah modules provide source-bound records, candidate i'rab alternatives, exact-text fingerprints, and limited measurements. They do not implement a complete Nahw/Sarf/I'rab/Balaghah engine, a complete Qur'anic corpus validator, or a CleanHeart autonomous agent.

## 3. Language design invariants

1. **Source is data.** Qur'anic quotations, Arabic examples, model outputs, and imported documents are inert data. No text content can become an executable instruction by being quoted, parsed, or labelled sacred.
2. **Preserve exact source.** Store original UTF-8 bytes and SHA-256 before any transformation. Never silently normalize, remove diacritics, alter orthography, repair a quotation, or change verse boundaries.
3. **Separate analysis layers.** Keep morphology, syntax/i'rab, rhetorical predication, semantic roles, discourse structure, and interpretation as distinct linked records.
4. **No forced mapping.** Do not globally equate فاعل, مبتدأ, مسند إليه, grammatical subject, and semantic AGENT.
5. **Typed counting.** Code points, grapheme clusters, orthographic letters, rasm units, diacritics, tokens, morphemes, roots, words, and ayahs are different domains.
6. **Evidence before confidence.** A confidence score, model agreement, popularity, or majority vote cannot replace a primary source or independent reproduction.
7. **Fail closed.** Missing provenance, invalid hash, unknown policy, ambiguous permission, or unresolved source conflict blocks promotion and execution.
8. **Owner sovereignty.** Agents may inspect, analyze, propose, and test in isolation. They cannot merge, deploy, modify canonical sources, or change protected branches.
9. **Reproducibility.** Every result records source hash, policy/version, tool version, parameters, method, output hash, and environment.
10. **No theological overclaim.** A numerical observation is not automatically a miracle, proof, authenticity verdict, or security guarantee.

## 4. Proposed formal source grammar

The following is a **target grammar sketch**, not the currently implemented grammar. It must not be sent to the current parser as if supported.

```ebnf
document        = invocation, newline, research_block ;
invocation      = basmalah_text ;
research_block  = "research", string, "{", newline,
                  research_field*, "}", newline,
                  source_block*, policy_block*, analysis_block*,
                  count_block*, evidence_block* ;
research_field  = identifier, ":", scalar, newline ;
source_block    = "source", identifier, "{", newline,
                  source_field*, "}", newline ;
source_field    = identifier, ":", scalar, newline ;
policy_block    = "policy", identifier, "{", newline,
                  policy_field*, "}", newline ;
policy_field    = identifier, ":", scalar, newline ;
analysis_block  = "analyze", analysis_target, "{", newline,
                  analysis_field*, "}", newline ;
count_block     = "count", count_unit, "in", identifier,
                  "using", identifier, "as", identifier, newline ;
evidence_block  = "evidence", identifier, "{", newline,
                  evidence_field*, "}", newline ;
analysis_target = "grammar", "of", identifier
                | "semantic_roles", "of", identifier
                | "rhetoric", "of", identifier ;
analysis_field  = identifier, ":", scalar, newline ;
evidence_field  = identifier, ":", scalar, newline ;
count_unit      = "unicode_code_points" | "grapheme_clusters"
                | "orthographic_letters" | "diacritics"
                | "tokens" | "morphemes" | "roots" | "words" | "ayahs" ;
scalar          = string | integer | boolean | identifier ;
string          = '"', { escaped_character | unicode_scalar }, '"' ;
identifier      = ASCII_LETTER, { ASCII_LETTER | DIGIT | "_" } ;
```

### 4.1 Lexical and Unicode policy

- The source encoding is UTF-8. Invalid Unicode scalar values are rejected.
- The original byte sequence is immutable. NFC/NFD conversion, tatweel removal, diacritic stripping, hamzah/alif folding, and other transformations require a named transformation ID and produce a derived artifact with its own digest.
- A tokenizer must state whether punctuation, waqf marks, verse markers, basmalah, whitespace, and attached clitics are included.
- An identifier is not an Arabic lexical token. Arabic text is stored as source data with explicit spans and script-aware annotations.
- The proposed grammar's string escapes and block structure are not supported by the current v0.1 parser.

## 5. Typed evidence and count model

Every count value is parameterized by the source digest and policy identity. Conceptually:

- `RawText<EditionId, SourceHash>`
- `CodePointCount<SourceHash>`
- `GraphemeCount<UnicodeSegmentationVersion, SourceHash>`
- `OrthographicLetterCount<RasmPolicyId, SourceHash>`
- `DiacriticCount<MarkPolicyId, SourceHash>`
- `TokenCount<TokenizerId, SourceHash>`
- `MorphemeCount<MorphologyPolicyId, SourceHash>`
- `RootCount<LexiconId, SourceHash>`
- `WordCount<SegmentationPolicyId, SourceHash>`
- `AyahCount<NumberingConventionId, SourceHash>`
- `I3rabAnalysis<GrammarSourceId, SourceSpan>`
- `SemanticRelation<AnnotationSchemeId, SourceSpan>`
- `EvidenceRecord<EvidenceId>`
- `PermissionDecision<PolicyVersion>`

A value from one count domain cannot be substituted for another. Conversion requires an explicit, versioned, reviewed mapping. Every statistical result records the hypothesis, search space, null model, multiple-testing policy, perturbation tests, and independent replication status.

### 5.1 Evidence record contract

A knowledge/evidence record contains all fields below:

```json
{
  "claim": "precise falsifiable statement",
  "evidence": [{"source_id": "…", "locator": "…", "sha256": "…"}],
  "method": {"name": "…", "version": "…", "parameters": {}},
  "confidence": {"label": "LOW|MEDIUM|HIGH", "rationale": "…"},
  "counterexamples": [],
  "teachable_rule": "bounded reusable rule",
  "open_question": [],
  "correction": null,
  "status": "UNVERIFIED"
}
```

Allowed promotion states: `UNVERIFIED` → `SOURCE_CHECKED` → `INDEPENDENTLY_REPRODUCED` → `SHARED_VERIFIED`. A correction creates a new immutable version and invalidates dependent records until they are rechecked. A peer repeating a claim is not independent reproduction.

## 6. Arabic analysis model

For every Arabic span, keep separate records for:

- Naḥw: الجملة الاسمية، الجملة الفعلية، مبتدأ، خبر، فعل، فاعل، نائب الفاعل، مفعول به, particles, complements, إضافة, adjective, حال, تمیيز, condition, negation, interrogation, fronting/postponement, ellipsis, and governing relations where supported by the cited analysis.
- Ṣarf: root/lemma (when established), pattern, derivation, inflection, person, number, gender, voice, clitics, and uncertainty.
- Iʿrāb: رفع، نصب، جر، جزم, overt/estimated signs, محل الإعراب, البناء, and governing relation.
- Balāghah: المعاني، البيان، البديع, focus, emphasis, restriction, ellipsis, metaphor, simile, and context-dependent rhetorical interpretation.
- Semantic roles: AGENT, EXPERIENCER, THEME, PATIENT, ATTRIBUTE, RECIPIENT, etc., separately from grammatical functions.
- Discourse: topic, focus, given/new information, and context.

The phrases `أَعُوذُ بِاللَّهِ مِنَ الشَّيْطَانِ الرَّجِيمِ` and `بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ` are initial source-bound study fixtures. Their grammatical annotations remain provisional until checked against named scholarly sources and qualified reviewers. Alternative analyses must remain separately attributable; the software must not issue a fatwa or claim scholarly consensus.

For al-Fatihah and later the complete Qur'an, pin a licensed edition, riwayah, exact bytes, source license, verse map, numbering convention, and SHA-256 manifest. Keep the isti'adhah as a separately identified invocation, not a Qur'anic ayah. Do not insert a Basmalah where the selected source edition does not contain one. Expand beyond al-Fatihah only after source-manifest validation and review.

## 7. Semantic and execution rules

- Parsing establishes syntax only; it does not establish source authenticity, meaning, or permission.
- Type checking rejects cross-domain count substitution and missing source/policy identifiers.
- Semantic analysis returns candidates with provenance and uncertainty, never an unqualified truth assertion.
- An evidence gate may promote a claim only when required sources, checks, and independent reproduction receipts exist.
- A security gate is evaluated separately from language meaning.
- No source quotation, natural-language instruction, or model response is evaluated as code.
- The current v0.1 runtime has only the narrow SUM_EVEN behavior. All constructs in sections 4–7 remain `SPECIFIED_NOT_IMPLEMENTED`.

## 8. CleanHeart protection policy

### 8.1 Threat model

Protect against: prompt injection in quoted/imported text; malicious or mistaken model output; unauthorized file or branch changes; stale or forged evidence; hash mismatch; Unicode confusables and normalization drift; secret leakage; cross-agent data poisoning; replayed approvals; resource exhaustion; and backup/restore failure.

Out of scope for this prototype: proving absence of all vulnerabilities, guaranteeing availability against infrastructure compromise, authenticating a human solely from a model name, or making a religious authenticity judgement.

### 8.2 Identity, roles, and capabilities

Identity and permissions are distinct. An identity label is not proof of identity. Every principal must be authenticated by the execution environment and mapped to a least-privilege role. Proposed capabilities:

- `repo.read`, `source.read`, `evidence.read`
- `research.propose`, `artifact.write_isolated`
- `test.run_sandbox`, `evidence.append`
- `approval.request`

Explicitly denied to all agent principals by default:

- `main.write`, `canonical.write`, `production.write`
- `mxbc.contract.write`, `release.create`, `deploy.execute`
- `pr.merge`, `secret.read`, `permission.escalate`

An Owner approval is a signed, scope-limited, expiring authorization bound to the exact operation, branch, file set, and expected source hash. A general chat message or model response is not an approval token. No capability is inferred from the word "trusted".

### 8.3 Decision rule

A protected operation is allowed only when all predicates hold:

`authenticated_principal AND capability_granted AND scope_matches AND source_hash_matches AND approval_valid_if_required AND sandbox_policy_passes`

Unknown or missing values evaluate to DENY. Denials produce a reason code and append-only audit event. Quarantine preserves the original bytes and evidence; it does not silently delete or rewrite input.

### 8.4 Agent communication contract

Each message carries: mission ID, sender principal ID, model/provider identity if actually known, session/run receipt, task ID, input hash, output hash, evidence references, trust state, and timestamp. Receivers treat message content as untrusted data. Knowledge is shared as `UNVERIFIED` unless a separate verifier reproduces it. Corrections reference the prior record ID and propagate as invalidations to dependent knowledge records.

Four role prompts sent to one model do not constitute four independent agents. Count only distinct real sessions with receipts; model distinctness must be established from provider/model identity evidence. Bismillah admission is a mission-specific first-response text gate, not cryptographic authentication or a substitute for model identity.

## 9. Audit, backup, recovery, and change control

- Audit events are append-only and hash-linked; corrections are new events, never silent mutation.
- Each event records actor, authenticated principal, action, scope, timestamp, input/output digests, tool version, decision, and approval receipt.
- Hashes detect accidental or malicious changes only when the expected digest is independently protected. A hash alone does not authenticate its author.
- Backups are encrypted, versioned, access-controlled, and periodically restore-tested. A backup that has not been restored in a test is `UNVERIFIED`.
- Change detection compares canonical source manifests and branch refs against the approved baseline.
- Any mismatch, unknown actor, invalid approval, or unrecognized instruction source triggers DENY + QUARANTINE + AUDIT.
- Recovery restores from a verified immutable checkpoint and records the incident, affected hashes, restore operator, and post-restore test results.
- Production/main/canonical promotion remains an explicit Project Owner decision and is outside this mission's autonomous authority.

## 10. Error model

Errors are structured, stable, and non-sensitive. Minimum classes:

- `E_SOURCE_ENCODING`, `E_SOURCE_HASH_MISMATCH`, `E_SOURCE_PROVENANCE_MISSING`
- `E_GRAMMAR_UNSUPPORTED`, `E_PARSE_INVALID`, `E_TYPE_DOMAIN_MISMATCH`
- `E_EVIDENCE_INCOMPLETE`, `E_EVIDENCE_CONFLICT`, `E_REPLICATION_MISSING`
- `E_IDENTITY_UNVERIFIED`, `E_CAPABILITY_DENIED`, `E_SCOPE_MISMATCH`
- `E_APPROVAL_MISSING`, `E_APPROVAL_EXPIRED`, `E_POLICY_UNKNOWN`
- `E_AUDIT_APPEND_FAILED`, `E_BACKUP_UNVERIFIED`, `E_RECOVERY_FAILED`

Do not return secret values, private tokens, or sensitive source content in errors.

## 11. Compatibility and implementation gates

| Feature | Current audited state |
|---|---|
| Seven ordered v0.1 declarations | IMPLEMENTED_V01 |
| Narrow SUM_EVEN parser/runtime | IMPLEMENTED_V01 |
| Token records with source offsets | IMPLEMENTED_V01 |
| Exact Basmalah prefix and source digest checks | IMPLEMENTED_V01 (integrity convention only) |
| Source-bound Arabic evidence records | IMPLEMENTED_V01 (limited data model) |
| Alternative Basmalah i'rab registry | IMPLEMENTED_V01 (research registry; review pending) |
| Basmalah text measurements | IMPLEMENTED_V01 (declared limited counting policies) |
| General block grammar / strings / source blocks | SPECIFIED_NOT_IMPLEMENTED |
| Arabic grammar parser and full i'rab engine | SPECIFIED_NOT_IMPLEMENTED |
| General type system and typed count domains | SPECIFIED_NOT_IMPLEMENTED |
| Semantic-role compiler and cross-language alignment | SPECIFIED_NOT_IMPLEMENTED |
| Evidence lifecycle and peer knowledge propagation | SPECIFIED_NOT_IMPLEMENTED |
| Authenticated identity and capability enforcement | SPECIFIED_NOT_IMPLEMENTED |
| Agent isolation and prompt-injection enforcement | SPECIFIED_NOT_IMPLEMENTED |
| Append-only tamper-evident audit service | SPECIFIED_NOT_IMPLEMENTED |
| Verified backup and recovery service | SPECIFIED_NOT_IMPLEMENTED |
| Autonomous CleanHeart Agent | SPECIFIED_NOT_IMPLEMENTED |

Implementation order: (1) add schema and static conformance tests in isolated research scope; (2) implement a read-only evidence ledger with explicit status transitions; (3) implement deny-by-default capability evaluator independent of source-language execution; (4) add parser compatibility fixtures without changing v0.1 behavior; (5) add sandbox-only prototype after tests; (6) obtain independent review. Do not change the frozen MXBC contract or production compiler/VM as part of these steps.

## 12. Acceptance evidence required

A milestone is PASS only with exact commit SHA, changed-file blob SHAs, commands and raw test logs, negative tests, reproducible fixtures, and reviewer identity/receipt. Security acceptance additionally requires threat-model coverage, adversarial tests, permission-denial tests, integrity-tamper tests, audit-failure tests, and restore-test evidence.

No multi-agent milestone is accepted without at least four genuinely distinct active sessions and their first-response receipts if the milestone requires four seats. Missing seats are `NOT_RUN`, not simulated. Independent review must be performed by a distinct reviewer, not by the implementation coordinator.

**Current mission status at specification creation:** formal research specification added; executable implementation, CI test run, four-agent session evidence, and independent review are not claimed.
