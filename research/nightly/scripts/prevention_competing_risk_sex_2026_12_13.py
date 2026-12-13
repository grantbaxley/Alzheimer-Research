"""Competing-risk illness-death model: how survival shapes the female share of dementia.

Prevention-at-population-scale night (2026-12-13), focus on women (why ~2/3 of AD patients are
women). A companion to the earlier static decomposition
(scripts/women_prevalence_decomposition_2026_12_02.py); this one is FORWARD/counterfactual: it asks
what a population prevention win does to the dementia burden and to the female:male case ratio.

Three-state cohort Markov model over ages 65-100:
  Healthy (H) --incidence i(a)--> Dementia (D);  H --competing mortality mc(a)--> Dead;
  D --dementia mortality md(a)--> Dead.
Men carry higher competing (non-dementia, largely cardiovascular) mortality than women. We run it
with EQUAL age-specific dementia incidence by sex, to isolate how much of the female dementia-case
majority is pure survival/competing-risk demography, then apply a generic prevention win that cuts
competing mortality and watch the dementia burden and the sex ratio move.

The two-thirds-female fact is about the COUNT of prevalent cases, so the burden metrics below are
absolute case counts (per 100000 of each sex starting at 65), not the prevalence fraction among
survivors (which men's faster death can paradoxically inflate).

All rates are ILLUSTRATIVE (shaped to published qualitative facts: incidence roughly doubles every
~5 yr; men have higher mid/late-life non-dementia mortality; age-specific dementia incidence is
roughly equal by sex until ~80-85). The script demonstrates a DIRECTION and rough magnitude, not a
calibrated forecast, and says nothing about Alzheimer's biology or treatment. Not medical advice.
"""

import numpy as np

AGES = np.arange(65, 101)  # 65..100 inclusive


def incidence(age):
    """Age-specific dementia incidence (per year), shared by sex in the baseline run."""
    return min(0.003 * 2.0 ** ((age - 65) / 5.0), 0.10)


def competing_mortality(age, male):
    """Non-dementia (competing) mortality per year; higher for men."""
    base = min(0.012 * 2.0 ** ((age - 65) / 7.0), 0.50)
    return base if male else 0.55 * base


def dementia_mortality(age):
    """Mortality per year once in the dementia state (elevated), shared by sex."""
    return min(0.10 * 2.0 ** ((age - 65) / 9.0), 0.60)


def run_cohort(male, competing_scale=1.0, female_incidence_mult=1.0):
    """Deterministic cohort of 100000 healthy 65-year-olds. Returns lifetime dementia risk
    (fraction) and absolute dementia burden (person-years and peak prevalent cases)."""
    h, d = 100000.0, 0.0
    ever_d = 0.0
    cases = []
    inc_mult = 1.0 if male else female_incidence_mult
    for age in AGES:
        cases.append(d)
        i = incidence(age) * inc_mult
        mc = competing_mortality(age, male) * competing_scale
        md = dementia_mortality(age)
        new_d = h * i
        h = h * (1.0 - i - mc)
        d = d * (1.0 - md) + new_d
        ever_d += new_d
    return {
        "lifetime_risk": ever_d / 100000.0,
        "dementia_person_years": float(np.sum(cases)) / 100000.0,
        "peak_cases": max(cases) / 100000.0,
    }


def line(metric, men, women):
    fm = women[metric] / men[metric]
    return f"  {metric:<22s} men {men[metric]:.3f}  women {women[metric]:.3f}  (F:M {fm:.2f})"


def main():
    print("Competing-risk illness-death model: survival and the female share of dementia")
    print("=" * 76)
    scenarios = [
        ("Baseline (equal incidence by sex)", 1.0, 1.0),
        ("Prevention win: competing mortality -20% (both sexes)", 0.80, 1.0),
        ("Baseline + a true 20% female incidence excess", 1.0, 1.20),
    ]
    for label, cs, fim in scenarios:
        men = run_cohort(male=True, competing_scale=cs)
        women = run_cohort(male=False, competing_scale=cs, female_incidence_mult=fim)
        print(f"\n{label}")
        for metric in ["lifetime_risk", "dementia_person_years", "peak_cases"]:
            print(line(metric, men, women))

    print("\n" + "-" * 76)
    print("Reading (metrics are per 100000 of each sex starting healthy at age 65):")
    print("- With EQUAL age-specific incidence, women still carry the dementia-case majority")
    print("  (more person-years, more peak cases), purely because they outlive their competing")
    print("  non-dementia mortality - so a case ratio is not evidence of worse female biology.")
    print("- A prevention win cutting competing mortality 20% RAISES dementia burden in both")
    print("  sexes (people survive to the ages where dementia is common) and narrows the F:M")
    print("  lifetime-risk gap, because men had more competing mortality to remove - their")
    print("  dementia is unmasked.")
    print("- Implication: part of the two-thirds-female majority is men's early competing death,")
    print("  not female vulnerability; shared cardiovascular/survival gains shift dementia burden")
    print("  and the sex gap. A genuine female-specific lever must appear as an age-specific")
    print("  INCIDENCE excess (third block), not as a case or prevalence ratio.")
    print("- Caveat: rates are illustrative; a direction-and-magnitude demo of demography, not")
    print("  biology.")


if __name__ == "__main__":
    main()
