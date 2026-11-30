بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# MX-QMC-BASMALA-070: Perplexity — mathematical review of E=70
Date: 2026-11-30
Submitted by user as Perplexity's response (provider identity not API-authenticated).
Received: second of seven submissions, but designated researcher slot 1 (mathematical role). Grok occupies slot 4.

## Main report: keep original distinctions
- **NOT REPRODUCED:** 2025 Hashim/Hashim paper states expected E=70 from empirical distribution, without a reconstructible estimation formula.
- **PASS (conditional arithmetic):** O=168, E=70, N=6236, other observed=6068, other expected=6166; chi-square =(98²/70)+(98²/6166)=137.2+1.55757379=138.75757379, matching rounded 138.76.
- **PASS (Z arithmetic):** z=(168−70)/sqrt(70)=11.71324037.
- **NOT TESTED:** independently counting O=168 in a specified Tanzil data export (pinned source hash not supplied).
- **MODEL ISSUE / NOT VERIFIED:** author claim that E=70 is an adequate predetermined null; empirical outlier selection and correlated Quranic verse lengths require careful modeling.
- **THEOLOGICAL CLAIM OUTSIDE TEST:** a conditional p-value is not the probability of human authorship or divinity.

## Perplexity's conditional tail estimates
- chi-square df1 survival ≈4.98e-32;
- normal upper tail at z=11.71324 ≈5.45e-32;
- binomial exact upper tail at n=6236,p=70/6236 ≈1.16e-23.
- **Important distinction:** exact Poisson(lambda=70, X>=168) ≈2.54e-23; vastly different from Z-normal approximation in the far tail. Perplexity did NOT explicitly present this exact Poisson tail; project audit independently has it.

## Paper-source verification
Read paper PDF https://journals.iium.edu.my/al-burhan/index.php/al-burhan/article/download/392/254/1705 .
- Abstract printed p.26: 6236, observed 168, expected 70, empirical distribution, chi 138.76, z 11.71.
- Method printed p.28: Tanzil text / Uthmani, diacritics and spaces excluded; no frozen source checksum published in inspected methods.
- Results printed p.29: scatter plot identified 19-letter verses as outlier.
- Results 3.1 printed p.30: E=70 attributed to empirical distribution, without equation deriving E.
- Paper's printed 9604/6166 ≈1.38 is arithmetically wrong; ≈1.5576, but overall 138.76 is consistent.

## Independently checked alternative hypothetical E values
| Assumed E | Chi-square 2-class N=6236 | Comment |
|---:|---:|---|
| 100 | 46.9935853976532 | illustrative, not established null |
| 140 | 5.728608923884514 | illustrative |
| 160 | 0.41053324555628706 | illustrative |
Thus the p-value is extremely sensitive to an unverified expected baseline.

## Source quality flags
Perplexity explicitly says it did not visually verify PDF page numbers; we checked the PDF's extracted printed page numbers for p.26, p.28, p.29, p.30. The web screenshot service failed to retrieve rendered pages; extract-backed verification was possible.
Perplexity appended additional URLs [3]–[15] without tracing specific claims to each; these are background leads, not independent evidence of O=168 or E=70.
The reported estimate "1 in 1.73×10³¹" is the paper's broad authorship interpretation, not justified from the conditional hypothesis test. Do not translate a p-value into P(divine origin).
Perplexity said "FAIL" for null-model validity; more precise project label: **UNVERIFIED / INADEQUATELY SPECIFIED**, because inadequacy of documentation does not alone falsify the underlying unknown distribution.

## Comparison with Grok (previous received)
Grok role 4: method adversarial test of Code-19 selection, textual source and multiplicity.
Perplexity role 1: direct 2025 paper audit and conditionally reproducible arithmetic.
Agreement: pre-registration and corpus preservation necessary; numerical p-values are not theology; E=70 baseline not independently recovered (Grok not focused on E specifically).
No 7-model consensus claimed: 2 user-pasted submissions out of 7.

## Next stage
1. Obtain authors' per-verse letter counts and exact fitted E=70 equation and source-version hash.
2. Independently rerun all 6236 ayat under frozen, declared letter rules.
3. Show all lengths and a holdout/null strategy instead of just selected 19.
4. Run sensitivity to alternatives and record failed patterns.

**العلمُ بالأمانة، والتحليلُ بالدقة، والحكمُ بالبرهان.**

Exact user closing marker: সাত ভাইএর কন্য কান্ড
