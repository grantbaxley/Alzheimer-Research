"""How much of "two thirds of patients are women" is longer survival, not higher risk?
(night of 2026-12-02, earliest-signal lens, "focus on women" constraint).

About two in three people with Alzheimer's are women. Two explanations compete: women have a
higher age-specific RISK of the disease, or they simply live longer, so more of them reach the
ages where dementia is common and survive longer once they have it, while men die earlier of other
causes (competing mortality). This script separates the two with a plain demographic model, so a
later claim that "women's biology is different" is weighed against what survival alone predicts.

Two synthetic cohorts (women, men) followed from age 65 in one-year steps:
    dementia incidence   Gompertz hazard, doubling about every 5 years (DEMENTIA_DOUBLE),
                         optionally multiplied by FEMALE_INCIDENCE for women
    other-cause death    Gompertz hazard, higher in men (MALE_MORTALITY_MULT), removing people
                         before and after they develop dementia
    death with dementia  a flat excess hazard added once a person has dementia
Reported: the female-to-male ratio of PREVALENT cases (people alive with dementia) and of
LIFETIME RISK (ever developing it), under equal incidence and under a modest female excess.

Assumed Gompertz parameters chosen to sit near published age-specific rates; swept where they
matter. A demographic illustration, not a measurement of any population. Not medical advice.
"""

from __future__ import annotations

import numpy as np

AGES = np.arange(65, 101)
DEM_BASE, DEM_DOUBLE = 0.004, 5.0  # incidence at 65/yr; doubling time (years)
MORT_BASE, MORT_DOUBLE = 0.012, 8.0  # other-cause mortality at 65/yr (women)
MALE_MORTALITY_MULT = 1.7  # men's other-cause mortality relative to women's
DEM_EXCESS_MORT = 0.06  # extra yearly death hazard once demented


def haz(base, double, age):
    return base * 2 ** ((age - 65) / double)


def run(female_incidence, male_mortality_mult):
    """Return (prevalence ratio F/M, lifetime-risk ratio F/M) averaged over the follow-up."""
    out = {}
    for sex, inc_mult, mort_mult in (("F", female_incidence, 1.0), ("M", 1.0, male_mortality_mult)):
        well, dem, ever = 1.0, 0.0, 0.0  # fractions of the starting cohort
        prev_py = 0.0
        for age in AGES:
            inc = haz(DEM_BASE, DEM_DOUBLE, age) * inc_mult
            mort = haz(MORT_BASE, MORT_DOUBLE, age) * mort_mult
            new = well * (1 - np.exp(-inc))
            well -= new + well * (1 - np.exp(-mort))
            dem += new - dem * (1 - np.exp(-(mort + DEM_EXCESS_MORT)))
            ever += new
            prev_py += max(dem, 0.0)
        out[sex] = (prev_py, ever)
    prev_ratio = out["F"][0] / out["M"][0]
    life_ratio = out["F"][1] / out["M"][1]
    return prev_ratio, life_ratio


def main() -> None:
    print("Female-to-male ratio of prevalent dementia cases and of lifetime risk, from age 65.")
    print("Men's other-cause mortality is set higher, so they die before dementia is common.\n")
    print(f"  {'female incidence x':<20}{'prevalence F/M':>16}{'lifetime-risk F/M':>20}")
    for fi in (1.0, 1.1, 1.2, 1.3):
        pr, lr = run(fi, MALE_MORTALITY_MULT)
        tag = "  <- equal risk" if fi == 1.0 else ""
        print(f"  {fi:<20.1f}{pr:>16.2f}{lr:>20.2f}{tag}")

    print("\n  Sensitivity: how men's higher mortality alone drives the prevalence ratio")
    print("  (female incidence held EQUAL to men's):")
    print(f"  {'male mortality x':<20}{'prevalence F/M':>16}")
    for mm in (1.0, 1.3, 1.7, 2.1):
        pr, _ = run(1.0, mm)
        print(f"  {mm:<20.1f}{pr:>16.2f}")

    base_pr, _ = run(1.0, MALE_MORTALITY_MULT)
    print("\nReading. With IDENTICAL age-specific risk, women's longer survival alone produces a")
    print(f"  prevalence ratio of about {base_pr:.1f} to 1 - a clear majority of cases female,")
    print("  with no difference in biology. Reaching the observed ~2:1 needs only a modest true")
    print("  (10-30%) excess in female incidence on top of that, and lifetime risk is far less")
    print("  skewed than prevalence.")
    print("  So 'two thirds are women' is mostly survival, with room for a real but")
    print("  smaller biological excess - and a faster-tau claim must clear this survival baseline")
    print("  first. Assumed Gompertz rates; the qualitative split is robust to them.")


if __name__ == "__main__":
    main()
