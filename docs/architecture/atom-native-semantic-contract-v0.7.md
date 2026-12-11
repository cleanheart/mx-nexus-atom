# ATOM v0.7 Native Semantic Contract — Design and Scope

**Mission:** MX-ATOM-V0.7-CORE-001  
**Base:** V0.6 evidence-correction revision `493866f1b975e3cd7db5a6f2fba001e25aa48354`  
**Status:** Experimental; no permanent language or bytecode contract freeze.

## Contract strategy

V0.7 layers a stricter semantic contract over the existing v0.6 parser, typed semantic model, verified CFG, MXBC v2 encoder/decoder and VM. The AST and frozen bytecode contract remain unchanged. Every source is first checked by the v0.6 type/scope checker, then the v0.7 call-graph policy runs before backend compilation.

## Function contract

The existing declaration model supplies function signatures, parameter types, result types, function ordinal identities, and call resolution. The existing checker validates argument arity and argument types, result expressions, and reachable return paths. V0.7 adds an explicit canonical call graph whose vertices are declaration ordinals and whose edges are caller/callee ordinals. This identity excludes localized function spellings.

**Recursion policy:** direct and indirect recursion are rejected before bytecode generation. This is a deliberate safe restriction until stack limits, termination/resource behavior, and recursive-call semantics are specified and tested end-to-end. Nonrecursive calls remain supported.

## Binding and lexical scope

The inherited checker uses nested lexical environments for function parameters, local declarations, branch blocks, while bodies, and counted-loop scopes. A declaration that repeats an ancestor binding is rejected: V0.7 policy is **shadowing forbidden**. Duplicate declarations, undefined names, branch-local scope escape, and type-incompatible assignments are rejected. V0.6 provenance retains source spans and localized spelling separately from structural binding identities.

## Control flow and type safety

Supported constructs: if/else, while, counted for, and return. The existing checker rejects non-Bool conditions, incompatible branch/loop assignments, unreachable statements after a definite return, and functions with a reachable path lacking a return. Both branches must return to prove an if/else return path. Loops are not assumed to execute, so they cannot prove function return.

**Break/continue policy:** unsupported and rejected by the parser; no bytecode is generated for them. V0.7 does not claim general data-flow proof or loop termination analysis.

## Multilingual verification

The existing Bengali, Arabic, and English source fixtures are executable alpha-equivalent programs. Their semantic identities, V0.7 call-graph/contract identities, and MXBC v2 artifacts must converge. Identifier spelling and source spans remain provenance; arbitrary natural-language equivalence is explicitly out of scope.

## ATOM-written component

`operator_and_function_contract_checker.atom` preserves the operator type-checker function and adds a bounded function-call contract validator in the same ATOM source file. It accepts a call only when actual and expected arity and return-type IDs match. It is compiled through the existing ATOM compiler and executed by the existing VM with positive and negative cases. This is one more ATOM-authored compiler component, not a self-hosted compiler. Python bootstrap remains authoritative.

## String architecture continuation

String remains a design-only type. No String opcode, MXBC v2 change, runtime type-table change, or permanent contract freeze is permitted. The existing v0.6 proposal remains the baseline; a later revision must define UTF-8 byte representation, normalization/equality, immutable ownership, borrowed-view lifetime, allocation/bounds failure, concatenation, and ABI ownership transfer. The conformance cases in v0.6 are specification fixtures, not runtime String support.

## Pipeline integrity

The intended pipeline remains:

Source → AST → Semantic Model → Typed IR → Verified CFG → MXBC v2 → VM.

V0.7 adds call-graph validation before invoking the v0.6 compiler. Compilation must be deterministic; V0.7 artifacts must remain byte-identical to v0.6 for the same source; invalid programs must fail before artifact creation. Source-map and provenance guarantees are inherited from v0.6 and checked in the V0.7 regression suite.

## Known non-goals and limits

- No direct or indirect recursion.
- No break/continue.
- No String runtime.
- No arbitrary natural-language equivalence.
- No formal semantic-preservation proof.
- No native backend or self-hosted compiler.
- Python bootstrap remains.
- Function/Binding/Scope/Type identities remain experimental and unfrozen.
