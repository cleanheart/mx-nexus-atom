# ATOM Self-hosting Advancement — V0.8 Preparation

Status legend used in this document:

- **Implemented** — the capability exists in the repository and a test proves it.
- **Partially Implemented** — the capability exists for a bounded subset, and the
  remaining part is named explicitly.
- **Planned** — specified, not implemented.
- **Not Implemented** — explicitly out of scope of this branch.

## 1. Component status

| Capability | Location | Test | Status |
|---|---|---|---|
| Semantic identity and canonical serialization (v0.6 semantic subset) | `mx/semantic_identity_v08.py` | `tests/test_semantic_identity_v08.py` | Partially Implemented |
| Domain-separated digests for Program, Function, ASTNode, Binding, Scope, Type, CallEdge | `mx/semantic_identity_v08.py` | `tests/test_semantic_identity_v08.py` | Implemented |
| Iterative SCC and v0.8 recursion policy at the compiler entry | `mx/graph_hardening_v08.py`, `mx/semantic_identity_v08.py` | `tests/test_v08_production_path_v08.py`, `tests/test_graph_hardening_contract_v08.py` | Implemented |
| Graph hardening error contract (GraphValidationError for every malformed input) | `mx/graph_hardening_v08.py` | `tests/test_graph_hardening_contract_v08.py` | Implemented |
| Instruction and source-map provenance guard | `mx/graph_hardening_v08.py` | `tests/test_semantic_identity_v08.py`, `tests/test_provenance_chain_v08.py` | Implemented |
| Deterministic property campaign with digests and determinism verdicts | `mx/v08_property_campaign.py` | `tests/test_semantic_identity_v08.py` | Partially Implemented |
| Generated CFG campaign | `tests/test_semantic_identity_v08.py` | `tests/test_semantic_identity_v08.py` | Partially Implemented |
| Call-edge parity between semantic model, verified CFG and decoded MXBC | `mx/semantic_identity_v08.py` | `tests/test_semantic_identity_v08.py` | Implemented |
| Third component: binding contract validator | `examples/self_hosting_v08/binding_contract_validator.atom` | `tests/test_self_hosting_v08.py` | Implemented |
| Fourth component: typed expression validator | `examples/self_hosting_v08/typed_expression_validator.atom` | `tests/test_typed_expression_validator_v08.py` | Implemented |
| Fifth component: CFG Block/Terminator Validator | `examples/self_hosting_v08/cfg_block_validator.atom` | `tests/test_cfg_block_validator_v08.py` | Implemented |
| Native String runtime and ABI | — | `tests/test_string_boundary_v08.py` (reference model only) | Not Implemented |
| Self-hosted compiler (ATOM compiling itself) | — | — | Not Implemented |
| Runtime recursion | — | — | Not Implemented |
| Graph-wide CFG verification written in ATOM | — | — | Not Implemented |
| Complete Source Span to MXBC adversarial identity chain | — | — | Planned |
| Deterministic semantic record checksum helper written in ATOM | — | — | Planned |
| Synthetic merge CI (merge_group) | `.github/workflows/atom-compiler-ci.yml` | — | Partially Implemented |

## 2. Existing V0.7 ATOM-authored components

The V0.7 source `examples/self_hosting_v07/operator_and_function_contract_checker.atom`
contains:

1. `infer_binary_result_type`
2. `validate_function_contract`

These remain preserved and unchanged. The V0.7 test compiles each entry and
executes its MXBC through `run_mxbc_v2`. They are bounded ATOM-authored
helpers, not a compiler pipeline written in ATOM.

## 3. V0.8 semantic identity

Implemented:

- Versioned canonical serialization with the `ATOM.SEMANTIC.IDENTITY` envelope,
  schema version 1 and the domains Program, Function, ASTNode, Binding, Scope,
  Type and CallEdge.
- Domain-separated SHA-256 identities; the semantic digest and the source
  provenance digest are separate values.
- Rejection of non-NFC strings, surrogate code points, non-finite JSON numbers,
  non-string object keys, duplicate keys and noncanonical byte sequences.
- Alpha-renaming, whitespace and comment changes, and multilingual fixtures
  converge on the same semantic digest, and the result is stable across
  PYTHONHASHSEED settings.

Partially implemented: the identity layer is built on the v0.6 semantic model.
It does not import `mx/ir_v2.py` or `mx/control_flow_v2.py`, so identity is not
established for the v0.2 and v2 control-flow AST, for the typed IR or for the
CFG and MXBC stages. The full Source Span to AST Node to Semantic Entity to
Typed IR to CFG to MXBC adversarial chain remains outstanding.

## 4. Recursion and call-graph safety

Implemented:

- `mx/graph_hardening_v08.py` computes strongly connected components with an
  iterative traversal (explicit stacks, no recursion), bounded by vertex and edge
  limits.
- The v0.8 compiler entry point `compile_source_v08` applies the recursion
  policy `REJECT_DIRECT_AND_INDIRECT_RECURSION_V08` itself, before the backend
  emitter is reached, so a rejected program produces no artifact. The rejection
  order is pinned by `tests/test_v08_production_path_v08.py`.
- The entry point and the direct SCC API are shown to follow one and the same
  acceptance policy over a shared table of acyclic and recursive graphs.
- Direct recursion, indirect recursion and malformed graphs are rejected. Every
  malformed graph input is reported as `GraphValidationError`; the module no
  longer raises a built-in `TypeError` for a malformed edge collection.
- A 10,000-node acyclic graph is processed without host stack growth.

Not changed, reported as a limitation: the v0.7 gate
`mx/semantic_core_v07.py::_reject_recursive_call_graph` still uses a
path-tracking recursive depth-first search. The iterative v0.8 guard is not
installed on that path, so the v0.7 entry keeps its host-stack exposure. The
v0.7 gate was deliberately left untouched in this revision.

