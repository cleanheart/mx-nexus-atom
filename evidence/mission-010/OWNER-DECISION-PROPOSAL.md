# Mission 010 — Owner Decision Proposal (Revised)

**Mission:** `MX-ATOM-MXBC-CANONICAL-CONTRACT-RECONCILIATION-P0-010`  
**Status:** OWNER DECISIONS RECORDED — IMPLEMENTATION BLOCKED PENDING FINAL APPROVAL  
**Revision:** 2  
**Controlling frozen contract:** `main:docs/architecture/mxbc-v2-binary-contract-v1.0.md`  
**Frozen contract blob:** `c01268d49cda864254cd70cc012f9d88e3df7fac`

## 1. Owner decision record

The Project Owner's Mission 010 decision is recorded as follows:

1. **Version Policy — Option A accepted as the proposed canonical direction.** The existing Frozen MXBC v2.0 Contract remains the Canonical Reference. No new wire-format revision or version is authorized.
2. **KILL_LOCAL — Option A selected.** Preserve the frozen semantics: the bytecode verifier clears the local's initialized bit in its abstract state; VM execution of KILL_LOCAL is a deterministic no-op.
3. **KILL_LOCAL Option B is not authorized.** Runtime clearing/uninitializing is a semantic change and must not be implemented or described as approved.
4. **Implementation remains prohibited** until the Project Owner gives final approval after reviewing this revised ADR and decision package.

This decision record does not claim that the current candidate implementation already conforms. The implementation conflict is identified explicitly below and remains open until the post-approval implementation correction is independently verified.

## 2. Normative baseline and field-by-field traceability

The only controlling frozen v2.0 reference for this mission is the document on `main` with blob SHA `c01268d49cda864254cd70cc012f9d88e3df7fac`. The divergent candidate contract document on the Mission 009 / PR #11 line is not controlling and must not be used to redefine v2.0.

| Contract decision | Frozen v2.0 requirement | Encoder | Decoder | Verifier | Runtime | Current status |
|---|---|---|---|---|---|---|
| Header | Fixed 24-byte header; v2.0; zero flags/reserved; exact total size | Candidate emits 24-byte header | Candidate validates header/size | Receives decoded program | Executes only after decode/verify | Candidate alignment reported; revalidate against frozen fixture |
| Section envelope/order | 8-byte envelope; IDs 1..6; DEBUG optional; INTEGRITY final | Candidate emits ordered sections | Candidate checks section framing/order | Semantic layer receives decoded sections | No direct section parsing | Candidate alignment reported; revalidate |
| CONSTANTS | u32 count; 16-byte records; u8 type + 7 zero reserved + 8-byte value; signed numeric Int order; Bool false then true | Mission 009 candidate emits 12-byte records and sorts Int by raw LE bytes | Candidate expects 12-byte records and raw-byte canonical ordering | Verifies references/types after decode | Uses decoded constants | **CONFLICT:** encoder/decoder must be corrected after approval |
| TYPES | u16 count and two (type_id u8, reserved u8) records; exact 6-byte payload | Candidate emits 4-byte payload with one-byte IDs | Candidate expects 4-byte payload | Checks supported type semantics | Uses Int/Bool runtime types | **CONFLICT:** encoder/decoder must be corrected after approval |
| FUNCTIONS | Frozen declaration order and field sequence; u16 parameter count; no explicit code_start/code_count fields; 12-byte block descriptors | Candidate uses u8 parameter count and adds explicit code range fields | Candidate parses candidate-specific layout | Validates reconstructed function/CFG semantics | Executes reconstructed functions | **CONFLICT:** encoder/decoder must be corrected after approval; code ranges derive from ordered block descriptors |
| CODE | u32 count; 16-byte instruction records; opcode/flags/reserved/three u32 operands | Candidate emits fixed 16-byte records | Candidate validates opcode and operand shape | Validates instruction semantics | Executes verified instructions | No layout discrepancy identified in Mission 009 audit; revalidate |
| DEBUG | Optional; u32 count; 24-byte records with six u32 fields including source_start/source_end | Candidate emits 16-byte records | Candidate expects 16-byte records | Debug data must not affect semantic verification | Debug metadata must not affect execution | **CONFLICT:** encoder/decoder must be corrected after approval |
| INTEGRITY | 36 bytes: u16 algorithm=1, u16 digest_length=32, SHA-256[32] | Candidate emits u32 algorithm + digest[32] | Candidate parses u32 algorithm and fixed digest | Digest gate precedes semantic verification | Execution only after digest/verification gates | **CONFLICT:** encoder/decoder must be corrected after approval |
| KILL_LOCAL | Verifier clears initialized bit; VM execution deterministic no-op | Encodes opcode and local slot | Decodes opcode/operand | Must clear initialized bit in abstract state; reject later LOAD until STORE | **Currently clears runtime local value** in Mission 009 candidate | **SEMANTIC CONFLICT:** runtime must be corrected to no-op only after final approval; no change now |
| Resource limits | Frozen hard maxima in §7 | Must reject/avoid over-limit encoding | Must validate before allocation/slicing | Must enforce semantic limits | Must enforce stack/call/step limits | Mission 009 covers selected runtime limits; complete per-resource boundary evidence still required |
| Integrity/authenticity | SHA-256 detects byte changes, not producer identity or safety | Emits digest | Verifies digest | Still independently verifies semantics | Must not treat digest as trust/authentication | Contract distinction is explicit; retain it |
| v1/v2 isolation | Separate decoders; no fallback or reinterpretation | Emits v2 only | v2 decoder rejects non-v2 | Verifies decoded v2 | Executes only verified v2 | Preserve; include cross-version tests |

