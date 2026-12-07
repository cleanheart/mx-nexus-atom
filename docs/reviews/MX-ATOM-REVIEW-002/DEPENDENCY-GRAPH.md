# MX-ATOM Review 002 — PR Dependency Graph

Repository: `cleanheart/mx-nexus-atom`  
Main at audit: `7f2d7894e438123684e755031c279aa95191b69a`

```mermaid
flowchart TD
  P4["PR #4 — independent evidence/architecture tests"]
  MAIN["Main branch"]
  P5["PR #5 — v0.1 compiler + v0.2 frontend/IR"]
  P6["PR #6 — parser/typechecker + CFG control flow"]
  P7["PR #7 — CFG verifier hardening"]
  P11["PR #11 — MXBC v2 codec + VM"]
  P4 -. "independent; based on Main" .-> MAIN
  MAIN --> P5
  P5 --> P6
  P6 --> P7
  P7 --> P11
```

## Verified ancestry
- PR #4 base is `main`; it is independent of #5–#7/#11. Compared with current Main: 5 commits ahead, 12 behind; merge base `0be53a7af9f91d3c9344f72c638b3a0fd391a68a`.
- PR #5 base is `main`; 42 commits ahead and 1 behind current Main from merge base `10851ece0c7def258e8570d77eb39dc1b571edf4`.
- PR #6 base is PR #5 head `6dc78dc372448e7f066db1bc4099116107f04f50`; 16 commits ahead, 0 behind.
- PR #7 base is PR #6 head `43ad786df8682c336a7b9d71ba06aa4abb09c095`; 16 commits ahead, 0 behind.
- PR #11 base is PR #7 head `6d24b9fdfab4b90d3791e00be0555d8dad72c78d`; 42 commits ahead, 0 behind.

## Integration rules
1. PR #4 can be evaluated independently; update against current Main and run exact-head CI before merge.
2. PR #5 is the foundational dependency for #6, #7, and #11. It must be corrected and accepted first.
3. PR #6 is an incremental branch, not a standalone patch against Main. Integrate only after #5.
4. PR #7 is incremental over #6. Its stack-depth limit is missing in the #7 revision; preserve the #11 fix or backport and test it.
5. PR #11 is incremental over #7 and cannot be merged independently. It also has a CRITICAL binary-contract conflict with the existing Main file at the same path.

No PR was merged during this review.
