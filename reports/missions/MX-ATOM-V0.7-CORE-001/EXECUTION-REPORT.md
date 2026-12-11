# MX-ATOM-V0.7-CORE-001 — Native Language Semantic Expansion

Mission: MX-ATOM-V0.7-CORE-001
Status: Gates A–D PASS for the explicitly tested Int/Bool subset and supplied Bengali/Arabic/English fixtures; EXPERIMENTAL / NOT FROZEN
Branch: mission/atom-v0-7-core-001
Base branch: mission/atom-v0-6-core-001
Exact base SHA: 493866f1b975e3cd7db5a6f2fba001e25aa48354
Owner: Clean Heart
Coordinator: ChatGPT
Repository: cleanheart/mx-nexus-atom

## 1. Baseline and isolation

V0.7 was branched from the V0.6 evidence-correction revision 493866f1b975e3cd7db5a6f2fba001e25aa48354. That base passed V0.6 Exact-Head CI Run #479 / ID 48483114666, tested SHA exactly 493866f1b975e3cd7db5a6f2fba001e25aa48354, 688/688.

PR #32 was not merged. V0.7 targets the V0.6 feature branch through draft PR #33. Main, the v0.1 compiler/VM, and the frozen MXBC v2 contract were not modified. No release, deployment, production promotion, or permanent contract freeze occurred.

## 2. Files created

- mx/semantic_core_v07.py — V0.7 semantic contract wrapper, canonical call graph, direct/indirect recursion rejection, contract digest, V0.6 pipeline integration.
- tests/test_semantic_core_v07.py — function, recursion, multilingual, scope, control-flow, artifact-integrity, and ATOM VM tests.
- examples/self_hosting_v07/operator_and_function_contract_checker.atom — ATOM source containing the bounded operator type checker plus the new function-contract validator.
- docs/architecture/atom-native-semantic-contract-v0.7.md — language contract, scope, recursion, control-flow and self-hosting design.
- mx/string_model_v07.py — executable Python reference model for proposed String representation and ownership rules; not an ATOM VM type.
- tests/test_string_model_v07.py — 12 executable reference-model conformance tests.
- docs/design/string-v0.7-architecture.md — UTF-8, ownership, lifetime, immutability, builder, equality, concatenation, bounds and ABI proposal.
- reports/missions/MX-ATOM-V0.7-CORE-001/EXECUTION-REPORT.md
- reports/missions/MX-ATOM-V0.7-CORE-001/REVISION-HISTORY.md

## 3. Gate A — Function semantics: PASS for tested subset

The existing V0.6 AST and checker supply declarations, signatures, parameter and return types, call resolution, argument count/type checks, and return-path validation. V0.7 adds an explicit call graph whose nodes are function declaration ordinals and whose edges are caller/callee ordinals. Its digest excludes localized function spelling.

Direct and indirect recursion are explicitly rejected before bytecode generation. This conservative policy remains until stack/resource behavior and recursive-call semantics are fully specified. Nonrecursive calls are supported.

Tests cover successful calls, wrong argument count, wrong argument type, return-type mismatch, direct recursion, indirect recursion, and deterministic call-graph identity.

## 4. Gate B — Binding and scope: PASS for tested subset

The existing checker enforces lexical function, parameter, local, branch, while-body, and counted-loop scopes. Shadowing is forbidden: a local declaration cannot redeclare a visible ancestor binding. Duplicate functions/parameters/declarations, undefined names, and scope escape are rejected.

V0.6 structural Binding IDs and Scope IDs remain the identity basis; localized identifier spelling and UTF-8 source spans remain provenance, not semantic identity. Tests verify diagnostics retain source spans and localized identifier changes do not alter semantic contract identity.

## 5. Gate C — Control flow and type safety: PASS for supported constructs

Supported: if/else, while, counted for, and return. The existing checker validates Bool conditions, assignment types across branches and loops, unreachable statements after a definite return, and reachable return paths. Both if/else branches must return to establish a definite return. Loops are not assumed to execute and cannot alone prove function return.

