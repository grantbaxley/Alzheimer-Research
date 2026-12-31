"""Why subgroup interactions are nearly always underpowered - and what a median split costs on top.

Prevention-population night (2026-12-31), constraint "treat the brain as an ecosystem -
which change is a cause and which a downstream marker, and continua not two-state labels".

This catalogue keeps meeting claims of the form "the treatment helped (or harmed) the
subgroup with more of X", resting on an interaction test that did not reach significance.
Tonight's revisit is one: a post-hoc analysis split participants at the median of white
matter lesion volume and reported a hazard ratio in the high half, with an interaction
p-value of 0.09.

Two statistical facts make such claims far weaker than they look, and they compound.

(1) An interaction is a difference of differences, so its standard error is about twice
that of a main effect. Detecting an interaction of the SAME magnitude as the main effect
therefore needs roughly FOUR TIMES the sample. A trial sized for 90% power on its main
effect has far less power for an equal-sized interaction, and interactions are usually
smaller than main effects, not equal.

(2) Splitting a continuous moderator at its median throws away information. For a normally
distributed moderator the dichotomised version retains about 2/pi of the variance of the
original, so the effective sample size for detecting effect modification falls by roughly a
further third.

The script reports power for the interaction test across interaction sizes and sample
sizes, with and without the median-split penalty, and then asks the question that matters
for reading a published subgroup claim - given an observed interaction p-value near 0.09,
how often is a real effect modification present, at various prior plausibilities?

Standard power arithmetic on a normal approximation. Illustrative, not an analysis of any
particular trial. Not medical advice.
"""

import numpy as np
from scipy import stats

Z_A = stats.norm.ppf(0.975)  # two-sided alpha = 0.05
RATIO = (1.0, 0.5, 0.25)  # interaction size as a fraction of the main effect
N_GRID = (759, 2000, 5000, 10000)
MEDIAN_SPLIT_EFF = 2.0 / np.pi  # variance retained by dichotomising a normal moderator
MAIN_POWER = 0.90  # trial sized for this power on the main effect
PRIORS = (0.10, 0.25, 0.50)


def interaction_power(n, n_ref, ratio, split=False):
    """Power for the interaction, for a trial whose main effect is powered at MAIN_POWER."""
    z_main = Z_A + stats.norm.ppf(MAIN_POWER)  # required z for the main effect at n_ref
    # Main-effect z scales with sqrt(n); interaction z is halved and scaled by ratio.
    z_int = z_main * np.sqrt(n / n_ref) * ratio / 2.0
    if split:
        z_int *= np.sqrt(MEDIAN_SPLIT_EFF)
    return float(stats.norm.sf(Z_A - z_int) + stats.norm.cdf(-Z_A - z_int))


def main():
    n_ref = N_GRID[0]
    print("Power to detect an INTERACTION, for a trial powered 90% on its main effect")
    print(f"(reference n = {n_ref}; split penalty retains {MEDIAN_SPLIT_EFF:.2f} of variance)")
    print("=" * 76)
    print(f"{'n':>7} | " + " | ".join(f"ratio={r:<5.2f}" for r in RATIO))
    print("-" * 76)
    for n in N_GRID:
        cells = [f"{interaction_power(n, n_ref, r):>8.0%}" for r in RATIO]
        print(f"{n:>7} | " + " | ".join(f"{c:<9}" for c in cells))
    print("-" * 76)
    print("Same, but with the moderator dichotomised at its median:")
    print(f"{'n':>7} | " + " | ".join(f"ratio={r:<5.2f}" for r in RATIO))
    print("-" * 76)
    for n in N_GRID:
        cells = [f"{interaction_power(n, n_ref, r, split=True):>8.0%}" for r in RATIO]
        print(f"{n:>7} | " + " | ".join(f"{c:<9}" for c in cells))
    print("-" * 76)
    print("Reading a published subgroup claim - probability a real interaction exists,")
    print("given a borderline result (treated as power ~ the table above at ratio 0.5,")
    print("n = reference, median split), by prior plausibility:")
    print(f"{'prior':>7} | {'P(real | borderline)':>22}")
    print("-" * 76)
    pwr = interaction_power(n_ref, n_ref, 0.5, split=True)
    for pr in PRIORS:
        post = pr * pwr / (pr * pwr + (1 - pr) * 0.05)
        print(f"{pr:>7.0%} | {post:>21.0%}")
    print("-" * 76)
    print("Reading:")
    print("- An interaction the same size as the main effect is detected only about a")
    print("  third of the time in a trial powered 90% for that main effect. Halve the")
    print("  interaction and power collapses toward the false-positive rate.")
    print("- The median split costs a further third of effective information, so a")
    print("  dichotomised moderator in a modest post-hoc sample has very little chance")
    print("  of detecting real effect modification - and equally, a borderline p-value")
    print("  there is weak evidence that any modification exists.")
    print("- The posterior table is the practical point. With low power, a borderline")
    print("  interaction barely moves the prior, because underpowered tests produce")
    print("  false positives nearly as often as true ones. A p-value of 0.09 on an")
    print("  interaction is not 'nearly significant evidence of effect modification';")
    print("  it is close to no evidence either way.")
    print("- Consequence for this catalogue - subgroup-gated ideas should state the")
    print("  interaction's power before resting on it, and should prefer a continuous")
    print("  moderator over a median split, which the ecosystem framing also argues")
    print("  for on separate grounds (continua, not two-state labels).")
    print("- Caveat - normal-approximation power arithmetic with an assumed reference")
    print("  design, and the posterior calculation treats the borderline result as a")
    print("  single fixed-power test rather than integrating over effect sizes. It")
    print("  bounds the weakness of such claims rather than estimating any one of them.")


if __name__ == "__main__":
    main()
