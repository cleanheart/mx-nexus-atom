بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# اختبار العدد المتوقع «٧٠» في دراسة 2025 — التحقّق الإحصائي المستقل
**MX-QMC-STAT-070-001** · 30 November 2026

## Original paper
Zia Hashim & Tarana Hashim, *Statistical Validation of 19-Letter Verses in the Quran: A Quantitative Study of the Numerical Structure*, al-Burhān 9(2), pp. 26–45, published 2025-09-01.
- https://journals.iium.edu.my/al-burhan/index.php/al-burhan/article/view/392
- https://journals.iium.edu.my/al-burhan/index.php/al-burhan/article/download/392/254/1705

## نص المسألة
The authors report N=6,236 Quranic verses, O=168 with 19 letters; expected E=70 «from the empirical distribution» (pp. 26, 29–30); they do not present an independently reconstructible formula for E=70, a full per-length frequency table supporting that baseline, or a separately released raw verse-count dataset in the inspected article.

**Answer: لا يمكن إعادة اشتقاق القيمة ٧٠ بصورة مستقلة من البيانات المعروضة.**
বাংলা: ৭০ সংখ্যাকে গবেষক-নির্ধারিত একটি অনুমান হিসেবে ধরে পরীক্ষার অঙ্ক পুনর্গণনা সম্ভব; কিন্তু ৭০ সংখ্যাটি কীভাবে এল, মূল প্রকাশিত তথ্য দিয়ে স্বাধীনভাবে পুনর্গঠন করা যায়নি। **অর্থাৎ '৭০ ভুল প্রমাণিত' নয়; '৭০-এর উৎস অপর্যাপ্তভাবে ব্যাখ্যাত'।**

## فحص المعادلات — পুনঃগণনা
Given O=168, E=70, N=6236:

- χ² component 19-letter = (168−70)² / 70 = 137.2 (matches paper).
- χ² component other verses = (6068−6166)² / 6166 = 1.55757379176127 (**not 1.38 printed on p. 30**).
- χ² total = 138.75757379176127, rounds to 138.76 (matches reported total, but not their displayed intermediate sum 137.20+1.38).
- χ² df=1 survival p ≈ 4.97636×10⁻³², **conditional on pre-specified valid baseline of 70 and independence/model conditions**.
- Normal approximation to Poisson z=(168−70)/√70 = 11.71324037; one-sided normal tail ≈ 5.45157×10⁻³².
- Exact Poisson upper tail P(X≥168|λ=70) ≈ 2.53755×10⁻²³ (not numerically equivalent to the normal approximation in this far tail).
- Exact Binomial(N=6236,p=70/6236) upper tail P(X≥168) ≈ 1.16277×10⁻²³; this alternative also assumes an externally justified constant null rate.
- These are *conditional probabilities of counts under specific models*, NOT probabilities that any religious proposition is true/false.

## التناقضات في الجداول — source issues
- Main abstract and methods: N=6236; O(19 letters)=168.
- Table 2 on p. 38–39: «Sample Size n=2568» for letters and words, and «Top 5 Frequent Values» contains «19 (106)», rather than 168.
- Table 2 also shows F(18)=82, F(20)=74; their arithmetic mean is (82+74)/2=78, **not 70**.
- Using Table 2 additional F(16)=67, F(17)=79, mean of [67,79,82,74] = 75.5, **not 70**. These are exploratory candidate baselines only, and the table may represent another sample.
- Prose cites longest ayah as 2:182, while Figure 1 mentions 2:282. Independent location verification needed.
- There are several possible explanations (subset, filtering, transcription typo), but **none is confirmed**. Ask authors for raw verse-length spreadsheet, the fitted distribution, exact estimation script and analysis plan.

## الحساسية لمقدار التوقع — sensitivity
With O=168, N=6236 and fixed but *hypothetical* expected values:

| E | Why used | χ² (df1) | Exact one-sided Poisson p |
|--:|---|---:|---:|
| 70 | published, derivation unavailable | 138.7576 | 2.54×10⁻²³ |
| 75.5 | arithmetic average of Table-2 16–18 and 20 counts | 114.7167 | 3.62×10⁻²⁰ |
| 78 | arithmetic mean of F(18)=82,F(20)=74 | 105.1615 | 7.27×10⁻¹⁹ |
| 106 | other Table-2 count for 19 itself; **NOT** an independently valid expected count | 36.8912 | 1.72×10⁻⁸ |

Small conditional p-values **do not validate the baseline**; a post-hoc choice of 19 as a standout value introduces selection/multiple-testing effects.

## Primary methodological issue
The paper explicitly says a scatter plot identified 19-letter verses as an **outlier**, motivating the test. If 19 was selected after scanning counts across many possible lengths, the unadjusted test of that one selected length does not measure the probability of finding *some* unusually high frequency. Proper pre-registered null, full frequency distribution, multiplicity adjustment and reference corpora are needed.

Chi-square 2-bin approximation also presumes expected counts arose from a previously specified model. Fitting or tuning the null after observing the same 19-length spike cannot be treated as independent confirmation.

The figure and methods do not provide raw per-verse text/count data, frozen Tanzil exact release hash, de-duplication conventions, or a reproducible calculation path for E=70 in the inspected version. Therefore O=168 itself has NOT been independently verified against a fixed edition by this audit.

## Source-unavailable question list to the authors
1. Exactly which Quranic text version / Tanzil export and SHA-256 were used?
2. Please publish the 6,236 rows (surah, ayah, raw text, 19-letter count) or a checksum and script.
3. What exact function yielded E(19)=70? Smoothed histogram, parametric fit, moving average, or something else? Show parameters and fit training data.
4. Why Table-2 n=2568 versus 6236; why 19 count 106 versus 168?
5. Why 2:182 in prose and 2:282 on chart?
6. Was 19 singled out in advance, or chosen because it was an outlier? What correction for selection?
7. How were shadda, dagger alif, alif waṣl, hamza, and verse-boundary basmalas handled?
8. What matched-length Arabic reference corpora and sensitivity tests were used?

## Reproducible audit artifacts
- `mx/basmala_70_expectation_audit.py`: Python standard-library audit; chi-square, exact Poisson tail, normal approximation and exact binomial tail.
- `tests/test_basmala_70_expectation_audit.py`: numerical regression tests, source contradictions and data-validation checks.
- Prior basmala research files indexed at `docs/MX_BASMALA_RESEARCH_CONTINUITY_INDEX_AR_BN.md`.

## الحكم
- «70 comes from empirical distribution» = **PAPER'S STATED BASIS**.
- Independently reconstruct E=70 from published paper = **NOT REPRODUCED**.
- χ² assuming E=70 = **ARITHMETIC REPRODUCED WITH PRINTED SUBTERM ERROR**.
- True expected rate under well-defined null = **NOT ESTABLISHED**.
- 168 19-letter verses in exact pinned mushaf = **NOT INDEPENDENTLY RECOUNTED**.
- General theorem or theological proof = **NOT ESTABLISHED BY THESE STATISTICS**.

**العلمُ بالأمانة، والتحليلُ بالدقة، والحكمُ بالبرهان.**

### User-provided closing marker — stored verbatim (meaning not inferred)
سجل الختام: «সাত ভাইএর কন্য কান্ড»
