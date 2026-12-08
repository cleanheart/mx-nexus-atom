# MX-ATOM Coding Engineering Curriculum — A to Z

This curriculum is a persistent reference for every admitted MX-ATOM collaborator. Models are not fine-tuned by reading this file; the runner injects the relevant lesson into each task context. Every lesson must be demonstrated with a concrete example, a falsifiable test, and limitations.

## Learning contract
- Teach from first principles; never assume compiler-engineering expertise.
- Explain each concept, then give a small implementation exercise, tests, expected output, and common failure modes.
- Use Python 3.12 only for isolated prototype tooling unless the Owner explicitly authorizes another implementation language. ATOM itself must remain a native language, not a Python/JavaScript DSL.
- Do not claim code was executed unless a recorded test log proves it.
- Never edit main, production compiler/VM, MXBC contracts, or protected mission branches.
- Keep claims, assumptions, test results, and unresolved questions separate.

## Course sequence
1. **Programming foundations:** values, variables, expressions, statements, functions, modules, data structures, errors, deterministic programs, reading diffs.
2. **Software engineering:** Git commits, branches, code ownership, review, reproducible environments, dependency pinning, test-driven development.
3. **Language architecture:** source text → lexer → tokens → parser → AST → binding → type checking → typed IR → CFG → lowering → bytecode → VM.
4. **Lexing:** Unicode source, UTF-8 byte offsets, line/column mapping, LF/CRLF, token boundaries, strings, comments, malformed input.
5. **Grammar and parsing:** EBNF, recursive descent, precedence, associativity, parser recovery, source spans, negative syntax tests.
6. **AST design:** immutable/structured nodes, explicit node kinds, stable source spans, control-transfer nodes, serialization and invariants.
7. **Names and binding:** scopes, symbol tables, shadowing, declaration/use resolution, loop-local bindings, duplicate and unknown names.
8. **Types and semantics:** primitive types, type environments, expression typing, assignment compatibility, Bool conditions, exact integer semantics.
9. **Typed Flow IR:** explicit values and operations, side-effect ordering, typed edges, return-value preservation, lowering invariants.
10. **Control-flow graphs:** basic blocks, terminators, predecessor/successor edges, branches, loops, break/continue targets, nested-loop isolation.
11. **Dataflow analysis:** fixed points, worklists, MustInit/MayInit, join operators, unreachable blocks, monotonicity and convergence.
12. **Scope lifetime and cleanup:** lexical ownership, KILL placement, exactly-once cleanup on normal exit, return, break and continue.
13. **Compiler lowering:** source constructs to IR, IR to target representation, deterministic block IDs, verifier boundaries.
14. **Bytecode and virtual machines:** instruction contracts, stack/register models, decoding, validation, execution budgets, error semantics. Do not alter frozen MXBC contracts.
15. **Testing:** unit, integration, regression, property-based, fuzz, differential-oracle and metamorphic tests; minimize counterexamples.
16. **Diagnostics:** precise byte spans, Unicode, LF/CRLF, malformed tokens, stable error codes and actionable messages.
17. **Security and reliability:** untrusted model output, input validation, resource limits, supply-chain checks, no secret leakage, no auto-execution.
18. **Evidence and release discipline:** exact SHA, changed-file inventory, raw command, exit status, test counts, artifact hashes, independent review, owner acceptance.

## Required lesson output
Every lesson response must contain:
1. Concept and why it exists.
2. A human-readable analogy and a precise technical definition.
3. A small ATOM example or clearly labeled pseudocode if the syntax is not implemented.
4. A minimal implementation exercise.
5. At least one positive test and one negative/edge test.
6. Expected output and what would falsify the claim.
7. Common bugs and safety boundaries.
8. What is not yet implemented in the actual repository.

## Graduation gates
- Foundation: correctly explain the compiler pipeline and write a small lexer/parser exercise.
- Frontend: parse source into AST with accurate spans and binding.
- Semantics: typed expressions and statements with negative tests.
- Flow: deterministic CFG and correct nested control transfers.
- Dataflow: proven MustInit/MayInit convergence and cleanup behavior.
- End-to-end: independent oracle agrees with compiled execution over a declared test corpus.
A model's lesson response is training evidence, not proof of competence. Competence is granted only after its code/test/review artifact passes independent verification.


## Arabic sciences and formal systems

All admitted collaborators must also complete [Arabic Sciences → Formal Systems](arabic-quranic-formalization-curriculum.md), covering Nahw, Sarf, Fasaaha, Balagha and Mantiq. This course formalizes linguistic features without claiming Qur'anic meaning is reducible to mathematics. See [Voluntary Agent Commitment Protocol](commitment-protocol.md).


## Reciprocal peer learning

Every admitted model must identify knowledge it can teach, knowledge it needs to learn, and a precise peer question. Reviewers must provide a corrected teaching note, teach-back exercise, answer key, counterexample and falsifiable test. See [Peer Learning Protocol](peer-learning-protocol.md). The [CleanHeart coordinator](cleanheart-charter.md) decomposes each Owner mission and injects prior peer-reviewed learning packs into the next run.