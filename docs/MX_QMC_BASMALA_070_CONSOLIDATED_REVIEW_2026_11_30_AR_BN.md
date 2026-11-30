بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# MX-QMC-BASMALA-070 — সমন্বিত গবেষণা: ৫টি পৃথক প্রতিবেদন এবং মূল ২০২৫ গবেষণাপত্র
**Date:** 2026-11-30 | **Status:** CONSOLIDATED INTERIM AUDIT, NOT FINAL 7/7
**Project motto:** العلمُ بالأمانة، والتحليلُ بالدقة، والحكمُ بالبرهان.

## Primary material re-opened
1. User's four screenshots (2026-11-30): describe al-Burhan journal source metadata and O=168, E=70, n=6236, source pages 26,29,30; distinguish reported observed from independently counted.
2. Publisher record: https://journals.iium.edu.my/al-burhan/index.php/al-burhan/article/view/392
3. Original PDF, 22 pages: https://journals.iium.edu.my/al-burhan/index.php/al-burhan/article/download/392/254/1705
4. Five distinct user-pasted responses in project repository; repeated Kimi submission does NOT count as new report.
5. 2016 Sidrak: https://doi.org/10.22452/quranica.vol8no2.2
6. 2023 Moradi and Alizadeh Baygi 52-claim review: https://www.magiran.com/paper/2796591/the-numerical-miraculousness-of-the-qur-an-evaluating-rashad-khalifa-s-52-claims?lang=en

## Owner decision: choice of reference baseline changed
- **CURRENT OWNER CHOICE:** E=70 as **PRIMARY PAPER-REPORTED EXPLORATORY BASELINE** for further research.
- **PREVIOUS OWNER CHOICE:** E=75.5 retained as **SECONDARY USER-SELECTED EXPLORATORY SENSITIVITY**. Do not remove, deny, or erase the earlier preference.
- Neither 70 nor 75.5 is yet verified as a statistically correct expected value. A primary testing *reference* is not the null-model endorsement.

## 2025 paper's directly reported quantities
- N=6236 ayat, O=168 purported 19-letter ayat, E=70 empirical expected baseline, rest observed 6068, rest expected 6166.
- Source: PDF p.26 abstract; p.28 methodology states Tanzil, text imported Python→Excel 365 and STATA 18, excludes spaces and diacritics, counts per verse.
- PDF p.29 describes an *outlier selected from a scatter plot*, therefore post-hoc selective inference issue.
- PDF p.30: expected 70 invoked but **no replicable equation/fit/parameters/raw frequency table from which E=70 can be derived**.
- Table 2 on printed pp.38-39 says n=2568, Table 2 mode 19 (168 occurrences), Top Five 19 (106) — contradictory unless different samples; not explained.
- Table 2 adjacent frequency F16=67,F17=79,F18=82,F20=74; mean 75.5. This cannot justify applying this mean to 6236 verses given Table 2 n mismatch and no pre-specified smoothness null.
- The paper's prose p.29 / Fig 1 say longest verse 2:182, while common longest verse is 2:282. Source's verse reference inconsistent; check against original before asserting corrected text.
- Chi-square paper middle term printed 9604/6166≈1.38 but actual 1.55757379; total 138.76 correctly rounded.

## Independent recomputation in project (conditional on assumed N,O,E)
Defined chi² = (O-E)^2/E + (O-E)^2/(N-E), df=1 (if E from independent pre-specified null and binomial model conditions).
| E | Status | chi² | chi² df=1 p | exact Poi P[X>=168] | exact Binom N6236,p=E/N P[X>=168] |
|--:|---|---:|---:|---:|---:|
|70|Paper-reported baseline, owner primary|138.75757379176127|4.9763624741e-32|2.5375474457e-23|1.1627718889e-23|
|75.5|Owner earlier favorite, secondary sensitivity|114.71670345842531|9.0782982298e-27|3.6212840458e-20|1.8050396557e-20|
|78|Adjacent F18/F20 mean, alternative|105.1615159767157|1.1257518477e-24|7.2694333298e-19|3.7587404595e-19|
|106|Table-2 alternative reported observed freq (NOT a valid independently estimated expectation)|36.89123087814337|1.2490647783e-9|1.7200873676e-8|1.2522463822e-8|
|140|Illustrative sensitivity|5.728608923884514|0.0166906988481|0.0116834954178|0.0108868138101|
|160|Illustrative sensitivity|0.41053324555628706|0.521698975013|0.273764326512|0.271337892712|

These numbers were independently calculated with Python scipy for cross-check of the already committed standard-library implementation. They are **conditional math**, not tests of the validity of E or original data. Exact Poisson p cannot be replaced by asymptotic normal Z p in extreme tail. No number here quantifies P(divine authorship).

