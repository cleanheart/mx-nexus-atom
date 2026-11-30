"""Reproduction audit of Hashim & Hashim (2025): 19-letter ayat, E=70.

Recomputes arithmetic *conditionally on an assumed expected count*, not an
independent verification of the authors' Quranic text corpus or null model.
All calculations in Python standard library. Sources:
https://journals.iium.edu.my/al-burhan/index.php/al-burhan/article/download/392/254/1705
"""
from __future__ import annotations
from dataclasses import dataclass
from math import erfc, exp, isfinite, lgamma, log, log1p, sqrt

PAPER_URL = "https://journals.iium.edu.my/al-burhan/index.php/al-burhan/article/download/392/254/1705"

@dataclass(frozen=True)
class ConditionalTest:
    observed: int
    expected: float
    population: int
    chi_square: float
    chi_square_df1_tail: float
    z_poisson_normal: float
    poisson_normal_one_sided_tail: float
    poisson_exact_one_sided_tail: float
    binomial_exact_one_sided_tail: float

def poisson_upper_tail(observed: int, expected: float) -> float:
    """P(X >= observed) for Poisson(expected), stable from first mass upward."""
    if not 0 < expected and observed > 0:
        raise ValueError("expected must be positive")
    if observed <= 0:
        return 1.0
    term = exp(-expected + observed*log(expected) - lgamma(observed+1))
    result = term
    index = observed
    while index < max(observed+3000, expected*6):
        index+=1
        term *= expected/index
        if term == 0:
            break
        result += term
        if term < result*1e-16:
            break
    return min(result, 1.0)

def binomial_upper_tail(observed: int, population: int, expected: float) -> float:
    """P[X>=observed], X~Binomial(population,expected/population)."""
    p=expected/population
    if not 0 < p < 1 or not 0 <= observed <= population:
        raise ValueError("invalid binomial null")
    if observed==0:
        return 1.0
    k=observed
    term=exp(lgamma(population+1)-lgamma(k+1)-lgamma(population-k+1)+k*log(p)+(population-k)*log1p(-p))
    result=term
    while k < population:
        term *= (population-k)/(k+1)*p/(1-p)
        k += 1
        result += term
        if term < result*1e-16:
            break
    return min(result,1.0)

def conditional_test(observed: int=168, expected: float=70., population: int=6236) -> ConditionalTest:
    if not isinstance(observed,int) or not isinstance(population,int) or not 0<observed<population:
        raise ValueError("invalid sample counts")
    if not isinstance(expected,(int,float)) or not isfinite(expected) or not 0<expected<population:
        raise ValueError("invalid expected count")
    delta=observed-expected
    chi=delta**2/expected+delta**2/(population-expected)
    z=delta/sqrt(expected)
    return ConditionalTest(observed,float(expected),population,chi,erfc(sqrt(chi/2)),
        z,erfc(z/sqrt(2))/2,poisson_upper_tail(observed,expected),
        binomial_upper_tail(observed,population,expected))

def audit_publication() -> dict:
    expected=70
    n=6236
    observed=168
    result=conditional_test(observed,expected,n)
    return {
        "paper_url":PAPER_URL,
        "claims_from_paper":{
            "sample_main":6236,
            "sample_table_2":2568,
            "nineteen_ayat_main":168,
            "nineteen_value_table_2_top_five":106,
            "expected_used_in_tests":70,
            "chi_square_reported":138.76,
            "chi_second_component_reported":1.38,
            "table_2_nearby_18":82,
            "table_2_nearby_20":74,
            "paper_reported_max_verse_ref_in_prose":"2:182",
            "paper_reported_max_verse_ref_in_figure":"2:282",
        },
        "reproduction":{
            "chi_first_component":(168-70)**2/70,
            "chi_second_component":(168-70)**2/6166,
            "chi_square":result.chi_square,
            "chi_square_df1_p":result.chi_square_df1_tail,
            "poisson_z_normal":result.z_poisson_normal,
            "poisson_normal_one_sided_p":result.poisson_normal_one_sided_tail,
            "poisson_exact_one_sided_p":result.poisson_exact_one_sided_tail,
            "binomial_exact_one_sided_p":result.binomial_exact_one_sided_tail,
            "neighbor_18_20_mean":(82+74)/2,
        },
        "sensitivity":[
            {"expected_assumed":e,
             "note":note,
             "chi_square":conditional_test(expected=e).chi_square,
             "exact_poisson_one_sided_p":conditional_test(expected=e).poisson_exact_one_sided_tail}
            for e,note in [
                (70,"Paper's untraced baseline"),
                (75.5,"Arithmetic mean of reported Table-2 counts at 16,17,18,20: 67,79,82,74"),
                (78,"Arithmetic mean of reported Table-2 counts at 18 and 20: 82,74"),
                (106,"The other Table-2 value for 19 itself; not a valid prespecified baseline"),
            ]],
        "conclusion":{
            "source_data_for_expected_70_recoverable_from_paper":False,
            "unique_derivation_formula_for_expected_70_given":False,
            "paper_aggregate_arithmetic_reproducible_given_70":True,
            "chi_square_second_component_printed_wrong":True,
            "chi_square_total_approximately_matches_recomputed":True,
            "sample_sizes_and_frequency_tables_need_authors_clarification":True,
            "external_corpus_independently_recounted":False,
            "theological_hypothesis_proved_by_p_value":False,
            "statistical_status":"CONDITIONAL_RESULT_BASELINE_UNVERIFIED",
        }
    }
