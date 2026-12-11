# MX-ATOM V0.8 — Engineering Execution Report

**Report status:** Engineering work remains incomplete; no merge operation performed.
**Branch:** `mission/atom-v0-8-prep-001`
**PR #34:** Open and unmerged; base `mission/atom-v0-7-core-001`.
**PR #35:** Merged and preserved; merge commit `adfd12c0fc1ffa693622b7dd8344c94adfef2785`.
**Report baseline:** PR #34 head `317fd3d255c15700460a8cc365cf3f1e49ac6d8d`.
**Latest CI workflow repair commit:** `2537acdfd3504d81f2af4e0fbc82083819d5d151`.

## 1. Repository and PR metadata

- PR #34 current head at this audit: `317fd3d255c15700460a8cc365cf3f1e49ac6d8d`.
- PR #34 base branch: `mission/atom-v0-7-core-001`; recorded base SHA: `03577720d11786bdb8a5cc56ad83c23bbb2b4692`.
- PR #34 remains open/unmerged. No merge, rebase, force-push, release or deployment was performed.
- PR #35 remains merged at `adfd12c0fc1ffa693622b7dd8344c94adfef2785`.
- PR #34 includes repair commits for graph error validation, hardened v0.8 compiler entry integration, deterministic property campaign evidence, roadmap status and component documentation. See PR #34 commit history and changed-file list.

## 2. R-1 — PR metadata

PR #34 description was updated to identify current head `317fd3d255c15700460a8cc365cf3f1e49ac6d8d`, correct branch/base metadata, current exact-head CI references and bounded limitations. Its description also distinguishes PR #35's historical merge SHA from the current prep-branch head.

**Status:** Updated in PR metadata; current metadata should be rechecked after subsequent commits.

## 3. R-2 — Graph error contract

`mx/graph_hardening_v08.py` centralizes graph input validation and declares `GraphValidationError`. Malformed edge collections, malformed pairs, invalid endpoint types/ranges and invalid vertex counts are rejected through the declared error type. `tests/test_graph_hardening_contract_v08.py` covers malformed inputs and error-type stability.

**Status:** Implemented and covered by the exact-head regression cited below.

## 4. R-3 — SCC production integration

`compile_source_v08` applies iterative SCC validation through `analyze_identity_v08` before calling the unchanged v0.6 artifact backend. Direct and indirect recursion are rejected before artifact emission. Acyclic compilation, a 10,000-node DAG, graph limits and semantic/CFG/decoded-MXBC call-edge parity are tested.

**Boundary:** The legacy v0.7 entry still uses its original recursive DFS; it was not modified. Runtime recursion is not implemented and remains compile-time rejected.

**Status:** V0.8 entry implemented and tested; v0.7 legacy path and runtime recursion remain limitations.

## 5. R-4 — Deterministic property campaign

- Generator: `ATOM-PROP-V08-2`.
- Seed: `20261210`.
- Cases: 1,000 bounded Int arithmetic programs.
- Each case is compiled twice and records input, expected/actual result, canonical semantic digest, canonical bytes SHA-256/length, provenance digest, MXBC SHA-256, determinism verdict and minimized counterexample field.
- The campaign is limited to the Int arithmetic expression subset; it is not arbitrary-AST or whole-language semantic-preservation proof.

Latest retained artifact for workflow Run #531:
- Artifact ID: `16475510853`.
- Name: `atom-v08-property-campaign-2537acdfd3504d81f2af4e0fbc82083819d5d151`.
- Size: 153,917 bytes.
- SHA-256: `b159fb48f7dcfb661a7b762afed0aa86be19cbefb14fee1bf37abe05c60e46bc`.
- Retention expiry: 2027-01-10.

**Status:** Implemented for the bounded Int subset; broader generated-language coverage remains open.

## 6. R-5 — Roadmap

The V0.8 roadmap now uses explicit Implemented / Partially Implemented / Planned / Not Implemented states. It does not label native String runtime, full self-hosting, graph-wide ATOM CFG validation or complete end-to-end provenance identity as complete.

**Status:** Updated at the report baseline; see `docs/roadmap/atom-v0.8-semantic-core-hardening.md` and `docs/roadmap/atom-self-hosting-v0.8-preparation.md`.

## 7. R-6 — Execution report

This report supersedes the earlier stale implementation pointer `3f28ad06a8386c0f17ed708fcf4867c3fc4c310d` and historical run list as the current engineering summary. Run references below are tied to their own tested revisions; no run is presented as proving a later commit.

## 8. R-7 — CI workflow

Workflow: `.github/workflows/atom-compiler-ci.yml`.

