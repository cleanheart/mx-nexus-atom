بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ

# MX-QMC-BASMALA-070 — Fourth received report: independent statistical coding submission
Date: 2026-11-30
Provenance: User-pasted response, model identity UNKNOWN (do not assume DeepSeek).
Received sequential #4 of seven; scientific role: independent code/statistical examiner. This sequential number is not Grok's original seat 4.
The user explicitly selected **75.5** as their personal preferred expected-frequency scenario. Keep that preference distinct from any independently justified null model.

## Researcher's original stated purpose
Standard-library implementation of regularized lower incomplete gamma; chi-square survival; exact Poisson and binomial upper tails; sensitivity E=70, 75.5, 78, 106; sample unit assertions.
The user-pasted report includes a later output block said to have been run, but the author's own body said code was not executed. Treat provenance of that run as *not independently authenticated*.

## User's numerical preference (locked record)
- `preferred_expected_frequency: 75.5`
- `preference_owner: user`
- `status: USER_SELECTED_EXPLORATORY_NULL`
- `source_inference: mean of Table-2 counts at length 16,17,18,20 = (67+79+82+74)/4 = 75.5`
- `not_a_verified_population_expectation: true`
- `baseline_from_original_paper: 70`
- `observed_from_paper: 168`
- `population_from_paper: 6236`
- The table might use n=2568 whereas the primary paper's summary uses n=6236; **the two samples must not be conflated** without source clarification.

## Executed local check of the submitted implementation's numerical approach
Reviewer replicated the algorithm in Python 3 with stdlib math:
- `sensitivity(observed=70, ...)` in submitted code uses the *expected reference* 70 as O, instead of paper's observed 168. Thus the printed sample output is NOT a reproduction of the 2025 paper's analysis.
- Submitted chi-square uses only `(O-E)^2/E`, but the paper's 2-bin chi-square is `(O-E)^2/E + (O-E)^2/(6236-E)`. This omits the 'all other verses' contribution.
- Submitted `chi2_sf` does `1-gammainc_lower`, and `gammainc_lower` computes `1-Q` in the large-x branch. In an extreme tail this cancellation produces **exactly 0.0** rather than a tiny nonzero Q.
- Submitted `poisson_sf` computes `1-CDF` by summing probabilities for 0..k-1; when CDF≈1, this produces **0.0 or spurious 1e-14** instead of the correct nonzero tail.
- On O=168, E in [70,75.5,78,106], direct adaptation of these submitted functions produced chi²-tail 0 for E=70,75.5,78 and Poisson-tail 0 for E=70; for E=75.5 the submitted tail was ≈7.44e-15, whereas the true tail is around 1e-20. These are numerical-conditioning defects, not model-based findings.

## Correct scenario computation (from project's separate stable-tail implementation)
| E | two-cell chi² (O=168,N=6236) | exploratory status |
|---:|---:|---|
| 70 | 138.75757379 | paper baseline, derivation NOT REPRODUCED |
| 75.5 | 114.71670346 | USER CHOICE; potentially neighbor smoothing, NOT VALIDATED |
| 78 | 105.16151598 | hypothetical neighboring-length average |
| 106 | 36.89123088 | paper Table-2 19-length figure; cannot serve as independent null by itself |

## Reproducibility labels
- Exact numeric source of E=70: NOT REPRODUCED.
- Correct paper conditional chi-square at E=70: PASS in independent project's `mx/basmala_70_expectation_audit.py`.
- Submitted implementation's sample with O=70: FAIL for reproducing the paper's O=168.
- Submitted chi-square model for paper: INCOMPLETE formula.
- Submitted extreme-tail p-value algorithms: FAIL numerical precision at tested extreme tails.
- The provided simple near-center unit tests: INSUFFICIENT coverage, not grounds for high-confidence PASS in tiny-p regime.
- Independently proven E=75.5 as population baseline: NOT ESTABLISHED.
- Statistical inference of divine authorship: NOT ESTABLISHED.

## Technical remedy
Compute 2-bin chi-square and use stable df=1 survival `math.erfc(math.sqrt(chi2/2))`. For exact Poisson upper tail, start from P(X=k), then sum *upward* via recurrence `P(X=k+1)=P(X=k)*λ/(k+1)` (no 1-CDF cancellation). For exact binomial, similarly sum upper tail from observed onward, with log-gamma initial mass and recurrence. All these exist in `mx/basmala_70_expectation_audit.py`.

## Need for next evidence
- Freeze licensed source text and counting conventions; independently confirm O=168.
- Obtain source paper's fit, smoothing or model used for E=70 and explain Table 2's sample mismatch.
- If testing E=75.5, declare the construction (neighboring counts, analysis sample, holdout) and avoid treating an a posteriori selected baseline as inferential proof.
- Cross-check test values with a trusted independent implementation and add extreme-tail regression cases.

**العلمُ بالأمانة، والتحليلُ بالدقة، والحكمُ بالبرهان.**

Exact user closing marker: সাত ভাইএর কন্য কান্ড
