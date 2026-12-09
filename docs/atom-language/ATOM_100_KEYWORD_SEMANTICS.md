# ATOM 100 Sacred Vocabulary — Semantics and Integration Draft

**Status:** Draft; owner review required. This is not a religious ruling and does not freeze ATOM language contracts.

## Religious source policy

- Quran 7:180 establishes the general principle of Allah's Most Beautiful Names.
- Sahih al-Bukhari 2736 and Sahih Muslim 2677 report the ninety-nine-name hadith, but their wording does not enumerate this particular list.
- The familiar numbered enumeration is commonly associated with Jami at-Tirmidhi 3507; the cited secondary guide reports its Darussalam grading as Da'if and explains that scholars have discussed whether the appended list is a narrator's compilation.
- The registry now stores a per-entry Quran study pointer for 95 entries (name, verb, related-root or plural-of-majesty evidence labels). Four entries are explicitly marked as not appearing in the Quran as names in that table: Al-Khafid, Al-Mani, Ar-Rashid and As-Sabur. These are study pointers from an AI-assisted editorial guide whose independent scholarly review is pending, not a final religious ruling. The Arabic ayah and derivation must be checked before public religious use.
- The registry therefore identifies its enumeration as a widely circulated study list. Each entry's secondary directory reference is not presented as primary proof. Individual Quran/Sunnah evidence must be reviewed name by name before religious publication or treating an item as independently established. The secondary per-entry table is at https://mydeenpath.org/en/guides/99-names-of-allah/.
- Entry 100, مُحَمَّد, is a separate prophetic-name record and is not part of the 99 Asma ul Husna.

## Registry contract (draft)

File: `language/keywords/ATOM_SACRED_VOCABULARY_V1.json`

Each record stores a stable ID, ordinal, category, original Arabic text and code points, Bengali pronunciation and meaning, English meaning, language aliases, identifier, religious references, proposed semantic category/rationale, and a clearly marked non-executable example.

Matching uses Unicode NFC. Stored Arabic source is preserved exactly, including harakat. No stripping of combining marks is allowed. Bidi formatting controls are rejected in source names. Alias uniqueness is checked independently for Arabic, Bengali and English.

## Language integration boundary

The registry is exposed through `mx/sacred_vocabulary.py`:
- `resolve_keyword(language, spelling)` performs explicit alias lookup.
- `get_by_stable_id(id)` resolves stable identity.
- `validate_registry()` checks counts, uniqueness, code points, bidi policy and semantic approval state.
- Sacred names are **not globally reserved** and are not injected into the v0.1/v0.2/v0.3 parser keyword tables. A source program can only access them through the explicit metadata API.

This avoids breaking old source files and prevents a religious name from accidentally becoming an imperative or opcode.

## Proposed programming semantics

No sacred name is assigned a runtime operation in this draft. Each record uses the non-executable `SACRED_DOMAIN_METADATA` category. Its translated meaning is a conceptual label, not a command. The example is illustrative metadata lookup only.

Future proposals may be grouped into typed documentation/metadata concepts such as provenance, assurance, resource lifecycle, observation, or knowledge, but no such grouping is approved or executable. Owner review is required before semantic promotion.

## Universal semantic core audit

The current v0.2 AST has no first-class immutable-binding flag or declaration identity. The v0.2 type checker creates a copied name-to-type dictionary per block, disallows shadowing, and resolves names by string. v0.3 const is a source-line pre-check over the reused AST. This is not yet the universal semantic core requested by Mission v0.4.

The next safe implementation layer should be additive and separate from v0.2:
1. Introduce stable `DeclarationId` and `ScopeId` in a v0.4 semantic model.
2. Resolve references to declaration IDs, not names alone.
3. Track mutability on declarations, not on a side-table of source lines.
4. Implement lexical parent scopes and tested shadowing.
5. Add constrained inference for Int/Bool first, with explicit diagnostics for ambiguous expressions.
6. Define deterministic semantic serialization that excludes source spans from semantic identity while retaining a separate source map.
7. Add multi-diagnostic recovery without changing v0.2 parser behavior.
8. Only then connect semantic output to the existing CFG compiler through an explicit compatibility adapter.

## Verification status

The registry validator and unit tests are the initial implementation gate. A passing registry suite does not imply the sacred vocabulary is a parser keyword set, runtime feature, religiously verified list, or completed universal semantic core.