The workflow now declares:
- `push` for `mirror/**` and `mission/**`;
- `pull_request` for `main`, `mirror/**` and `mission/**`;
- `merge_group` with `checks_requested` for `main`, `mirror/**` and `mission/**`;
- `workflow_dispatch`.

The tested-revision report now emits commit SHA, event, ref, run ID and run number.

**Limitation:** A real `merge_group` event cannot be generated/verified in this repository until an owner-configured merge queue/ruleset is available. The YAML declaration is present; no ruleset or repository setting was changed.

## 9. R-8 and R-9 — ATOM-authored components and documentation

The following three ATOM components are compiled through `compile_source_v08` and executed by the unchanged MXBC v2 VM:
1. Binding contract validator — four positive and seven negative cases.
2. Typed-expression validator — positive and negative operator/type cases.
3. CFG Block/Terminator Validator — 11 positive and negative cases.

They are bounded helpers, not a self-hosted compiler or replacement for the authoritative Python semantic/CFG pipeline. `README.md` and `examples/self_hosting_v08/README.md` document source paths, entry functions, contracts, compile/run commands and tests.

**Status:** Implemented and documented for these bounded components.

## 10. Native String runtime and ABI

No native String runtime, semantic String type, String opcode, runtime value representation or String ABI is implemented. Existing String tests exercise only `mx/string_model_v07.py`, a Python reference model. The lexer/parser can recognize literals, but the semantic core rejects String execution and MXBC v2 has a fixed Int/Bool contract.

Implementing String in the existing MXBC v2 or production runtime would violate the frozen-contract and compatibility boundary. A genuine runtime requires a separately versioned artifact/ABI proposal and explicit owner authorization. This report does not mislabel the Python reference model as native.

**Status:** Blocked by the explicit frozen MXBC v2 and production compatibility constraints; no native runtime claimed.

## 11. Full CFG verification

The existing `mx/control_flow_v2.py::verify_cfg` is already a graph-wide Python verifier. It validates unique block IDs and entry, terminators, branch/jump targets, predecessor consistency, reachability, reachable return, stack-state agreement at joins, definite local initialization and loop/back-edge fixed points. Existing multi-block branch, join, malformed-target, unreachable-block and loop tests are in `tests/test_control_flow_v2.py`.

The ATOM-authored `cfg_block_validator.atom` is only a local block contract helper; it is not the graph-wide verifier. Generated CFG campaign coverage is still limited to 500 single-block CFGs, not generated multi-block/join-heavy graphs.

**Status:** Graph-wide Python verification exists and is covered by repository tests; generated multi-block campaign and ATOM-authored graph-wide verifier remain incomplete.

## 12. Provenance chain

The v0.6 build pipeline already produces source SHA, AST/node provenance, semantic model, typed IR digest, verified CFG, decoded MXBC, artifact digest and an instruction source map. It aligns source CFG and decoded artifact CFG and builds instruction mappings from AST node IDs/spans.

The V0.8 guard additionally checks one-to-one ordered instruction/source-map records, opcode consistency, span bounds and nonempty node IDs. However, a complete adversarial identity-link proof across Source → AST → Semantic Entity → Typed IR → CFG → MXBC, including every cross-stage identity and tamper mutation, is not yet implemented or demonstrated.

**Status:** Partially implemented; full cross-stage adversarial verification remains open.

## 13. Bootstrap, self-hosting and runtime recursion

- Python remains authoritative for lexer, parser, semantic analysis, typed IR, CFG, bytecode and VM.
- Existing ATOM-authored validators execute in the current VM but do not compile ATOM itself.
- No native ATOM compiler backend or full self-hosting bootstrap exists.
- Runtime recursion remains rejected at compile time. Stack/call-frame semantics, bounded recursion execution and overflow protection have not been implemented.

**Status:** Partially implemented self-hosting preparation; native backend, full self-hosting and runtime recursion are not implemented.

## 14. CI evidence

All evidence below is specific to the SHA actually tested.

| Run | Event | Tested SHA | Compiler Job | Full suite | Conclusion |
|---|---|---|---:|---:|---|
| #529 / `48597072135` | push | `317fd3d255c15700460a8cc365cf3f1e49ac6d8d` | `149332559341` | 752 tests, OK | SUCCESS |
| #530 / `48597088050` | pull_request | `840ecbdc2e776b73c1a195a2501feebd6d34d327` (synthetic merge SHA) | `149332620012` | 752 tests, OK | SUCCESS |
| #531 / `48687625427` | push | `2537acdfd3504d81f2af4e0fbc82083819d5d151` | `149654435035` | 752 tests, OK | SUCCESS |

Run #530 is a PR validation of GitHub's synthetic merge commit, not the PR head SHA. Run #529 is the exact-head push evidence for `317fd3d...`. Run #531 validates the R-7 workflow repair commit `2537acdf...`.