### Meaning of the status column

The table records the actual Mission 009 candidate behavior against the frozen main contract. A test passing against the candidate's own layout does not prove conformance to the frozen contract. “Candidate alignment reported” is not a final PASS and must be independently revalidated against frozen golden fixtures.

## 3. Seven original findings — decision and required correction

| Finding | Owner decision / normative outcome | Required post-approval action |
|---|---|---|
| CONSTANTS record size | Frozen 16-byte record | Correct encoder and decoder to 7 reserved zero bytes |
| TYPES payload | Frozen 6-byte payload | Correct encoder and decoder to two 2-byte records |
| FUNCTIONS layout | Frozen field order and u16 parameter count | Remove candidate-only serialized code-range fields; derive coverage from block descriptors |
| DEBUG layout | Frozen 24-byte record | Correct encoder/decoder to six u32 fields |
| INTEGRITY layout | Frozen u16 + u16 + 32-byte digest | Correct encoder/decoder to `<HH32s`; require (1,32) |
| Constant ordering | Signed numeric Int ordering | Correct encoder and decoder canonical-order checks; add boundary vectors |
| KILL_LOCAL | Option A: verifier invalidates abstract initialized state; VM is no-op | Change runtime handler only after final approval; test verifier/runtime contract separately |

## 4. KILL_LOCAL — final normative interpretation

**Selected: Option A — preserve Frozen v2.0 semantics.**

- The verifier's abstract local-state transition clears the initialized bit for the selected slot.
- A subsequent LOAD_LOCAL on that control-flow path is rejected by verification unless a STORE_LOCAL reinitializes the slot first.
- The VM's KILL_LOCAL instruction has no runtime local-value mutation and no operand-stack effect: it is a deterministic no-op.
- KILL_LOCAL does not trap merely because the runtime slot currently contains no value; static validity is enforced by the verifier.
- STORE_LOCAL can initialize/update the local according to the ordinary runtime rules.
- No runtime clear-and-uninitialize behavior is authorized.

The Mission 009 runtime currently executes `locals_[arg] = None` for KILL_LOCAL (and the corresponding runtime path must be checked for parity). This is incompatible with the frozen VM no-op rule. This discrepancy is not being hidden or waived. It remains an open implementation defect until corrected and tested after final approval.

## 5. Version and compatibility policy

**Owner-selected direction: Option A — Frozen v2.0 Contract.**

- No new version, revision, compatibility mode, fallback parser, or dual-format transition is authorized.
- Mission 009 / PR #11 candidate layout is not canonical v2.0.
- Existing Mission 009 source and evidence remain immutable historical evidence.
- Repository audit found no GitHub Release and no committed standalone `.mxbc` fixture in the audited Mission 009 tree. This does not establish that no private artifact or external consumer exists.
- Any later discovery of external consumers or distributed candidate artifacts must be reported to the Owner before any migration or compatibility decision.

## 6. Integrity and producer authentication

Retain the frozen 36-byte SHA-256 integrity payload. The digest provides byte-integrity checking only; it does not authenticate a producer, establish provenance, or prove semantic safety. Digital signatures remain outside v2.0 and are not introduced by this mission.

## 7. Implementation gate and acceptance condition

**No implementation has been authorized by this decision record.** Until final Owner approval:
- do not modify encoder, decoder, verifier, runtime, opcode semantics, or the frozen specification;
- do not change canonical version or wire format;
- do not mark the contract/implementation as reconciled;
- continue only documentation, read-only audit, and test/evidence planning.

After final approval, the candidate may be implemented against the frozen contract. Mission 010 cannot receive `VERIFIED_PASS` until every conflict in the traceability table is resolved in source and proven by tests, fixtures, demonstrations, exact-SHA CI, and independent review.

**Current verdict:** `OWNER_DECISION_REQUIRED` for final implementation authorization; contract/implementation conformance is not yet achieved.
