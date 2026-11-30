# MX ATOM Native Language — purpose and staged research plan

Status: research/architecture plan. Current repository code is a narrow prototype, not a general-purpose language or production runtime.

## What a native language is
A programming language defines its own syntax, grammar, types, meaning (semantics), compiler/interpreter, intermediate representation (IR), runtime and standard library. "Native" here means MX defines and controls those layers rather than merely wrapping another language or depending on an external DSL. A bootstrap implementation may temporarily use Python, but the dependency must be measured and replaceable.

## Current verified source observation
The inspected main-branch mx/native.py supports a deliberately narrow program: a specific even-integer filtering/sum operation, with fixed declaration keywords and fail-closed parsing. It does not yet support general functions, modules, loops, persistent storage, networking, concurrency, or a general optimizer. This limitation must be stated in product claims.

## Proposed pipeline
Source text -> lexer -> parser/AST -> type checker -> semantic validator -> typed IR -> optimizer (only after correctness proof) -> bytecode/native backend -> isolated runtime -> trace/evidence.
Each stage has a versioned contract and deterministic test vectors. The compiler must reject unknown syntax, missing declarations, invalid types, out-of-order stages and unresolved references.

## Sequence and dependency integrity
Represent workflows as typed state machines/DAGs with declared prerequisites, not merely a list of labels. Example:
1. capture source
2. validate source identity
3. compute digest
4. resolve locator
5. assess context
6. emit a scoped decision
Attempting step 4 before step 3, or step 6 while a required review is unresolved, must fail with a machine-readable error identifying the missing predecessor. Do not assume every task is a simple integer sequence; define the dependency graph for each workflow.

## Safety and correctness
- Fail closed on unknown operations, implicit coercion, missing evidence and untrusted plugins.
- No eval/exec or unrestricted dynamic code execution in the language core.
- Resource budgets, deterministic execution and capability-based permissions.
- Memory safety and sandboxing before network/file/process capabilities.
- Compiler, runtime and standard library are separate versioned components.
- Formal properties are proved where practical; property-based, mutation, fuzz and regression tests supplement proofs.

## Roadmap
P0: grammar, parser, typed IR, deterministic evaluator, source maps, exact error locations.
P1: modules, functions, immutable values, capability manifest, deterministic package format.
P2: portable bytecode VM, resource limits, sandbox and reproducible builds.
P3: self-hosting only after independent bootstrap comparison and reproducible compiler builds.
P4: optimized/native backend only with semantic equivalence tests and benchmark evidence.

## Acceptance criteria
Every valid program has deterministic parse/type/IR output; invalid stage order is rejected; diagnostics name the expected predecessor; same source/toolchain produces same artifact digest; runtime cannot access undeclared capabilities; all transformations have provenance.