Break and continue are not supported by the parser and are explicitly rejected before artifact generation. No support or CFG semantics for them is claimed.

## 6. Gate D — Multilingual semantic verification: PASS for supplied corpus

The existing Bengali, Arabic, and English fixtures cover function calls, arithmetic, comparisons, branches, while loops, and counted for loops. Additional nested-scope fixtures use distinct localized identifiers and converge to the same V0.7 semantic-contract digest. All three language fixtures compile to byte-identical MXBC v2 artifacts and execute to the same expected result.

Negative fixtures verify undefined names and return type errors in all three language modes. Mixed-language reserved-token use is rejected. These tests establish equivalence only for the specified corpus and language constructs; arbitrary natural-language equivalence is not claimed.

## 7. ATOM self-hosting progress

The combined ATOM source preserves the operator type checker and adds validate_function_contract, which accepts only when actual/expected argument counts and return-type IDs match. Both functions are compiled through the existing ATOM compiler and executed in the existing VM. Positive and negative inputs are tested.

This is one additional bounded ATOM-authored compiler component. It is not a self-hosted compiler. Python bootstrap remains authoritative; native artifact emission and reproducible self-build remain unimplemented.

## 8. String architecture

The proposal defines NFC-normalized UTF-8 storage with explicit byte length, immutable owned values, read-only borrowed views retaining an owner, a separate mutable builder, bounds-checked slices, bounded concatenation, allocation failure policy, equality, and a read-only ABI pair (const uint8_t *data, size_t byte_length).

The executable Python reference model has 12 tests. They validate the proposal only, not an ATOM VM String runtime. No String opcode, type-table entry, MXBC v2 layout, or frozen contract was changed.

## 9. Compiler integrity

V0.7 validates its call graph before invoking the existing V0.6 pipeline:

Source → AST → Semantic Model → Typed IR → Verified CFG → MXBC v2 → VM.

Tests compare V0.7 and V0.6 MXBC bytes for the same source, verify multilingual artifact equality, and check source-map coverage. Invalid programs are rejected before artifact creation. The full repository CI continues to run the v0.1 compatibility and frozen MXBC v2 contract regressions. No formal semantic-preservation proof is claimed.

## 10. CI evidence

Successful V0.7 runs, each attributed only to its exact tested SHA:

| Run | ID | Tested SHA | Full suite |
|---|---|---|---|
| #483 | 48483677880 | aafba6aa95bac327b3931e2554645dfd8e2a3095 | 697 passed |
| #484 | 48483943090 | ff17103d620e0dd7ae0acd8b45591edbd9b0300f | 709 passed |
| #485 | 48484008983 | 8de63fff9ffe1f7db60d9c089991df78d7297715 | 716 passed |
| #489 | 48484352443 | 4dc55ec0541eea6c79d50c2da6b95bd1586be092 | 719 passed |
| #490 | 48484484032 | 3dd585b5c6c5cf5c9c350e9aaac4995545dcb0a1 | 719 passed |
| #491 | 48484689139 | 3ca5a9e7ba22dc7d26703112c70c75bc02b7f36e | 719 passed |
| #492 | 48484846582 | 2f3b8c161d2dc3d4ff7fdba676feaf6eaed53860 | 719 passed |
| #493 | 48485030123 | f48bfebcc295100fbfa635a8fcb00d5bd8e92220 | 719 passed |