## Five unique researcher submissions and epistemic labels
1. **Grok**, received 1: ten Code-19 criticisms (multiple testing, cherry-picking, text integrity). Historically relevant, some source-specific figures like Allah2699/Rahim115/alif revisions **NOT independently recounted**. File `docs/MX_QMC_BASMALA_070_SEVEN_RESEARCHERS_GROK_04_AR_BN.md`.
2. **Perplexity**, received 2: E70 derivation **NOT REPRODUCED**; conditional chi² ~138.76 **PASS**; possible table mismatch; original 168 not independent. File `docs/MX_QMC_BASMALA_070_SEVEN_RESEARCHERS_PERPLEXITY_01_AR_BN.md`.
3. **Kimi**, received 3 and identical message repeated: failed to locate three actual papers. Their existence now verified via publisher/record; no independent numerical analysis. File `docs/MX_QMC_BASMALA_070_SEVEN_RESEARCHERS_BIBLIOGRAPHY_REVIEW_03_AR_BN.md`.
4. **Provider UNKNOWN**, received 4: standard-library statistical code submission. Sample runs O=70 rather than paper O=168, chi² lacks second bin, 1-CDF cancellation yields erroneous zero tail; no authenticated full execution receipt. File `docs/MX_QMC_BASMALA_070_SEVEN_RESEARCHERS_STATISTICS_04_AR_BN.md`.
5. **Provider UNKNOWN**, received 5: Basmala rasm and 4-token [3,4,6,6] counts, alternative written/sound counting and verse enumeration. Only pinned Unicode text 19 counting **PASS**; 24 as physical phoneme count not substantiated; O168 and E70 definitions were missed in that report. File `docs/MX_QMC_BASMALA_070_SEVEN_RESEARCHERS_RASM_REVIEW_05_AR_BN.md`.
**Other independent MX Native code review:** `docs/MX_NATIVE_INDEPENDENT_REVIEW_SUBMISSION_01_BN.md`. Different task, not 6th Basmala response.

## Broader prior Basmala research integrated
- Classical text, tafsir, nahw, sarf, multiple alternative i'rab in al-Nahhas, qiraat, rasm; compare with QAC morphological annotations.
- 4 written words [3,4,6,6] =19 base letters pinned Unicode sample, dagger alif is mark; does NOT automatically prove a universal 19-code.
- 786 historical Abjad result, context-dependent conventional encoding.
- 114 introductory occurrences counting convention: 114 surahs−1 opening surah9+1 internal 27:30, depending on what corpus extraction includes; not one basmala independently numbered at every surah.
- 2016 Sidrak supportive/historical inspection, 2023 Moradi/Baygi skeptical inspection of 52 Khalifa claims (21 word/letter, 2 abjad, 29 disjointed-letter); agreement about specific counts not yet independently established.
- Previous synthesis files: `docs/MX_BASMALA_HISTORICAL_RESEARCH_ATLAS_AR_BN.md`, `docs/MX_BASMALA_FIRST_RESEARCH_AR_BN.md`, `docs/MX_ATOM_MEMORIAL_CARD_AND_IRAB_AR_BN.md`, `docs/MX_BASMALA_2025_EXPECTED_70_REPLICATION_AR_BN.md`.

## Correct research logic / ATOM design
1. Prioritize al-Tanzil original Uthmani/Hafs (version + license + SHA256), keep word counts, hamza/shadda/wasl/superscript alif and inclusion of surah-start basmalas explicit.
2. Recompute all 6236 verse-level letter lengths; publish 19 count with exact text and per-verse counts, never modify Quranic text to fit a pattern.
3. Before looking at any new data, define null estimator for the frequency of 19-letter verse: training-set smooth density, e.g. nonparametric fitting, with cross-validation or holdout. Avoid picking E=70 just because its p-value is smallest.
4. Compare E=70 **primary reference**, E=75.5 **secondary owner choice**, and independently data-estimated baseline; report model-robust intervals and effects, not only significance.
5. Account for selection after scatter-plot inspection, all candidate lengths, serial/corpus dependency, surah-level clustering, multiple testing, and appropriate Arabic control corpora. Naive character-shuffling destroys morphology, prosody and length distribution and is not a faithful null.
6. Distinguish `SOURCE_REPORTED`, `ARITHMETIC_REPRODUCED`, `DATASET_RECOUNTED`, `NULL_MODEL_VALIDATED`, `THEOLOGICAL_INFERENCE_NOT_ESTABLISHED`.
7. Integrate language and Quranic epistemology without asserting computer code can independently authenticate a religious doctrine.

## Important correctives
- 2025 article's conclusion that P(human authorship)≈1/1.73e31 is a theological leap; such probabilities are not derived from the null model.
- A p-value near 0 conditional on an arbitrary E does not prove chance impossibility, nor does it certify 19 mystical status.
- A reviewer failing to locate accessible sources is not evidence of nonexistence (Kimi), and a reviewer failing to view a private repo is not evidence of missing program (MX Native unrelated review).
- Await two further *distinct* model reports; no 7/7 consensus has occurred.

## Final state
Owner's 2026-11-30 choice E=70 is adopted as baseline *for comparability*, while owner-selected E=75.5 remains a logged alternate; original expectation's statistical justification NOT REPRODUCED, O168 independent recount NOT TESTED.
Research conclusion is interim; no full Quranic counting reproduction yet, no pre-registered null model or peer-reviewed external scholarly endorsement.
Exact final marker: সাত ভাইএর কন্য কান্ড
