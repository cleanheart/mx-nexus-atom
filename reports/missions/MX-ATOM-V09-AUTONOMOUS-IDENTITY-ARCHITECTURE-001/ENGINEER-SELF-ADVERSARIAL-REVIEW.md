# Engineer Self-Adversarial Review — MX-ATOM v0.9 Identity Architecture

Mission: MX-ATOM-V09-AUTONOMOUS-IDENTITY-ARCHITECTURE-001
Implementation/test snapshot: a089821d964f45a9217fb052e82c239a656ac3be

## 1. Root cause

The old v0.9 path inherited positional Function IDs from semantic_core_v06, normalized backend names as $fnN, compared decoded records by index, and mapped CLI names with enumerate(decoded.functions). Those paths shared the same order assumption.

The new v0.9 path derives stable Function IDs from canonical module/name/parameter-type data, uses identity-derived backend symbols, binds source and artifact through a versioned manifest, and verifies decoded CALL targets by decoded backend symbol. Legacy v0.6/v0.8 paths remain separate; repair is scoped to v0.9.

## 2. Challenge questions

1. Did I merely replace indexes with source names? No. Stable ID is a canonical namespace/name/parameter-type digest; source name is a checked provenance attribute; backend symbol derives from the ID.
2. Is identity independent of declaration order? Yes, tested with permutations and independent identity oracle.
3. Is backend index still present? Yes, as MXBC v2.0's required artifact-local locator. It is not used to generate or infer stable identity.
4. Can decoder recover source identity without manifest? No. Symbol carries digest, but source name, ABI provenance and exact source/artifact relationship require sidecar. Missing manifest fails closed.
5. Is manifest signed? No. SHA-256 provides integrity/linkage, not signer authenticity.
6. Does production verifier share identity logic with compiler? Yes. Separate test oracle independently recomputes fixture identities and decoded CALL edges, but production verifier alone is not independent.
7. Is raw backend record reordering accepted? No, if it violates frozen v2.0 source-order rule. Recompiling source permutation preserves stable IDs.
8. Are duplicate calls preserved? Yes. Occurrence multiset and unique edge set are separate.
9. Is all source-to-instruction provenance preserved? No. Function and Call provenance are present; full per-instruction provenance for all non-CALL operations remains a gap.
10. Are real module namespace collisions tested? No. Current language has no modules.
11. Are arbitrary property-based graphs tested? No. Deterministic metamorphic fixtures and BFS checks are present.
12. Did Gemini or other independent AIs review? No. Gemini and multi-provider review remain NOT VERIFIED.

## 3. Regressions and corrective learning

- Initial Push CI failed because a legacy test expected $fn0. It was updated to assert stable identity-derived symbols.
- A subsequent CI run exposed an incorrectly escaped regex in the independent decoded-symbol oracle. It was corrected and rerun.
- An early backend-reorder test accepted a reordered artifact. Frozen v2.0 requires source-order Function IDs; verifier now rejects such raw reordering and tests it.
- No failure was reported as PASS.

## 4. Remaining risks

- Full instruction-level Source→AST→IR/CFG→MXBC provenance is incomplete.
- Sidecar authenticity needs trusted signature/attestation; current hashes are insufficient.
- No module/import syntax or overload resolution.
- Independent parser oracle is limited to simple fixtures.
- Property-based graph generation and identity-specific resource-boundary tests remain open.
- Backend symbols are opaque in runtime traces; verified tooling must display source names.

## 5. Self-review verdict

The positional Function Identity defect in the v0.9 path is repaired and covered by real Push CI. Full provenance, namespace and independent-review requirements remain open. Mission verdict must be PARTIAL.
