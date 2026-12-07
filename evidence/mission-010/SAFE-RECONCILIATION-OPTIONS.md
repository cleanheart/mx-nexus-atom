# Mission 010 — Safe Reconciliation Options

**Date:** 2026-12-07  
**Scope:** Analysis only. No option is implemented by Command 008.

## Confirmed facts

- Canonical authority: `main:docs/architecture/mxbc-v2-binary-contract-v1.0.md`, blob `c01268d49cda864254cd70cc012f9d88e3df7fac`.
- Mission 010 same-path copy: blob `b4b17deb4b117779618c1a7a75c89f56b7e2d05e`.
- The copy was introduced by `bb287956907cec833645eb0fc53a5605a9de0def` (“integrate(mxbc): reuse PR11 v2 contract and VM sources”) and is an ancestor of the approved Reference HEAD `dc6ee807fd33fe04ffea0bdefef1899d9c1a0fe7`. Snapshot `c1cd5769b0762752a9988aebd7a0a39f2f01bd90` is one commit after that reference and still contains the same blob.
- Thus the discrepancy predates the Mission 010 snapshot; it was not introduced by Command 007 docs commits.
- All options preserve the frozen `main` blob. Owner selection is required before any option is applied.

## Option A — Canonical Copy Alignment

**Action if approved:** Replace only the Mission 010 branch's duplicate contract path with byte-identical content from the frozen `main` blob. Do not modify `main`, Mission 008/009, PR #11, or source files.

**Advantages:** One authoritative document at the expected path; straightforward blob-equality gate; reduces risk that future engineers follow the candidate's conflicting “normative” claims.

**Risks:** Removes candidate text from that path in the Mission 010 branch (Git history remains); requires a reviewed docs-only commit and provenance record.

**Git impact:** One docs-only commit modifying only `docs/architecture/mxbc-v2-binary-contract-v1.0.md` on Mission 010. No main/source/test changes.

**Compatibility impact:** No wire-format or runtime change. Best future clarity if CI asserts the branch file's blob/content equals the frozen canonical blob.

## Option B — Canonical Reference Pinning

**Action if approved:** Leave the branch copy untouched; pin canonical blob SHA `c01268d49cda864254cd70cc012f9d88e3df7fac` as the only normative identity in implementation metadata, fixtures and tests.

**Advantages:** Preserves candidate copy and history; explicit immutable SHA improves audit traceability; avoids editing the branch copy.

**Risks:** Two documents remain at the same canonical-looking path, one still says it is normative. A SHA alone does not make the contract available to offline builds; deterministic fixture/object availability is required. A test that checks only a hard-coded SHA may not prove implementation semantics.

**Git impact:** Likely multiple source/test/metadata files on Mission 010; no change to divergent copy or main.

**Compatibility impact:** No wire-format change if correctly implemented, but greater operational complexity and risk of a disconnected pin.

## Option C — Documentation-Only Reference Correction

**Action if approved:** Leave divergent copy untouched and add explicit non-canonical status, path and blob SHA to ADR/traceability documentation. Declare frozen main blob as sole normative authority.

**Advantages:** Smallest immediate change; preserves the candidate verbatim for forensic purposes; no source or test changes.

**Risks:** The branch file itself continues to call itself normative; direct readers and tools may still be misled. Documentation elsewhere can be missed. No executable enforcement.

**Git impact:** Docs-only commit(s) on Mission 010; no contract copy/source/main changes.

**Compatibility impact:** No wire-format change; lowest immediate diff but leaves ongoing ambiguity.

## Comparison

| Criterion | A — Align | B — Pin | C — Docs correction |
|---|---|---|---|
| Canonical path unambiguous | Strong | Weak/medium | Medium |
| Preserves divergent copy in branch | No (history remains) | Yes | Yes |
| Source/test changes | No | Likely | No |
| Offline reproducibility | Strong | Needs fixture/object strategy | Weak |
| Human/tool ambiguity | Lowest | Highest | Medium/high |
| Immediate Git scope | One doc file | Multiple files possible | Docs only |
| Wire-format change | None | None | None |

## Coordinator assessment — not an Owner decision

Option A offers the clearest implementation branch: the expected contract path is byte-identical to the frozen reference, while the candidate remains recoverable through Git history and PR #11 lineage. Option C is least disruptive but leaves a conflicting normative-looking file. Option B is possible but requires a concrete offline pin/fixture design.

**No option is selected or applied. Owner decision required.**
