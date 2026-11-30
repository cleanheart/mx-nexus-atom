بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# MX-QMC-BASMALA-070 — Fifth received research submission: Rasm, Qira'at and letter-count conventions
Date: 2026-11-30
Provenance: User-pasted independent report. Model identity unknown, no authenticated external researcher or verified manuscript reading. Fifth *received* paper within seven-researcher mission; do not confuse with fixed original seat identifier.

## Submitted research, preserved in separate propositions
- Proposed four written words: بِسْمِ / اللَّهِ / الرَّحْمَٰنِ / الرَّحِيمِ.
- Proposed written base letters by each word: 3,4,6,6; 19 total.
- Discusses rasm vs lafz, dagger alif, hamzat al-wasl, shadda; alternative total 20,22,24 under various *additive* rules.
- Mentions Fatihah basmalah numbered in Kufan (and Makkan) ayah reckoning, differently in other ayah reckonings.
- Gives conventional 114-1+1 count for opening basmalas except surah 9 plus Qur'an 27:30.
- Cites al-Dani, al-Tinasi, Ibn al-Jazari and Sibawayh with putative edition-dependent pages. Exact book edition/pages have NOT been validated in this audit.
- Report could not identify 168 and 070 despite mission context.

## Independent inspection: Unicode base-letter count of pinned project sample
For exact string `بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ`, `Unicode General Category L*` (base letters) by whitespace token:
- [3,4,6,6] = 19.
- nonspacing marks Mn by word: [3,3,6,4] = 16.
- U+0670 superscript alef (dagger alif) in الرحمن classified Mn (mark), not a base letter.
This is **VERIFIED FOR THE PINNED DIGITAL SAMPLE**, not proof that every real Uthmani manuscript or digital edition uses identical codepoints.

## Separate models; do not conflate sound and orthography
- 19: base-letter count in pinned written sample.
- 20 by treating U+0670 as extra letter is a **counterfactual counting rule**, not a second printed-rsm total. Other imlaei spellings may add full alef too, requiring an exact source form.
- 20 by restoring hamzat al-wasl of `اسم` is a **lexical/orthographic reconstruction**, not an extra letter pronounced in the connected written basmala. Distinguish standalone `اسم` from `بسم`.
- 22 by treating the three shaddas as doubled consonants is an **abstract consonant multiplicity** (not three additional printed base letters).
- 24 obtained by adding +1 dagger alef +1 restored hamzat-al-wasl +3 shaddas to 19 is **a hybrid thought experiment; NOT a verified surface spoken-letter count**, because pronunciation in context (waṣl, idghām, liaison) must be transcribed and counted with explicit phonological unit definitions.
- None of these scenarios may be reported as a universally correct number of 'letters' without the unit name and source.

## Paper's numbers and internal IDs
- `168` = **the 2025 Hashim/Hashim paper's reported count of Quranic ayat with 19 counted letters**, not a Basmala-specific formula or yet independently replicated count.
- `70` = **the paper's expected count** from purported 'empirical distribution', whose derivation could not be independently recovered from the published paper.
- `070` = project-internal mission identifier suffix, not a historic Qur'anic number.
- `75.5` = owner's explicitly preferred *exploratory* E scenario, mean of Table-2 frequencies (67,79,82,74) but **not a justified null distribution without sampling consistency**.

## Verse enumeration and basmala occurrence
- Kufan total 6236 under the usual Hafs numbering, but the total is not a global Quranic constant across ayah-counting systems.
- Kufan and Makkan systems count basmalah as Fatihah 1:1; Madinan, Basran, Damascene generally do not count it as an independent numbered verse; actual total verse counts also reflect other boundary decisions.
- `114-1+1=114` is the standard full-text occurrence arithmetic for a convention of counting all introductory basmalas (except at 9) and the inside-the-verse instance at 27:30; it does **not** say every basmalah is independently numbered as an ayah. Corpus extraction methods that skip unnumbered introductory basmalas will give a different count.
- Classical primary source citations and specific printed-page numbers claimed by the researcher remain **SOURCE-PAGE NOT VERIFIED**, and source-specific details should not be promoted as authenticated quotation without edition comparison.

## Independent external references inspected
- Quranic Arabic Corpus: https://corpus.quran.com/wordbyword.jsp?chapter=1&verse=1 ; https://corpus.quran.com/documentation/
- Tanzil variant documentation: https://tanzil.net/docs/Quran_Text_Types ; https://tanzil.net/docs/Uthmani_Minimal
- On verse counting systems and basmalah: https://quran.ws/docs/guidelines/reference/registries/ ; https://qiraat.ilmgage.ai/verse-counts
- Project original 2025 paper audit: `docs/MX_BASMALA_2025_EXPECTED_70_REPLICATION_AR_BN.md`

## Verdict by claim
- Four written words and 19 base letters *in pinned original project text*: PASS.
- [3,4,6,6] and Mn marks [3,3,6,4]: PASS under defined Python/Unicode counting.
- Full Uthmani manuscript-based verification: NOT TESTED independently in this submission.
- 24 as a 'max spoken-letter count': NOT VERIFIED; unit/model mix.
- Kufan 6236 and basmalah numbering variants: SOURCE SUPPORTED, not an independently collated manuscript.
- Specific classical publication page references: NOT VERIFIED.
- Paper's E=70 provenance: NOT REPRODUCED in prior project audit.
- Paper's O=168 raw corpus count: NOT RECOUNTED.
- Seven research seats: 5 submissions received, 2 outstanding; do not infer AI identity from prose.

## Follow-up
1. Pin Tanzil Uthmani UTF-8 download by version and SHA, compare the actual basmalah codepoint list.
2. Define `RASM_BASE_LETTER`, `ORTHOGRAPHIC_ALEF`, `MORPHOLOGICAL_RECONSTRUCTION`, `SHADDA_EXPANSION`, `PHONEME_IN_CONTEXT` as distinct types with own test data.
3. Collect independent reading/orthography edition source for each claim, including al-Dani and Ibn al-Jazari.
4. Pin complete ayah corpus and independently verify 168, then analyze E=70 baseline and E=75.5 preference separately.

العلمُ بالأمانة، والتحليلُ بالدقة، والحكمُ بالبرهان.

Closing marker exactly: সাত ভাইএর কন্য কান্ড
