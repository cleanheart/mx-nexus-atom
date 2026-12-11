# mx-nexus-atom

MX NEXUS ATOM is the repository of the ATOM language: a statically typed
language with a deterministic MXBC v2 binary contract, a Python compiler and a
Python virtual machine. The repository also hosts the MX NEXUS research and
verification tooling (see `README_BN.md`, `tools/` and `mx/engine.py`).

This file documents the executable ATOM-authored components of the v0.8
preparation branch, the v0.8 compiler entry point and the exact commands to
compile, execute and test them. Every behaviour claimed below is covered by a
test in this repository.

## Repository layout

| Path | Contents |
|---|---|
| `mx/` | Lexer, parser, semantic core, type checker, CFG builder, bytecode emitter, MXBC v2 runtime and the v0.8 modules |
| `tests/` | The repository test suite |
| `examples/self_hosting_v08/` | ATOM-authored executable components |
| `docs/roadmap/` | V0.8 preparation and hardening roadmaps |
| `reports/missions/` | Mission execution reports |
| `artifacts/` | Generated evidence artifacts (the v0.8 property campaign) |
| `tools/` | Command line tools |
| `.github/workflows/atom-compiler-ci.yml` | The compiler and full regression workflow |

## ATOM-authored executable components

Three components are written in ATOM, compiled by the ATOM compiler through the
v0.8 compiler entry point and executed by the MXBC v2 VM. They are bounded
executable helpers. They are not a compiler pipeline written in ATOM and they
do not replace the authoritative Python compiler or the Python CFG verifier.

### 1. Binding contract validator

- Source: `examples/self_hosting_v08/binding_contract_validator.atom`
- Entry: `validate_binding_contract(kind, declared_type, initializer_type, duplicate, shadows)`
- Contract: kind 1 is a local declaration and kind 2 is a parameter; type 1 is
  Int and type 2 is Bool; a local initializer type must equal the declared
  type; a parameter initializer type must be 0; duplicate and shadows must be 0
  when absent.
- Compile and execute:
  `python tools/atomc_v08.py examples/self_hosting_v08/binding_contract_validator.atom --entry validate_binding_contract --run 1 1 1 0 0`
- Test: `python -m unittest tests.test_self_hosting_v08 -v`

### 2. Typed expression validator

- Source: `examples/self_hosting_v08/typed_expression_validator.atom`
- Entry: `validate_typed_expression(operator_kind, left_type, right_type, result_type)`
- Contract: operator kind 1 requires Int operands and an Int result; operator
  kind 2 requires matching operand types and a Bool result; operator kind 3
  requires Int operands and a Bool result; every other kind is rejected.
- Compile and execute:
  `python tools/atomc_v08.py examples/self_hosting_v08/typed_expression_validator.atom --entry validate_typed_expression --run 1 1 1 1`
- Test: `python -m unittest tests.test_typed_expression_validator_v08 -v`

### 3. CFG Block/Terminator Validator

- Source: `examples/self_hosting_v08/cfg_block_validator.atom`
- Entry: `validate_cfg_block(block_id, terminator_kind, successor_count, predecessor_count, terminator_is_last)`
- Contract: block id and predecessor count must be nonnegative; the terminator
  must be the final instruction; terminator kind 1 (JUMP) requires exactly one
  successor, kind 2 (BRANCH) exactly two and kind 3 (RETURN) none; unknown
  kinds are rejected.
- The validator is local to one block. It does not prove that successor ids
  exist, that edges agree across blocks, that every block is reachable or that
  the whole graph is well formed. Graph-wide verification remains in Python.
- Compile and execute:
  `python tools/atomc_v08.py examples/self_hosting_v08/cfg_block_validator.atom --entry validate_cfg_block --run 0 1 1 0 true`
- Test: `python -m unittest tests.test_cfg_block_validator_v08 -v`

## v0.8 compiler entry point

