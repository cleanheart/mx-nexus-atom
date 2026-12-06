# MX-ATOM Compatibility Boundary 001

**ID:** MX-ATOM-COMPAT-BOUNDARY-001  
**Status:** EXTENDED CANDIDATE — MXBC v2.0 implementation and tests are present in PR #11; final acceptance remains gated on exact-head CI and review  
**Baseline commit:** `dec592cff0d32fe624fc7ffad25eed686f546524` (PR #7 head)  
**Change policy:** additive only; this boundary does not rewrite the v0.1 or MXBC v1 contracts.

## 1. Purpose

This document defines what the current repository guarantees across ATOM source generations and MXBC artifact generations. A compatibility claim is valid only when its corresponding automated test runs against an exact commit SHA and succeeds. A frozen design contract, opcode registry, or authored test is not proof that an encoder, decoder, verifier, or VM exists.

## 2. Compatibility layers

Compatibility is evaluated independently at four layers:

1. **Source-language compatibility:** whether an existing source program retains its prior parse, type, and execution meaning.
2. **IR compatibility:** whether the old linear IR remains unchanged while the additive v0.2 CFG path accepts/rejects programs according to its own rules.
3. **Artifact compatibility:** whether a decoder accepts only the exact binary major/minor contract it implements.
4. **Runtime compatibility:** whether a legacy program continues to produce the same result and failure category after an additive implementation is introduced.

Passing one layer does not imply passing another.

## 3. Current support matrix

| Boundary | Current verified scope | Status |
|---|---|---|
| ATOM v0.1 source → legacy execution | Existing v0.1 example and legacy execution path | IMPLEMENTED; regression-gated |
| ATOM v0.2 expressions, Int/Bool, calls, equality | v0.2 parser/type checker/linear IR runtime subset | IMPLEMENTED; regression-gated |
| ATOM v0.2 structured if/else | Parser + type checker + CFG lowering + typed CFG verifier | IMPLEMENTED; regression-gated |
| MXBC v1.0 | Exact canonical SUM_EVEN artifact; strict v1.0 decoder | IMPLEMENTED; narrow vertical slice only |
| MXBC v2.0 canonical binary contract | Owner-authorized fixed-width header/sections/payloads/integrity/version contract | CANONICAL CANDIDATE; Mirror PR #11 |
| MXBC v2.0 encoder, decoder, semantic verifier, executable VM | Canonical source→CFG→bytecode compile, integrity-checked decode, CFG semantic verification, branch/call VM | IMPLEMENTED IN CANDIDATE; exact-head CI gated |

**Important:** MXBC v1 remains the narrow SUM_EVEN vertical slice. The MXBC v2 candidate now adds a separate CFG-backed artifact path; this does not expand or alter v1.

## 4. Normative compatibility rules

### 4.1 Additive source evolution

- v0.2 parser/compiler/CFG modules are additive; they must not silently change v0.1 parsing or execution.
- Existing v0.1 fixtures remain mandatory regression inputs.
- A source construct not supported by a particular compiler path must fail explicitly; it must not be silently reinterpreted as another construct.
- Int and Bool remain distinct. No implicit Bool↔Int conversion is permitted.

### 4.2 Artifact version isolation

- The v1 decoder accepts only its exact supported v1.0 format and canonical artifact subset.
- A v1 decoder must reject major version 2, unknown minor versions, malformed lengths, unsupported flags, corrupt digests, and noncanonical payloads.
- The v2 decoder accepts only major=2, minor=0 and the exact canonical section contract. It must not fall back to v1 decoding.
- Version selection is determined by an explicit, validated version field. No format guessing, magic-only dispatch, fallback, or reinterpretation is permitted.
- A successful v1 decode is not evidence of v2 support. A valid v2 contract document is not evidence of a v2 codec.

### 4.3 No implicit upgrade or downgrade

- Decoding does not upgrade an artifact.
- Encoding does not downgrade a newer IR unless a separately specified and tested lowering contract exists.
- Cross-version conversion requires an explicit converter, documented loss model, and independent tests. No such converter is claimed here.

## 5. Required test gates

| Test ID | Assertion | Required result |
|---|---|---|
| COMPAT-SRC-001 | Existing v0.1 source still executes with its legacy result | PASS |
| COMPAT-SRC-002 | v0.2 Bool equality remains type-correct and executes correctly | PASS |
| COMPAT-CFG-001 | v0.2 if/else source lowers to CFG and passes verifier | PASS |
| COMPAT-CFG-002 | Missing else is rejected by the v0.2 parser | PASS |
| COMPAT-BC1-001 | Canonical v1 artifact decodes to the expected v1 program | PASS |
| COMPAT-BC1-002 | v1 decoder rejects a major-v2 artifact | PASS |
| COMPAT-BC1-003 | v1 decoder rejects corrupt/truncated/noncanonical artifacts | PASS |
| COMPAT-BC2-001 | v2 encoder/decoder/verifier/VM execute a canonical v2 artifact | IMPLEMENTED; 24 focused tests in candidate CI |
| COMPAT-CROSS-001 | v1 and v2 decoders reject each other's artifacts | IMPLEMENTED; bidirectional rejection tested |

The candidate CI also covers deterministic re-encoding, SHA-256 integrity, section canonicality, resource limits, debug-map ownership, nested branches, function calls, and IR/VM differential checks for the shared linear subset. A green run on a prior SHA is not final acceptance for a later candidate SHA.

## 6. Evidence requirements

Every compatibility run must retain:
- exact tested commit SHA;
- CI workflow run ID and job result;
- test IDs and individual outcomes;
- Python/toolchain and runner identity;
- fixture identity and artifact SHA-256 where an artifact is involved.

A PR description, a green run on another SHA, or a successful test on a parent commit cannot be substituted for evidence on the candidate SHA.

## 7. Change control

Any change to the v0.1 or MXBC v1 wire/source semantics requires a separately reviewed compatibility proposal and explicit Owner approval. Additive v0.2/v2 work must preserve this boundary and extend the matrix. If a test fails, the boundary is not met; do not merge or mark the milestone complete.

## 8. CI enforcement\n\nThe repository workflow `.github/workflows/atom-compiler-ci.yml` must run the full test discovery and the explicit v0.1, v0.2 CFG, MXBC v1, and MXBC v2 contract checks on this branch. A run must be associated with the exact head SHA under review.\n\n## 9. Baseline conclusion

This extended candidate establishes the implementation path for v0.1, v0.2 CFG/IR, narrow MXBC v1, and MXBC v2.0. It does not certify MXBC v2 minor versions beyond 0, v1↔v2 conversion, native backends, or a complete self-hosted ATOM language. Final status depends on the exact PR head CI and review.
