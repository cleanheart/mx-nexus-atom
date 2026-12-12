# MX-ATOM Review 002 — SHA and CI Evidence Manifest

## Current repository
- Main HEAD: `7f2d7894e438123684e755031c279aa95191b69a`
- Main existing frozen binary contract blob: `c01268d49cda864254cd70cc012f9d88e3df7fac`

## Pull requests and exact-head CI

| PR | Current Head SHA | CI Run | Job-log tested SHA | Result | SHA match? |
|---|---|---:|---|---|---|
| #4 | `eec4c7f043fb7e08432b94029f7766fde83cf3da` | [46490741048](https://github.com/cleanheart/mx-nexus-atom/actions/runs/46490741048) | `c3fd3e6c913e32666522af3aa58edf134bb6be1f` | 13/13 pass | NO |
| #5 | `6dc78dc372448e7f066db1bc4099116107f04f50` | [47332275291](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47332275291) | `6dc78dc372448e7f066db1bc4099116107f04f50` | 308 + 17 + 9 + 13 tests pass | YES |
| #6 | `43ad786df8682c336a7b9d71ba06aa4abb09c095` | [47333516085](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47333516085) | `43ad786df8682c336a7b9d71ba06aa4abb09c095` | 318 + 17 + 9 + 13 + 19 + 14 tests pass | YES |
| #7 | `6d24b9fdfab4b90d3791e00be0555d8dad72c78d` | [47694841384](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47694841384) | `6d24b9fdfab4b90d3791e00be0555d8dad72c78d` | 338 + focused suites pass | YES |
| #11 | `78fb811c0437664657c4175ff5d4f3663bfdc6de` | [47697177877](https://github.com/cleanheart/mx-nexus-atom/actions/runs/47697177877) | `104ccc1008da6e7f919cbd7d20d9c48c129141a7` | 362/362 + 24/24 MXBC v2 pass | NO |

Pull-request event runs for #5, #7, and #11 also tested merge refs rather than exact head SHAs; where an exact-head Push run exists (#5–#7), that Push run is the accepted SHA evidence. PR #4 has no exact-head run identified. PR #11 has no exact-head Push run identified for its `mission/*` branch.

## Relevant source blobs
- PR #4 `mx/arabic_evidence.py`: `ad36f0de4f99e3893e48654d898df39a20af38c3`
- PR #5 `mx/ir_v2.py`: `8e612a3577d24bced98033ad2840e1792cef6885`
- PR #5 `mx/runtime_v2.py`: `0f6187d381a42221768f041e3031d72641cb6e3f`
- PR #6 `mx/control_flow_compiler_v2.py`: `6a945ef8fccb112a74f8788ba44d6f314bb346e6`
- PR #7 `mx/control_flow_v2.py`: `2db6ee1cf03a7927ae1f2a78f4be9bc493ee596d`
- PR #11 `mx/bytecode_v2.py`: `db7bb9198dedaa12ca17140c3811612229a825ce`
- PR #11 `mx/runtime_mxbc_v2.py`: `4eacfa89f98002b93ad513647e422e9217cd180a`
- PR #11 candidate contract: `b4b17deb4b117779618c1a7a75c89f56b7e2d05e`

All findings are source-review results; tests not executed specifically for a finding are explicitly marked DISPUTED or NOT_VERIFIED.