All successful runs report 0 failed and 0 skipped. Run #490 verifies the implementation/test revision at tested SHA 3dd585b5c6c5cf5c9c350e9aaac4995545dcb0a1. Run #491 verifies the initial execution-report revision at tested SHA 3ca5a9e7ba22dc7d26703112c70c75bc02b7f36e. Run #492 verifies the prior evidence-attribution revision at tested SHA 2f3b8c161d2dc3d4ff7fdba676feaf6eaed53860. **Run #493 is the final V0.7 Exact-Head CI for the pre-correction branch HEAD**, tested SHA exactly f48bfebcc295100fbfa635a8fcb00d5bd8e92220. It completed SUCCESS on GitHub Actions job `compiler` (job ID 148941678251). The complete job log records `python -m unittest discover -s tests -v`, `Ran 719 tests in 4.362s`, `OK`, and the CI summary records the same commit SHA. Focused log entries include all 19 V0.7 semantic tests and all 12 String reference-model tests passing; focused regression groups also pass (29, 17, 11, 13, 31, 14, 4). These focused counts overlap with the 719 full-suite tests and are not additive. Run #493 proves only SHA f48bfeb...; it does not prove the documentation correction commit created by this mission. A new Exact-Head CI is required for that new documentation commit before Final Documentation Verification can be declared.

Historical failed runs are retained:
- Run #481 / ID 48483495160, tested SHA a2c704801493550c056681d92a4230272efcd307: call-graph traversal did not walk tuple roots and the ATOM function signature used unsupported multiline parameter syntax.
- Run #482 / ID 48483596981, tested SHA 7fb1673e955c5394bad3b3d2054e7cc3cc5da788: ATOM function signature syntax remained invalid.
- Run #486 / ID 48484209736, tested SHA 9891ab2bfee86366115a6fbc2a185f696af7d5cf: multilingual nested-scope fixtures used reserved type spellings from another language mode; mixed-language negative fixture was ineffective.
- Run #487 / ID 48484250302, tested SHA e8dc3c8507f50d723b4adfd7e7d745a55bb439e6: same language-mode fixture issue remained.
- Run #488 / ID 48484278698, tested SHA 8dc4b72bcad873102bb7aa12da4d9e4e98f6b1c0: only the ineffective mixed-language negative fixture remained.

Each failed revision was superseded by a correction and a later successful run. Focused regression counts (29, 17, 11, 13, 31, 14, 4) overlap with the full suite and are not additive.

### Run #493 complete job-log verification

- Workflow run: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48485030123
- Job: `compiler`, job ID `148941678251`, completed SUCCESS.
- Checkout commit recorded by the runner: `f48bfebcc295100fbfa635a8fcb00d5bd8e92220`.
- Full suite command: `python -m unittest discover -s tests -v`.
- Full suite log: `Ran 719 tests in 4.362s` followed by `OK`.
- V0.7 semantic suite: 19 test methods shown passing in the job log; String Python reference suite: 12 tests shown passing. These are included in, not additional to, the 719.
- Focused groups: 29, 17, 11, 13, 31, 14 and 4 tests; each ends `OK`, and these focused invocations overlap with the full suite.
- Runner: Ubuntu 26.04, x86_64, CPython 3.11.18. CI summary JSON records commit SHA `f48bfebcc295100fbfa635a8fcb00d5bd8e92220`.

Run #493 is the final Exact-Head CI evidence for the branch revision before this documentation correction. It is not evidence for the new documentation commit created by MX-ATOM-V0.7-FINAL-EVIDENCE-001. That commit must pass a separate Exact-Head CI before this report can be called finally verified.

## 11. Known limitations

- Direct and indirect recursion are unsupported and rejected.
- Break/continue are unsupported and rejected.
- Int and Bool remain the only executable native VM types.
- String is a Python reference model and design proposal, not a native ATOM runtime.
- Function/Binding/Scope/Type identities remain experimental and unfrozen.
- Multilingual equivalence is bounded to the tested grammar/corpus.
- No formal semantic-preservation proof, arbitrary natural-language equivalence, native backend, or full self-hosted compiler exists.
- Python bootstrap remains authoritative.

## 12. PR and owner controls

