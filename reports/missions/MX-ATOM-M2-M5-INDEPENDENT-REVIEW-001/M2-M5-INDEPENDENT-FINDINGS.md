# M2/M5 Independent Findings Register

**Frozen candidate:** `34a1c82804b51f501aa38c30cb566a2f52a2fd5d`  
**Actual external independent reviewer reports received:** 0 of 4  
**Register status:** NO REVIEWER FINDINGS RECEIVED — NOT A CLEAN REVIEW

## Findings carried forward for revalidation

These are prior audit findings/observations, not fresh Reviewer A–D submissions. Each must be reproduced at the frozen SHA before acceptance or closure.

| ID | Area | Prior severity | Prior observation | Required current-head revalidation |
|---|---|---|---|---|
| HIST-M5-DIGEST-01 | M5 identity binding | MEDIUM | At `f36cade8...`, forged semantic/provenance digest fields plus recomputed outer chain were accepted. | Re-run old reproduction and new 5-test suite at `34a1c828...`; confirm valid build remains accepted. |
| HIST-M2-OPCODE-01 | M2 minimizer | Prior audit considered repaired at #36 | Historical #34 same-delta SUB candidate was selected for ADD failure. #36 uses construct identity and has same-delta tests. | Re-run `repro34_m2_same_delta_opcode.py`; inspect source-derived identity and independent oracle. |
| HIST-M5-CROSS-SOURCE-01 | M5 source binding | Prior audit considered repaired at #36 | Historical #34 cross-source MXBC/CFG swap was accepted. #36 source rebuild comparison is claimed to reject. | Re-run `repro34_m5_cross_source.py` at `34a1c828...`; verify substitution is rejected after recomputing dependent digests. |
| HIST-M5-GUARD-WIRING-01 | Compiler architecture | Historical #35 concern | Standalone `validate_instruction_provenance` was reportedly not invoked by compile entry. | Re-run `repro35_guard_not_wired.py` at `34a1c828...`; decide whether source-map rebuild and `verify_provenance_chain_v08` provide the intended equivalent guard. |
| HIST-MALFORMED-GRAPH-01 | Graph input contract | Historical #35 concern | Prior reproduction reported raw TypeError for malformed graph inputs. | Re-run `repro35_graph.py` at `34a1c828...`; verify declared public exception contract. |

## Current implementation observations (not independent approval)

- M5 `_verify_identity_binding` reconstructs expected semantic and provenance digests and compares both to stored identity fields (source lines 285–320 at frozen SHA).
- It also requires the canonical record to equal the complete expected semantic record.
- `compile_source_v08` invokes `verify_provenance_chain_v08` after backend emission (lines 393–436); module documentation explicitly describes the gate as post-emission defense-in-depth.
- M2 minimizer has a source-derived construct-identity path (source lines 420–455 and 516 onward); tests include same-delta/different-opcode cases.
- `validate_instruction_provenance` appears as a definition in `mx/graph_hardening_v08.py` and is imported/called in semantic identity tests; a static search found no invocation from compiler implementation modules. This is an open architecture review question, not a confirmed defect by itself because the compiler separately rebuilds and checks source maps.

## Reviewer report status

No report has been submitted by Reviewer A, B, C or D. Therefore no new Critical/High/Medium/Low finding can honestly be attributed to those reviewers. The prior audit finding HIST-M5-DIGEST-01 motivated the repair and is not counted as one of the four fresh reviews.