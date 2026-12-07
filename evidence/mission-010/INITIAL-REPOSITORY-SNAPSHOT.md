# Mission 010 — Initial Repository Snapshot

**Mission:** MX-ATOM-MXBC-CANONICAL-CONTRACT-RECONCILIATION-P0-010  
**Captured:** 2026-12-07  
**Repository:** cleanheart/mx-nexus-atom

## Reference state

| Item | Observed state |
|---|---|
| Default branch | main |
| main HEAD | `7f2d7894e438123684e755031c279aa95191b69a` |
| Mission 009 reference branch | `fix/independent-verifier-review-p0-009` |
| Mission 009 branch HEAD / report SHA | `1e0e1fde580db30afb8994aef310057822c7e9be` |
| Mission 009 tested source/test SHA | `0918cc71ff0f8410f4d71aeeb005e50dbf7d2954` |
| Mission 008 reference branch HEAD | `086a2459e63973e54dcfcfd143118d2ba274418c` |
| PR #11 | Open, unmerged, non-draft; head `78fb811c0437664657c4175ff5d4f3663bfdc6de` |
| PR #5 | Open, unmerged, draft; head `6dc78dc372448e7f066db1bc4099116107f04f50` |
| PR #6 | Open, unmerged, draft; head `43ad786df8682c336a7b9d71ba06aa4abb09c095` |
| PR #7 | Open, unmerged, draft; head `6d24b9fdfab4b90d3791e00be0555d8dad72c78d` |
| GitHub Releases | API returned an empty release list at audit time |
| MXBC binary fixtures in Mission 009 tree | No committed `.mxbc` or named golden binary fixture files found in the 237-entry recursive tree |
| External consumers | Not established by repository evidence; absence of a public release does not prove absence of private/external use |

## Contract documents

1. `main:docs/architecture/mxbc-v2-binary-contract-v1.0.md` is the frozen 16-byte CONSTANTS / 2-byte TYPES-record / 24-byte DEBUG / u16+u16 INTEGRITY contract. Git blob: `c01268d49cda864254cd70cc012f9d88e3df7fac`.
2. `fix/independent-verifier-review-p0-009:docs/architecture/mxbc-v2-binary-contract-v1.0.md` is a different candidate document describing 12-byte CONSTANTS / 1-byte TYPES entries / 16-byte DEBUG / u32 INTEGRITY algorithm. Git blob: `b4b17deb4b117779618c1a7a75c89f56b7e2d05e`.
3. PR #11 added the second document as a new file and its description calls it an owner-authorized canonical candidate. PR #11 remains unmerged. Mission 010's current Owner Directive identifies the frozen main document and explicitly says Mission 009 implementation is not automatically canonical. This mission therefore treats the main document as the controlling baseline pending any later explicit Owner decision.

## Safety

- Mission 010 branch was created from Mission 009 report SHA `1e0e1fde580db30afb8994aef310057822c7e9be`.
- New branch: `fix/mxbc-canonical-contract-reconciliation-p0-010`.
- No source implementation, Mission 009 evidence, Mission 008 branch, PR #5/#6/#7/#11, or main was modified during this read-only audit.
- No merge, release, publish, or production action was performed.
