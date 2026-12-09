# ATOM Language Roadmap

**Mission:** MX-ATOM-LANGUAGE-MISSION-001  
**Status:** Draft roadmap; additive to v0.1 and v0.2.

## North Star

Build one ATOM semantic core, several explicit language frontends, a verifiable compiler pipeline, a bounded reference VM, and ultimately a self-hosted/native ATOM toolchain. AI systems are optional collaborators; they are not prerequisites for ordinary engineering progress.

## Current baseline

- v0.1: narrow Arabic-labelled SUM_EVEN source-to-MXBC v1 vertical slice.
- v0.2: Unicode scanner, recursive-descent/Pratt parser, immutable AST, Int/Bool type checker, stack IR, CFG compiler/verifier, MXBC v2 codec and bounded VM.
- Compatibility: v0.1 and MXBC v1 remain separate from additive v0.2/v2 work.
- Gaps: complete multilingual frontends, stable source-span policy, String and collections, modules, native code generation, self-hosting.

## Phases and gates

### Phase 0 — Baseline preservation and design (current)
Deliverables: language design specification, grammar draft, executable and proposed examples, discovery report, implementation plan, roadmap.
Acceptance: source audit complete; no v0.1/MXBC v1 source or contract changes; every claimed existing feature linked to code/tests.

### Phase 1 — Lexer and grammar hardening
- Unicode identifier profile L/M/N and NFC conformance.
- Explicit reserved-word table and language mode.
- Stable token/source-span coordinate contract.
- Mandatory or explicitly optional statement separators decided.
- Lexer negative corpus: bidi controls, confusables, invalid normalization, malformed strings, overlong source, unusual whitespace.
Acceptance: lexer/parser tests pass on Bengali, Arabic and Latin identifiers; no change to v0.1.

### Phase 2 — Canonical AST and semantic core
- Freeze node meanings and canonical AST serialization.
- Name resolution, scope, type checking, definite-return and effect checking.
- Add semantic digest that excludes source spans and frontend spelling.
Acceptance: deterministic AST/typed-IR digests and negative tests.

### Phase 3 — Reference frontend and execution slice
- Complete reference grammar for the agreed core.
- Keep CFG lowering, verifier, MXBC v2 and VM in lockstep.
- Make the CLI a tested frontend to the same compiler API.
Acceptance: source → AST → typed CFG → verified MXBC → VM result, with reproducible evidence.

### Phase 4 — Bangla frontend
- Bengali keyword and diagnostic map.
- Bengali identifiers including dependent vowel signs.
- Paired English/Bangla equivalence fixtures.
Acceptance: semantic IR equivalence and matching runtime behavior.

### Phase 5 — Arabic frontend
- Arabic keyword and diagnostic map.
- Arabic identifiers with harakat/combining marks.
- RTL editor/display tests; logical token order remains unchanged.
- Bidi spoofing and mixed-script adversarial corpus.
Acceptance: semantic IR equivalence and matching runtime behavior.

### Phase 6 — Mixed frontend
- Explicit token-level language mixing rules.
- Collision/ambiguity analysis across reserved-word sets.
- No automatic prose translation or ambiguous keyword resolution.
Acceptance: all accepted mixed examples map to one canonical AST.

### Phase 7 — Types, data and modules
- String and Byte with exact encoding and memory semantics.
- Bounded List<T>, Array<T>, Record, Enum, Option<T>, Result<T,E>.
- Modules, import graph, package identity, lockfile, deterministic builds.
Acceptance: ownership, ABI, serialization, error and resource semantics specified before implementation.

### Phase 8 — Runtime and native backend
- Define memory/ownership model and effect/capability model.
- Differential tests between reference VM and native code.
- x86-64 Linux first; AArch64 Linux second.
- ABI, object format, relocation, unwind, debug metadata and linker contract.
Acceptance: native execution matches reference VM for all golden vectors and traps.

### Phase 9 — Self-hosting
- Implement ATOM compiler source in ATOM.
- Bootstrap compile, second-generation compile, reproducibility comparison.
- Differential conformance and adversarial tests.
Acceptance: clean independent bootstrap builds and semantic equivalence; no Python dependency for compiling the declared self-hosted subset.

## Release gates

No stable language version, production promotion, MXBC contract change, merge, release or deployment without Project Owner approval and exact-commit evidence. A phase is not complete because a document exists; it is complete only when its executable acceptance suite passes.
