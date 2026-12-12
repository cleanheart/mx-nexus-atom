# Engineer Self-Adversarial Review — MX-ATOM v0.9 Identity Architecture

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Implementation/test snapshot: a089821d964f45a9217fb052e82c239a656ac3be

## 1. Root cause

The old v0.9 path inherited positional Function IDs from semantic_core_v06, normalized backend names as $fnN, compared decoded records by index, and mapped CLI names with enumerate(decoded.functions). These paths shared the same order assumption.

The new v0.9 path derives stable Function IDs from canonical module/name/parameter-type data, uses identity-derived backend symbols, binds source and artifact through a versioned manifest, and verifies decoded CALL targets by decoded backend symbol. The legacy v0.6/v0.8 paths remain separate; this repair is scoped to v0.9.

## 2. Challenge questions

1. Did I merely replace indexes with source names? No. The stable ID is a canonical namespace/name/parameter-type digest; the source name is a checked provenance attribute; backend symbol is derived from the ID.
2. Is identity independent of declaration order? Yes, tested with source declaration permutations and an independent identity oracle.
3. Is backend index still present? Yes, as MXBC v2.0's required artifact-local locator. It is explicitly not used to generate or infer stable identity.
4. Can the decoded verifier recover identity without the manifest? No. The backend symbol carries the digest, but the source name, ABI provenance and exact source/artifact relationship require the sidecar. Missing manifest fails closed.
5. Is the manifest signed? No. SHA-256 provides integrity/linkage, not signer authenticity. Trusted CI and external attestation remain separate PARTIAL controls.
6. Does the verifier use the same identity logic as the compiler? Yes, the production verifier reuses source analysis; this is not fully independent. Separate test oracle code independently recomputes fixture identities and decoded CALL edges, and a separate BFS oracle validates SCC reachability.
7. Is raw backend record reordering accepted? No, if it violates the frozen v2.0 source declaration-order rule. The adversarial test confirms rejection. Recompiling a reordered source preserves stable IDs while changing artifact-local ordinals.
8. Are duplicate calls preserved? Yes. Occurrence multiset and unique graph edge set are separate.
9. Is all source-to-instruction provenance preserved? No. v0.9 currently binds Function declarations and Call occurrences; full per-instruction provenance for all non-CALL operations remains a known gap.
10. Are real module namespace collisions tested? No. The current source language has no module declarations.
11. Are arbitrary property-based graphs tested? No. Deterministic metamorphic fixtures and BFS checks are present; Hypothesis-style generation is future work.
12. Did I run Gemini or other independent AIs? No. Gemini review and multi-provider independent review remain NOT VERIFIED.

## 3. Regressions and corrective learning

- Initial Push CI failed because a legacy test still expected the old $fn0 backend symbol. The test was updated to assert stable identity-derived symbols.
- A subsequent CI run exposed an incorrectly escaped regular expression in the independent decoded-symbol oracle. The test regex was corrected and rerun.
- An early backend-reorder test accepted a reordered artifact. Review of the frozen v2.0 contract showed this violated the source-order Function ID rule. The verifier now checks the locator against source declaration order, and the adversarial test requires rejection.
- No failure was reported as PASS. Final passing CI must be tied to its own exact SHA.

## 4. Remaining defects / risks

- Full instruction-level Source→AST→IR/CFG→MXBC provenance is incomplete in v0.9.
- Sidecar authenticity requires a trusted signature/attestation layer; current hashes alone are insufficient.
- No true module system, import identity or overload resolution exists.
- The independent parser oracle is limited to simple fixture declarations.
- Property-based graph generation and identity-specific maximum resource boundary tests remain open.
- Backend symbols are opaque in runtime traces; verified tooling must translate them to source names.

## 5. Self-review verdict

The positional identity defect in the v0.9 compilation path is repaired and covered by real Push CI. The architecture is not complete enough to claim all provenance or independent-review requirements are closed. Final mission verdict must therefore be PARTIAL unless the remaining provenance, namespace and independent-review requirements are explicitly accepted as deferred scope.