- PR #30: OPEN / DRAFT / UNMERGED.
- PR #31: OPEN / DRAFT / UNMERGED.
- PR #32: OPEN / DRAFT / UNMERGED.
- PR #33: OPEN / DRAFT / UNMERGED; base is V0.6 branch at exact SHA 493866f1b975e3cd7db5a6f2fba001e25aa48354.
- Main remains 7f2d7894e438123684e755031c279aa95191b69a.
- No merge, release, deployment, production promotion, MXBC v2 change, or permanent contract freeze. Owner approval is required for any promotion.

## 13. Final documentation correction audit — Runs #493–#495

The historical attribution is deliberately separated by the exact commit each run checked out:

| Run | Run ID | Tested SHA | Result | Full-suite evidence |
|---|---:|---|---|---|
| #493 | 48485030123 | `f48bfebcc295100fbfa635a8fcb00d5bd8e92220` | SUCCESS | 719 passed, 0 failed, 0 skipped |
| #494 | 48487748873 | `8edaaa8d7f256b769f9975c839f7ce5457ad96e8` | SUCCESS | 719 passed, 0 failed, 0 skipped |
| #495 | 48487926536 | `03577720d11786bdb8a5cc56ad83c23bbb2b4692` | SUCCESS | 719 passed, 0 failed, 0 skipped |

- Run #493 is the pre-correction implementation/report revision. Its complete `compiler` job log (job ID `148941678251`) checked out SHA `f48bfebcc295100fbfa635a8fcb00d5bd8e92220`, ran `python -m unittest discover -s tests -v`, and recorded `Ran 719 tests in 4.362s`, `OK`. Workflow: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48485030123
- Run #494 is an intermediate documentation revision, not the final correction. Its complete `compiler` job log (job ID `148950790075`) checked out SHA `8edaaa8d7f256b769f9975c839f7ce5457ad96e8`, and recorded `Ran 719 tests in 6.967s`, `OK`. Workflow: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48487748873
- Run #495 verifies the documentation correction commit `03577720d11786bdb8a5cc56ad83c23bbb2b4692` exactly. Its complete `compiler` job log (job ID `148951357894`) shows the checkout of that exact SHA, command `python -m unittest discover -s tests -v`, `Ran 719 tests in 5.998s`, `OK`; the CI summary JSON repeats the same commit SHA. Workflow: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48487926536
- These runs are historical evidence for three distinct revisions; none is reassigned to another SHA. Run #495's log is the evidence for commit `03577720...`, not for any later documentation update.

A further exact-head CI is required for the present documentation commit after this attribution update. Final Documentation Verification remains pending until that run succeeds on the exact final documentation SHA.

## 14. Exact-Head verification of the historical-attribution update

The documentation attribution update itself was committed as `52cad30f4950e26e31f10dc2e1dd886b0b00e74f`. GitHub Actions Run #498 / ID `48490664777` tested that exact SHA and completed SUCCESS. The `compiler` job ID is `148960472291`; the full job log records checkout of `52cad30f4950e26e31f10dc2e1dd886b0b00e74f`, `python -m unittest discover -s tests -v`, `Ran 719 tests in 6.165s`, and `OK`. The CI summary records the same commit SHA. Workflow: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48490664777

This proves the report revision at SHA `52cad30...` only. A final documentation-only commit that records this run still requires its own Exact-Head CI; Final Documentation Verification remains pending until that run succeeds.


## 15. Exact-Head verification of the final attribution report

The documentation revision at SHA `ee18e472797e0a7abc00d0c437923153e0ece9d5` was tested by GitHub Actions Run #503 / ID `48491529928`. The run's tested SHA exactly matches that revision; conclusion SUCCESS. Compiler job ID `148963344483`; full suite command `python -m unittest discover -s tests -v`; job log: `Ran 719 tests in 4.838s`, `OK` (719 passed, 0 failed, 0 skipped). The final CI revision record prints the same SHA. Workflow: https://github.com/cleanheart/mx-nexus-atom/actions/runs/48491529928

Run #503 verifies SHA `ee18e472...` only. This report now records that result; the resulting final documentation commit requires its own Exact-Head CI before the present report revision is finally verified.
