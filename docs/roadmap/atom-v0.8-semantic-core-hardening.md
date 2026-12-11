# MX-ATOM V0.8 — Semantic Core Hardening + Native Runtime Preparation

**Mission:** MX-ATOM-V0.8-PREP-001  
**Status:** Preparation/design branch. No V0.8 language or runtime contract is frozen.  
**Branch:** mission/atom-v0-8-prep-001  
**Base branch:** mission/atom-v0-7-core-001  
**Exact base SHA:** 03577720d11786bdb8a5cc56ad83c23bbb2b4692  
**Scope:** Design, acceptance criteria, and an isolated ATOM-written prototype test. No edits to V0.1 compiler/VM, Main, or MXBC v2 implementation.

## 1. Verified technical starting point

V0.7 pre-correction Exact-Head evidence: Run #493 / ID 48485030123, tested SHA f48bfebcc295100fbfa635a8fcb00d5bd8e92220, SUCCESS, 719/719. The report correction commit is tracked separately and requires its own Exact-Head CI.

Observed implementation:
- mx/frontends_v03.py adapts Bengali/Arabic/English tokens to one parser and canonical AST; localized digits and Arabic comma are normalized outside strings.
- mx/lexer_v2.py recognizes quoted STRING tokens, decodes quote, backslash, newline, carriage-return and tab escapes, rejects raw controls, and caps decoded literals at 65,536 UTF-8 bytes.
- mx/parser_v2.py creates StringLiteral AST nodes; mx/ast_v2.py defines the node.
- mx/semantic_core_v06.py explicitly rejects StringLiteral because no native String runtime contract exists. Executable semantic types are Int and Bool.
- mx/bytecode_v2.py has only Int/Bool type IDs and constants; its current type section is fixed to two types.
- mx/runtime_mxbc_v2.py executes Int/Bool operations and CALL, with call-depth and instruction budgets.
- V0.6 exposes semantic model, typed IR, provenance, verified CFG, source map, MXBC artifact and digests. V0.7 adds a call graph and rejects recursion.
- V0.7 ATOM source contains infer_binary_result_type and validate_function_contract. Run #493 full log shows the V0.7 VM test passing.

## 2. V0.8 work packages and sequence

### WP0 — Contract inventory and baseline guard
Inventory lexer, parser, AST, semantic builder, typed IR, CFG verifier, MXBC codec, runtime and v0.1 compatibility. Add regression assertions that V0.7 accepted fixtures produce unchanged artifacts and rejected constructs fail before artifact creation.
Acceptance: inventory identifies each module/capability; CI proves v0.1 and MXBC v2 regression tests unchanged; no V0.7 fixture artifact changes without approval.

### WP1 — Semantic identity and canonical serialization
Specify Program, Function, AST Node, Binding, Scope, Type and Call Edge identity domains. Keep semantic identity separate from source provenance. Define identity stability boundaries: alpha-renaming and language adapter changes preserve identity when structure/declaration order is unchanged; moving declarations or changing tree structure may change path-based IDs. Do not promise stability across arbitrary refactors.
Define canonical serialization: schema/version tag, domain-separated digest prefix, UTF-8, NFC strings, sorted object keys, compact separators, stable integer/bool encoding, ordered arrays, no floats, duplicate keys or NaN/Infinity. Keep source, semantic, typed-IR, provenance, source-map and artifact digests separate.
Acceptance:
- 1,000 seeded deterministic generated valid programs produce repeatable canonical bytes and digests.
- Alpha-renaming and whitespace/comment changes preserve semantic digest but change source/provenance digest when source bytes differ.
- Equivalent bn/ar/en adapters converge on semantic and typed-IR digest for a specified corpus.
- Mapping key-order permutations serialize identically.
- A semantic-field mutation changes semantic digest; provenance-only mutation does not.
- At least two PYTHONHASHSEED values produce identical canonical bytes/digests.
- Invalid/noncanonical serialized records fail closed.

### WP2 — Property-based and metamorphic verification
Start with a deterministic standard-library generator to avoid an unpinned dependency. Generate bounded Int/Bool programs with functions, scopes, branches, loops and calls. Compare an independent reference evaluator with compiled VM results. Mutate operators, arity/types, identifiers, scope boundaries and CFG edges. Hypothesis may be added only with a pinned version and reproducible replay.
Acceptance:
- At least 1,000 reproducible cases with seed and generator version recorded.
- Every accepted generated program compiles twice to identical MXBC and VM output matches reference evaluator.
- Every invalid mutation is rejected at the correct stage before artifact creation.
- Failing seeds/minimal counterexamples become permanent regression fixtures.

