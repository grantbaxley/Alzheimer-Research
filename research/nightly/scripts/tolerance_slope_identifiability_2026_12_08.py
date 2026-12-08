"""Is resilience-as-TOLERANCE a measurable per-person target, or mostly measurement noise?
(night of 2026-12-08, resilience lens "pathology but not disease", constraint "start from sleep";
revisit of drug-target-mr-pipeline handled in the log.)

Resilience is framed two ways. RESISTANCE = low pathology for your age (just measure pathology).
TOLERANCE = a flat cognition-vs-pathology slope: two people with identical amyloid/tau, one demented
and one normal, differ in how much cognition they lose per unit pathology. Tolerance is the
interesting target (what a drug would push), but it is a real PER-PERSON target only if an
individual's slope can be estimated above measurement error. This script asks that before we chase
any lever (sleep, a drug) that supposedly raises tolerance.

Model. Person i: cognition C_ij = a_i - b_i * P_ij + e_ij over visits j, where P is pathology
(standardised across the population, so b_i is "cognition SD lost per 1 SD pathology"; tolerance =
low b_i), and e_ij is cognition measurement noise, SD sigma_C (z units). The population has a TRUE
between-person slope SD tau_b. An individual slope is estimated by OLS over that person's visits:
    Var(b_hat_i) = sigma_C^2 / Sxx_i,  Sxx_i = sum_j (P_ij - mean_i P)^2.
With pathology accumulating ~linearly at g (SD/yr) over T years at v equally spaced visits, Sxx is
set by how far the person's pathology MOVES in-study. Cohort reliability of individual slopes is
    lambda = tau_b^2 / (tau_b^2 + Var(b_hat)).
lambda near 1 = individual tolerance is identifiable and targetable; near 0 = the per-person slope
is noise and tolerance is only a group construct.

A structural measurement model, not fit to any person; it uses only published-scale assumptions
(amyloid accumulates slowly; cognition composites have test-retest noise). Not medical advice.
"""

from __future__ import annotations

import numpy as np

SIGMA_C = 0.30  # cognition composite measurement noise, z units (test-retest ~0.9 reliability)
TAU_B = 0.20  # true between-person SD of the vulnerability slope (cognition SD per pathology SD)
# Amyloid: population spread ~100 Centiloid; accumulation ~1.5-3 CL/yr in accumulators =>
# g ~ 0.015-0.03 SD/yr. Tau-PET accumulates faster in symptomatic disease; include a fast case.
G_RATES = {
    "amyloid slow (0.02 SD/yr)": 0.02,
    "tau mid (0.06 SD/yr)": 0.06,
    "fast (0.15 SD/yr)": 0.15,
}


def sxx(g, t_years, v):
    """Within-person sum of squares of standardised pathology over v equally spaced visits."""
    t = np.linspace(0.0, t_years, v)
    p = g * t  # person's pathology trajectory in SD units (slope term only; intercept drops out)
    return float(np.sum((p - p.mean()) ** 2))


def reliability(g, t_years, v, sigma_c=SIGMA_C, tau_b=TAU_B):
    sx = sxx(g, t_years, v)
    if sx == 0:
        return 0.0
    var_bhat = sigma_c**2 / sx
    return tau_b**2 / (tau_b**2 + var_bhat)


def within_person_change_for_lambda(target, t_years, v, sigma_c=SIGMA_C, tau_b=TAU_B):
    """Within-person pathology change (SD) over the study needed to reach reliability target."""
    # need Sxx >= sigma_c^2 * target/(tau_b^2 (1-target)); solve for g then change = g*t_years
    need_sxx = sigma_c**2 * target / (tau_b**2 * (1 - target))
    unit = sxx(1.0, t_years, v)  # Sxx at g=1
    g_need = (need_sxx / unit) ** 0.5
    return g_need * t_years


def main() -> None:
    print("Reliability of an INDIVIDUAL tolerance slope (cognition-vs-pathology), lambda.")
    print(f"Assumptions: cognition noise sigma_C={SIGMA_C} SD; true between-person slope SD")
    print(
        f"tau_b={TAU_B} (cognition SD per pathology SD). Pathology standardised population-wide.\n"
    )

    designs = [("annual x5 / 4y", 4.0, 5), ("annual x3 / 2y", 2.0, 3), ("dense x9 / 8y", 8.0, 9)]
    print(f"   {'pathology accrual':<26} " + "".join(f"{d[0]:>16}" for d in designs))
    for label, g in G_RATES.items():
        cells = "".join(f"{reliability(g, T, v):>16.3f}" for _, T, v in designs)
        print(f"   {label:<26} {cells}")

    print(
        "\n  (lambda>=0.5 is a weak individual signal; >=0.7 usable. Pathology accrual is how fast"
    )
    print("   the person's pathology MOVES during the study - slow for amyloid, faster for tau.)\n")

    print(
        "What within-person pathology change (in SD) would an individual slope need to be usable?"
    )
    for label, T, v in designs:
        c5 = within_person_change_for_lambda(0.5, T, v)
        c7 = within_person_change_for_lambda(0.7, T, v)
        yrs5, yrs7 = c5 / 0.02, c7 / 0.02
        print(f"   {label:<16}: need ~{c5:.2f} SD (lam 0.5) / ~{c7:.2f} SD (lam 0.7) of pathology")
        print(
            f"   {'':16}  change in-study; at ~0.02 SD/yr (amyloid) ~{yrs5:.0f}-{yrs7:.0f} years."
        )

    print("\nCross-sectional alternative ('residual reserve' = cognition minus prediction from")
    print(
        "pathology at one visit). Its reliability is capped by cognition reliability, and because"
    )
    print(
        "cross-sectional variance of cognition explained by pathology is small, the residual mostly"
    )
    print("re-measures cognition/premorbid ability, not pathology-specific tolerance:")
    rel_cog = 1 - SIGMA_C**2 / (1.0 + SIGMA_C**2)  # cognition reliability if true cog var ~1
    for r2 in (0.10, 0.20, 0.35):
        # fraction of the reliable cognition variance that is NOT pathology (the 'reserve-ish' part)
        reserve_frac = 1 - r2
        pct = reserve_frac * 100
        print(f"   R^2(cognition~pathology)={r2:.2f}: residual keeps ~{pct:.0f}% of cognition")
        print(f"   {'':3} variance; reliable ~{rel_cog:.2f}, but mixes reserve + premorbid IQ.")

    print("\nReading (skeptic's view):")
    print("- With realistic slow pathology accrual, an individual's tolerance slope is NOT")
    print("  identifiable: the per-person slope SE dwarfs the true between-person SD (lambda ~ 0).")
    print("  Tolerance is a GROUP/population construct, not a per-person readout, until pathology")
    print("  moves ~1 SD within the study - decades for amyloid, feasible only in fast tau phases.")
    print("- So 'raise this person's tolerance' is not yet a measurable endpoint; a tolerance drug")
    print("  must be judged on a GROUP slope (interaction term), not an individual reserve score.")
    print("- The cross-sectional residual-reserve shortcut mostly re-reads cognition/premorbid")
    print("  ability; worth adding to a pathology measure only if a reserve MARKER tracks true")
    print("  reserve well above its own noise - a high bar these data say is rarely met.")
    print("Structural measurement model; assumed scales, not fit to data.")


if __name__ == "__main__":
    main()