Run #531 full suite: `Ran 752 tests in 13.887s`, `OK`. Focused suites in the same job also reported OK: 29, 17, 11, 13, 31, 14 and 4 tests (some suites overlap; do not sum them as unique tests).

## 15. Compatibility and safety

- PR #35 remains merged.
- PR #34 remains open and unmerged.
- Main and Production were not changed by this mission.
- V0.1 compiler/VM and frozen MXBC v2 contract were not changed.
- No release, deployment, force-push or history rewrite was performed.
- No repository ruleset was changed.

## 16. Remaining gaps

1. Native String runtime/type/ABI — blocked by frozen v2/production contract; needs a separately versioned design and owner approval.
2. Full Source → AST → Semantic Entity → Typed IR → CFG → MXBC adversarial identity-chain verifier and tests.
3. Generated multi-block/join-heavy CFG campaign.
4. ATOM-authored graph-wide CFG verifier.
5. Native compiler backend and measurable bootstrap dependency reduction.
6. Full self-hosting.
7. Runtime recursion design and implementation.
8. Actual `merge_group` CI execution — requires owner-enabled merge queue/ruleset.
9. Re-audit all evidence at the final current branch head after subsequent documentation/implementation commits.

**Engineering assessment:** V0.8 bounded semantic hardening, graph input error contract, compiler-entry SCC rejection, 1,000-case Int property campaign, three bounded ATOM-authored components, and Python graph-wide CFG verification are implemented with passing CI evidence at the listed revisions. This does not constitute completion of native String, full provenance chain, native backend, self-hosting or runtime recursion.

**Final mission status: V0.8 ENGINEERING INCOMPLETE — BLOCKERS REMAIN.**


---

## 17. Engineering addendum — provenance-chain implementation and CI (2026-12-11)

The earlier provenance limitation has been materially reduced by a new V0.8 verification gate:

- Implementation: `mx/semantic_identity_v08.py::verify_provenance_chain_v08`.
- Integration: `compile_source_v08` invokes the chain verifier after the unchanged v0.6 backend produces a verified MXBC v2 artifact. A mismatch raises `SemanticIdentityError`.
- Adversarial tests: `tests/test_provenance_chain_v08.py` (6 tests).
- README: the new "V0.8 provenance-chain verification" section documents the chain and focused command.
- CI: `.github/workflows/atom-compiler-ci.yml` now runs the provenance suite as a separate explicit gate.

The verifier checks:
1. Semantic model digest and typed-IR digest.
2. Typed-IR function/type entities against the semantic model.
3. AST node uniqueness, program-root identity and complete node-to-source-span provenance.
4. Source-provenance digest.
5. MXBC v2 integrity decoding and graph-wide CFG verification.
6. Equality between decoded MXBC CFG and the compiler's verified CFG.
7. Every source-map record's function identity, block, instruction ordinal, terminator flag, global MXBC instruction index and opcode.
8. Every mapped AST node and source span against the AST/provenance records.
9. Source-map digest.
10. A deterministic chain digest over source, semantic, typed-IR, provenance, source-map, artifact and MXBC hashes.

Tampering tests reject a missing AST node reference, shifted source span, altered typed-IR digest/entity metadata, missing AST provenance and modified MXBC integrity bytes.

**Latest exact-head CI for this implementation:** Run #543 / ID `48688255852`, event `push`, tested SHA `716a5232546712eeb81daeba06fab8cbb6ec62ca`, compiler job `149656683036`, SUCCESS. The full repository suite reported `Ran 758 tests in 10.963s`, `OK`. The dedicated provenance suite reported `Ran 6 tests in 0.025s`, `OK`. The other focused suites also passed: 29, 17, 11, 13, 31, 14 and 4 tests (overlap exists; do not sum these as unique tests).

Property campaign artifact for Run #543:
- Artifact ID: `16476305049`.
- Size: 153,917 bytes.
- SHA-256: `a579de4726d8c923857fd0a469d432a28f4ff9b4014ae1b7b3c772a5e6705d96`.
- Tested branch SHA: `716a5232546712eeb81daeba06fab8cbb6ec62ca`.

**Remaining boundary:** this verifier closes the current Int/Bool v0.6→MXBC v2 pipeline's identity and source-map links; it does not establish String-stage identities (String is not executable), does not make the compiler self-hosted, and does not replace Python compiler/VM code. It is not a native ATOM compiler backend.

The report commit that follows this addendum is documentation-only. The CI run above proves SHA `716a523...`; it must not be represented as testing any later report-only commit. A new run on the later head is required for latest-head evidence.
