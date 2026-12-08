# MX-ATOM P0-011 Continuous Repair — Evidence Record

- Mission: MX-ATOM-P0-011-CONTINUOUS-REPAIR-001
- Authorized baseline: 373275f5153abac907ae693b6709670be1fdae8a
- Prototype source commit: d23f5eb3d23894bb1a45165dbf78ae6acb0f2d9b
- Original prototype branch HEAD: f176542eac1f1ecc1e8af773717f9e5bee5d6960
- Mission branch: mission/atom-p0-011-continuous-repair-001
- Validated code/test SHA: fc2f5cf95ad19a3debda7e4382fdc4310a2b730b
- Experimental CI: Run #8, ID 48112519346 — PASS
  https://github.com/cleanheart/mx-nexus-atom/actions/runs/48112519346
- Full regression: Run #250, ID 48112519355 — PASS
  https://github.com/cleanheart/mx-nexus-atom/actions/runs/48112519355
- Draft review PR: #17 — OPEN / DRAFT / NOT MERGED
  https://github.com/cleanheart/mx-nexus-atom/pull/17

The original prototype source commit remains intact. All mission changes are additive on the separate mission branch. No merge, release, deployment, or production promotion was performed.

## Finding P011-CLEANUP-001

Root cause: the original symbolic CFG builder propagated abrupt Return outcomes without appending exited lexical scopes. Consequently, return could bypass KILL cleanup for nested body locals, counted-loop initializer locals, and function locals.

Repair:
- Return outcomes now carry their pending exited-scope slots.
- The return expression is evaluated into a hidden typed local before cleanup.
- Cleanup edges kill exited lexical locals, then transfer to a dedicated Return block that reads the saved value.
- Nested loop returns accumulate each exited loop scope.
- Acceptance test 07 now verifies the saved return value and exactly-once cleanup for function, for-initializer, and loop-body locals.
- Acceptance test 10 was updated to account for the additional function-scope KILL. Its first CI failure was a stale expected cleanup-count assertion, not a new runtime failure.

Changed implementation commit: 2fff64e5e882871a8caf98204046a9ba367e5ba7.
Test commits: 19b05c9be414fd5a2edddd2fac69d09cde295368 and fc2f5cf95ad19a3debda7e4382fdc4310a2b730b.
Focused and full CI after the correction: PASS.

No repeated blind patching was used. The failing test was reproduced in GitHub Actions, its exact assertion mismatch was read from job logs, and the expectation was corrected to reflect the additional function-scope cleanup.