- Module: `mx/semantic_identity_v08.py`
- Entries: `compile_source_v08(source, language, entry)` and
  `execute_source_v08(source, language, entry, args)`
- Recursion policy: `REJECT_DIRECT_AND_INDIRECT_RECURSION_V08`. The entry
  applies the iterative strongly connected components guard of
  `mx/graph_hardening_v08.py` before any artifact is emitted, so direct and
  indirect recursion never reaches the backend.
- Error contract: the entry points raise `SemanticIdentityError`; the graph
  module raises `GraphValidationError` for malformed input and for recursion.
  Neither entry raises a built-in `TypeError` for malformed graph input.
- Command line: `python tools/atomc_v08.py <file.atom> [--entry NAME] [--run INT ...] [--json]`

## v0.8 property campaign

- Module: `mx/v08_property_campaign.py`, command line:
  `python tools/v08_property_campaign.py`
- The campaign generates 1000 deterministic Int arithmetic programs. Every
  record keeps the input program, the deterministic seed, the expected result,
  the actual VM result, the canonical semantic digest, the canonical byte hash
  and length, the provenance digest, the MXBC digest, the double-compile
  determinism verdict and, for a failing case, a minimized reproducible case.
- Artifact: `artifacts/v08-property-campaign.jsonl`, uploaded by CI.
- The campaign covers the Int arithmetic expression subset. It is not
  arbitrary-AST property testing and it does not prove semantic preservation
  for the whole language.

## Tests

```bash
python -m unittest discover -s tests -v
```

The CI workflow runs the same command and uploads the property campaign
artifact.

## Continuous integration

`.github/workflows/atom-compiler-ci.yml` runs on:

| Event | Branch filter |
|---|---|
| `pull_request` | `main`, `mirror/**`, `mission/**` |
| `push` | `mirror/**`, `mission/**` |
| `merge_group` | `main`, `mirror/**`, `mission/**` |
| `workflow_dispatch` | none |

The `merge_group` trigger requires a repository merge queue. A merge queue is
configured through a repository ruleset, and rulesets are not available on this
repository under its current plan, so the synthetic merge job stays inactive
until the owner enables that configuration.

## Scope and limitations

- The Python compiler bootstrap remains authoritative. This is not full
  self-hosting.
- No native String runtime, String type id, opcode, ABI or MXBC v2 section
  exists. Only a Python reference model with boundary tests is shipped.
- Runtime recursion is unsupported; recursion is rejected at compile time.
- The v0.7 recursion gate still uses a recursive depth-first search. The
  iterative v0.8 guard is used by the v0.8 entry point; the v0.7 gate is
  unchanged.
- Graph-wide CFG verification remains in Python. The ATOM CFG validator checks
  a single local block contract only.
- The v0.8 identity layer covers the v0.6 semantic subset. Identity for the
  v0.2 and v2 control-flow AST is not established.
- The generated CFG campaign covers single-block programs only.
- A complete Source Span to AST Node to Semantic Entity to Typed IR to CFG to
  MXBC adversarial identity-chain verification is still outstanding.
- The V0.1 compiler and VM and the frozen MXBC v2 binary contract are
  unchanged.

## V0.8 provenance-chain verification

The v0.8 entry point runs `verify_provenance_chain_v08` after the unchanged
v0.6 backend has produced a verified MXBC v2 artifact. The audit links the
source/provenance digest, AST node IDs and source spans, semantic model,
typed-IR digest and entities, verified CFG, decoded MXBC instructions and
source-map indices. It fails closed on missing metadata, mismatched identities,
shifted or duplicated instruction mappings, source-span tampering, typed-IR
tampering and MXBC integrity failures.

Run the focused adversarial tests:

```bash
python -m unittest tests.test_provenance_chain_v08 -v
```

This additive audit does not introduce String support, alter MXBC v2, or replace
the existing Python compiler/VM. It verifies the currently implemented
Int/Bool execution pipeline; it is not a claim of full self-hosting.