Runtime recursion remains unsupported: recursion is rejected at compile time.

## 5. Generated and metamorphic testing

Partially implemented. The campaign in `mx/v08_property_campaign.py` generates
1000 deterministic Int arithmetic programs from campaign seed `20261210`
(generator `ATOM-PROP-V08-2`). Every case is compiled through the v0.8 entry
twice and the record keeps the input program, the deterministic seed, the
expected and the actual result, the canonical semantic digest, the canonical
byte hash and length, the provenance digest, the MXBC digest, the double
compile determinism verdict and, for a failing case, a minimized reproducible
counterexample. The artifact is written to
`artifacts/v08-property-campaign.jsonl` and uploaded by CI.

The campaign remains limited to the Int arithmetic expression subset. It is not
arbitrary-AST property testing and it does not prove semantic preservation for
the whole language.

The generated CFG campaign covers 500 deterministic single-block CFGProgram
cases, each paired with an invalid missing-target mutation. These are not 500
generated multi-block or join-heavy CFGs.

## 6. ATOM-authored executable components

All three components are compiled through `compile_source_v08` and executed on
the existing MXBC v2 VM:

1. `examples/self_hosting_v08/binding_contract_validator.atom`, entry
   `validate_binding_contract`, four positive and seven negative cases.
2. `examples/self_hosting_v08/typed_expression_validator.atom`, entry
   `validate_typed_expression`, nine positive and negative cases.
3. `examples/self_hosting_v08/cfg_block_validator.atom`, entry
   `validate_cfg_block`, 11 positive and negative cases.

Each test checks deterministic MXBC v2 bytes across two compilations. The CFG
Block/Terminator Validator is a local single-block contract validator, not a
graph-wide CFG verifier; the Python verifier remains authoritative. None of
these components replaces the authoritative semantic builder, and none of them
constitutes a self-hosted compiler.

## 7. Continuous integration

The workflow `.github/workflows/atom-compiler-ci.yml` reacts to
`pull_request` (main, mirror/**, mission/**), `push` (mirror/**, mission/**),
`merge_group` (main, mirror/**, mission/**) and `workflow_dispatch`. It runs
the full repository suite, the v0.8 property campaign artifact upload, the
v0.2 and control-flow suites, the explicit v0.1 compatibility regression and
the frozen MXBC v2 contract tests, and it records the tested commit, the event
type, the ref, the run id and the run number.

Partially implemented: the `merge_group` trigger is declared, but a merge
queue is configured through a repository ruleset and rulesets are not available
on this repository under its current plan, so the synthetic merge job stays
inactive. Enabling it is an owner action (plan change or a public repository);
no ruleset was created or changed by this revision.

## 8. Integration status

PR #35 was merged into `mission/atom-v0-8-prep-001` on 2026-12-10 and stays
merged. PR #34 was merged into `mission/atom-v0-7-core-001` on
2026-12-11 at `0f8480e309cf039101b019483f678a9455980a23` and is a historical
merged fact. The V0.8 components are part of the preparation branch; do not
state that they are still separate from or absent from it. The corrective
M2/M5 branch is local-only at `744a201d5cb45f5a9827bd88c5a705d9e1d97e74`; its
push/PR/CI is blocked by HTTP 403 write access until a write-capable credential
is provided.

## 9. Scope boundary

These are real ATOM source functions compiled and executed by the existing
compiler and VM. They are bounded helper components. They do not integrate as
replacements for the authoritative semantic builder, do not constitute a
self-hosted compiler and do not replace Python logic. The Python compiler and VM
remain authoritative.

## 10. Remaining candidates and acceptance gaps

- Deterministic semantic record checksum helper written in ATOM remains a
  future candidate.
- The complete Source Span to AST Node to Semantic Entity to Typed IR to CFG to
  MXBC adversarial identity-chain verification remains outstanding.
- The generated CFG campaign covers single-block cases, not multi-block or
  join-heavy CFGs.
- The native String runtime and ABI remain unimplemented.
- The v0.7 recursion gate remains a recursive depth-first search.
- The synthetic merge CI job stays inactive until a merge queue is available.

Every component requires source, exact compile entry, deterministic VM output,
positive and negative cases and exact-head CI log evidence. The CI run
identifiers for the current branch revision are recorded in
`reports/missions/MX-ATOM-V0.8-SEMANTIC-HARDENING-001/EXECUTION-REPORT.md`.

## 11. Corrective status 2026-12-11

The M2/M5 corrective implementation is committed locally at
`744a201d5cb45f5a9827bd88c5a705d9e1d97e74` with M2 25/25, M5 26/26,
adversarial 16/16, full suite 806/806 and reviewer suite 26/26. Push, the
corrective PR and new Actions runs are blocked by HTTP 403 write access; no
corrective PR or CI run exists. The corrected reducer uses an independent
oracle, recomputed original signature, opcode/construct identity, and minimized
source/expected/actual assertions; the corrected provenance verifier adds stale
alternate MXBC rejection, `build.identity`/source binding, CFG/source-map
reconstruction, forged self-consistent core rejection, and explicit
post-emission defense-in-depth documentation. The self-hosted compiler, native
String runtime, runtime recursion, graph-wide ATOM CFG verification and the
complete Source Span-to-MXBC chain remain not implemented/planned; the property
campaign remains a bounded Int-arithmetic test, not a formal proof. The CFG
block validator remains a local single-block ATOM component, not a graph-wide
verifier; the Python verifier remains authoritative. No merge, release or
deploy has been performed; Project Owner approval is required before any merge.
