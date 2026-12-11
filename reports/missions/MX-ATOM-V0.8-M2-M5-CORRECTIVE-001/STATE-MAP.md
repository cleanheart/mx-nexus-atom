# MX-ATOM V0.8 — M2/M5 Corrective Mission — Phase 0 State Map

Repository: `cleanheart/mx-nexus-atom` (private)
Audit date: 2026-12-11 (Asia/Dhaka)
Scope: read-only live GitHub/local state audit before corrective engineering.

## 1. Repository access

- Viewer permission: `ADMIN` (`viewerCanAdminister: true`).
- Default branch: `main`.
- No `production` branch or tag exists in the repository. There are no repository tags.
- No production ref was changed. Main and the frozen MXBC v2 contract were not modified by this audit.

## 2. Live ref state (exact 40-character SHAs)

| Ref | SHA | Role |
|---|---|---|
| `main` | `7f2d7894e438123684e755031c279aa95191b69a` | default/main, unchanged |
| `mission/atom-v0-7-core-001` | `0f8480e309cf039101b019483f678a9455980a23` | PR #34 merge commit; current V0.8 integration branch |
| `mission/atom-v0-8-prep-001` | `fc25c9db73db4c2b8b131c7ee1e7836226beab5b` | PR #34 head / M2-M5 repair branch tip |
| `mission/m2-m5-repair-20261211` | `fc25c9db73db4c2b8b131c7ee1e7836226beab5b` | stale M2/M5 repair branch, same tip as prep |
| `repair/m2-m5-v08-20261211` | `474b7d76e0931b1b4e492548a403b48b341c4c4b` | older stale repair branch, behind prep |
| `mission/atom-v0-8-semantic-hardening-001` | `d0e46a08354f6dd34253dcd169de7fa5182ef117` | PR #35 head |

## 3. Pull request state

| PR | State | Merge commit | Merged at | Base | Head |
|---|---|---|---|---|---|
| #34 `MX-ATOM V0.8 — Semantic Hardening and Native Runtime Preparation` | `MERGED` | `0f8480e309cf039101b019483f678a9455980a23` | `2026-12-11T08:29:43Z` | `03577720d11786bdb8a5cc56ad83c23bbb2b4692` at merge time; branch tip now `0f8480e309cf039101b019483f678a9455980a23` | `fc25c9db73db4c2b8b131c7ee1e7836226beab5b` |
| #35 `[DRAFT] ATOM v0.8 semantic identity and hardening` | `MERGED` | `adfd12c0fc1ffa693622b7dd8344c94adfef2785` | `2026-12-10T14:31:06Z` | `d0e061808b79a0e02e79210cee5a8b6fd1db9378` | `d0e46a08354f6dd34253dcd169de7fa5182ef117` |

PR #34 is a historical merged fact. It is not reopened, rebased, or modified by this mission. The stale `BLOCKERS.md` / `SHA-MANIFEST.txt` claim that PR #34 is `OPEN / UNMERGED` is incorrect against live GitHub and must be corrected in documentation.

## 4. Frozen MXBC v2 contract

Path: `docs/architecture/mxbc-v2-binary-contract-v1.0.md`

Blob SHA on all audited refs:

- `main`: `c01268d49cda864254cd70cc012f9d88e3df7fac`
- `mission/atom-v0-7-core-001`: `c01268d49cda864254cd70cc012f9d88e3df7fac`
- `mission/atom-v0-8-prep-001`: `c01268d49cda864254cd70cc012f9d88e3df7fac`
- `mission/m2-m5-repair-20261211`: `c01268d49cda864254cd70cc012f9d88e3df7fac`

The contract is frozen. No corrective commit may modify it.

## 5. Current Actions evidence (pre-corrective baseline)

| Run | ID | Event | Head branch | Exact tested SHA | Conclusion |
|---|---:|---|---|---|---|
| #556 | `48745327735` | push | `mission/atom-v0-7-core-001` | `0f8480e309cf039101b019483f678a9455980a23` | SUCCESS |
| #557 | `48745331094` | pull_request | `mission/atom-v0-7-core-001` | `0f8480e309cf039101b019483f678a9455980a23` | SUCCESS |
| #554 | `48745174561` | push | `mission/atom-v0-8-prep-001` | `fc25c9db73db4c2b8b131c7ee1e7836226beab5b` | SUCCESS |
| #555 | `48745181445` | pull_request | `mission/atom-v0-8-prep-001` | `fc25c9db73db4c2b8b131c7ee1e7836226beab5b` | SUCCESS |
| #553 | `48743921092` | push | `mission/m2-m5-repair-20261211` | `fc25c9db73db4c2b8b131c7ee1e7836226beab5b` | SUCCESS |
| #552 | `48743702440` | push | `mission/m2-m5-repair-20261211` | `93e924d851c1bffe9a402b602d61f4dfff8c87d4` | SUCCESS |

These runs are the pre-corrective baseline. They are not evidence for the new corrective SHA; new commits require new runs.

## 6. Local baseline

- Local checkout: `/c/Users/Heart/mx-nexus-atom`.
- Corrective branch created locally: `mission/m2-m5-corrective-20261211`, tracking `origin/mission/atom-v0-7-core-001`.
- Baseline full suite on `0f8480e309cf039101b019483f678a9455980a23`: `Ran 767 tests`, `OK`, 40.220s.
- The baseline log is kept as `.corrective-baseline.log` (untracked local evidence file, not committed).

## 7. Corrective work state

- Four concurrent subagents were dispatched with disjoint scopes: M2 reducer correctness, M5 provenance/identity, adversarial regression tests, and independent regression/evidence review.
- This phase 0 map was written before the corrective commits. The implementation,
  tests, workflow and evidence are committed in `mission/m2-m5-corrective-20261211`;
  the final QA report records the commit SHA, PR state and CI evidence. No merge,
  revert, release, deploy, force-push or branch deletion has been performed.
- The final corrective PR must target `mission/atom-v0-7-core-001` at `0f8480e309cf039101b019483f678a9455980a23`, must not merge without Project Owner approval, and must not modify main, Production, or the frozen contract.