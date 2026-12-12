"""Non-monotone (inverted-U) dose-response: why a two-arm top-dose trial misses a real effect.

Trial-design night (2026-12-12), lens "why trials fail and how to make them informative",
constraint < $100 per person per year.

Motivation: some CNS mechanisms (remyelination / OPC differentiation, and hormetic dosing
generally) have an INVERTED-U dose-response - benefit peaks at an intermediate dose and is lost
at the top dose. The standard AD efficacy test is either (a) placebo vs a single high dose, or
(b) a monotone-trend assumption across doses. This toy shows both are near-blind to a real
intermediate-dose effect, while a single curvature-aware (quadratic) contrast on the SAME people
recovers it. The fix is an analysis/design choice, not more per-person measurement, so it does
not change per-person cost - it stays inside the night's constraint.

This is a synthetic statistical demonstration. It shows a property of trial DESIGNS under an
assumed dose-response shape; it says nothing about whether any real drug has this shape, and
nothing about Alzheimer's disease biology. Not medical advice.
"""

import numpy as np
from scipy import stats

RNG = np.random.default_rng(20261212)

# Five equally spaced arms (placebo + four doses), coded 0..1.
DOSES = np.array([0.0, 0.25, 0.50, 0.75, 1.0])
N_PER_ARM = 100
SIGMA = 1.0  # outcome SD (cognitive-change endpoint, standardized)
PEAK_EFFECT = 0.40  # true benefit at the optimal (intermediate) dose, in SD units
N_SIMS = 4000
ALPHA = 0.05

# Inverted-U truth, zero at placebo AND at the top dose: mu(d) = PEAK * 4 d (1 - d).
# -> effects at the five arms are PEAK * [0, 0.75, 1.0, 0.75, 0]. The TOP dose is back at null.
TRUE_MU = PEAK_EFFECT * 4.0 * DOSES * (1.0 - DOSES)

# Orthogonal polynomial contrasts for five equally spaced levels.
LINEAR = np.array([-2.0, -1.0, 0.0, 1.0, 2.0])
QUADRATIC = np.array([2.0, -1.0, -2.0, -1.0, 2.0])

PEAK_ARM = int(np.argmax(TRUE_MU))  # index of the truly best dose (d = 0.5)


def contrast_t(arm_means, pooled_var, contrast, n_per_arm):
    """Two-sided p-value for a contrast across arms, pooled-variance t-test."""
    value = float(np.dot(contrast, arm_means))
    se = np.sqrt(pooled_var * np.sum(contrast**2) / n_per_arm)
    t = value / se
    df = len(arm_means) * (n_per_arm - 1)
    return 2.0 * stats.t.sf(abs(t), df)


def two_sample_p(a, b):
    """Two-sided Welch t-test p-value for two arms."""
    return float(stats.ttest_ind(a, b, equal_var=False).pvalue)


def run():
    hits = {"two_arm_top": 0, "two_arm_peak": 0, "linear_trend": 0, "quadratic": 0, "anova_any": 0}
    for _ in range(N_SIMS):
        data = [RNG.normal(TRUE_MU[i], SIGMA, N_PER_ARM) for i in range(len(DOSES))]
        arm_means = np.array([d.mean() for d in data])
        # Pooled within-arm variance across all five arms.
        pooled_var = np.mean([d.var(ddof=1) for d in data])

        # (1) Conventional two-arm test: placebo vs the TOP dose (true diff = 0).
        if two_sample_p(data[0], data[-1]) < ALPHA:
            hits["two_arm_top"] += 1
        # (2) Two-arm test IF you had guessed the optimal dose (rarely known in advance).
        if two_sample_p(data[0], data[PEAK_ARM]) < ALPHA:
            hits["two_arm_peak"] += 1
        # (3) Monotone linear-trend contrast across all arms (net trend ~ 0 for a symmetric U).
        if contrast_t(arm_means, pooled_var, LINEAR, N_PER_ARM) < ALPHA:
            hits["linear_trend"] += 1
        # (4) Curvature-aware single quadratic contrast on the same people.
        if contrast_t(arm_means, pooled_var, QUADRATIC, N_PER_ARM) < ALPHA:
            hits["quadratic"] += 1
        # (5) Omnibus one-way ANOVA (any difference; detects but does not describe shape).
        if stats.f_oneway(*data).pvalue < ALPHA:
            hits["anova_any"] += 1

    return {k: v / N_SIMS for k, v in hits.items()}


def main():
    print("Inverted-U dose-response power demonstration")
    print("=" * 64)
    print(f"Arms (dose code):      {DOSES.tolist()}")
    print(f"True effect vs placebo:{np.round(TRUE_MU, 3).tolist()}  (SD units)")
    print(f"Peak effect:           {PEAK_EFFECT} SD at dose {DOSES[PEAK_ARM]}")
    print(f"Top dose effect:       {TRUE_MU[-1]:.2f} SD  (back at null)")
    print(f"n/arm = {N_PER_ARM}, sigma = {SIGMA}, sims = {N_SIMS}, alpha = {ALPHA}")
    print("-" * 64)
    power = run()
    labels = {
        "two_arm_top": "Two-arm: placebo vs TOP dose (the usual design)",
        "linear_trend": "Monotone linear-trend contrast (all arms)",
        "quadratic": "Curvature-aware QUADRATIC contrast (all arms)",
        "anova_any": "Omnibus ANOVA (any difference)",
        "two_arm_peak": "Two-arm: placebo vs the true best dose (if known)",
    }
    for key in ["two_arm_top", "linear_trend", "quadratic", "anova_any", "two_arm_peak"]:
        print(f"  {labels[key]:<50s} power = {power[key]:.3f}")
    print("-" * 64)
    print("Reading:")
    print("- A real 0.40 SD intermediate-dose effect is INVISIBLE to the two-arm top-dose")
    print("  test and to a monotone-trend analysis (both sit near the 0.05 false-positive")
    print("  floor), because the top dose is back at null and the symmetric U has ~zero net")
    print("  linear trend.")
    print("- One curvature-aware quadratic contrast on the SAME participants recovers it.")
    print("- Cost: the per-person measurement is identical; sampling more DOSES and using a")
    print("  curvature-aware primary is an analysis/design choice, so per-person-per-year cost")
    print("  is unchanged. More arms cost more TOTAL enrollment, not more per person.")
    print("- Caveat: this assumes the inverted-U shape; it demonstrates a design property, not")
    print("  that any real drug is non-monotone. If the truth is monotone, the linear contrast")
    print("  is the efficient test and the quadratic one wastes power - so the honest primary")
    print("  is a shape-robust procedure (e.g. MCP-Mod), not a fixed quadratic bet.")


if __name__ == "__main__":
    main()