### WP3 — Function and recursion safety
Replace/augment recursive DFS with iterative strongly connected component (SCC) analysis to avoid host-language recursion exhaustion. Preserve V0.7 policy: recursive SCCs rejected. Do not enable recursion without separate stack/resource semantics. Cross-check static call graph against CFG and decoded MXBC CALL edges; bound graph size.
Acceptance:
- Direct, mutual, long-cycle and deep acyclic graphs tested.
- SCC output/digest deterministic.
- Semantic call edges equal verified CFG and decoded artifact CALL edges.
- Oversized graph rejected before backend artifact creation.
- Runtime call-depth and instruction-budget guards remain effective.

### WP4 — Control-flow and type-safety hardening
Specify entry/reachability/terminator/predecessor/successor invariants, stack-shape agreement, definite initialization and lexical lifetime. Do not infer loops execute. Keep break/continue unsupported unless grammar, CFG and verifier contracts are separately designed.
Acceptance:
- At least 500 generated CFGs plus one-field mutation variants.
- Dataflow fixed point terminates within explicit block/iteration bounds.
- Every block reachable and terminated; joins agree on abstract stack/local state.
- Invalid source control flow fails before MXBC generation.
- v0.1 and frozen v2 regression suites unchanged.

### WP5 — Semantic-to-IR-to-CFG provenance integrity
Formalize source span → AST Node ID → semantic entity/Binding ID → typed-IR record → CFG function/block/instruction → MXBC global instruction index. Keep provenance sidecar out of canonical executable bytes unless a separately versioned format says otherwise.
Acceptance:
- 100% executable instruction/terminator coverage, exactly one mapping each.
- No duplicate map keys; function/block/opcode/operand align with decoded MXBC.
- Provenance digest changes on source-only edits while semantic digest remains stable for equivalent semantics.
- Missing, shifted, stale or tampered mappings rejected by audit tests.

### WP6 — Native String runtime preparation
Use STRING-RUNTIME-INVESTIGATION.md. This prep branch defines and tests reference semantics only. Any native runtime prototype requiring a new opcode/type-table/binary layout must be isolated in a separate feature branch and requires Owner approval before format/runtime changes.
Acceptance:
- Lexer/parser tests cover literals and escapes.
- Conformance matrix covers Unicode, UTF-8, normalization, equality, concatenation, ownership, views, bounds, allocation failures and ABI.
- Compiler continues to reject String execution until capability is explicitly implemented and approved.
- No MXBC v2, v0.1 compiler/VM or production runtime changes.

### WP7 — ATOM-authored compiler components
Preserve V0.7 operator type checker and function contract validator. Add a third bounded component: Binding Contract Validator for declaration kind, type ID, initializer compatibility, duplicate declaration and forbidden shadowing flags. Treat it as a standalone helper, not replacement of the Python semantic pipeline.
Acceptance:
- Real .atom source compiles with existing compiler and executes in existing VM.
- Positive and negative tests cover every branch; deterministic output is checked exactly.
- Source hash and CI execution log recorded.
- No claim of self-hosted compiler or Python bootstrap removal.

### WP8 — Bootstrap dependency reduction
Inventory Python responsibilities: lexer, parser, semantic analysis, type checking, IR, CFG verification, bytecode encoding, VM and tooling. Classify each as reference-only, ATOM-authored prototype or production-critical Python bootstrap. Move one bounded responsibility at a time only after differential tests and reproducible evidence.
Acceptance:
- Dependency matrix maps every stage to owner and test evidence.
- No Python stage removed until ATOM equivalent passes differential/regression suites.
- Reproducible bootstrap procedure exists before claiming reduced dependency.

## 3. Release gates and safety

This preparation is not approval to change the frozen format. A String opcode, type ID, section, operand layout, v0.1 compiler/VM or production runtime modification requires a separate Owner decision after written compatibility analysis. No merge, release, deployment, production promotion or permanent contract freeze. Main unchanged; PR #30–#33 remain open/draft/unmerged.
