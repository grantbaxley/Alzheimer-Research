"""Studying resilience only in symptomatic people manufactures a reserve paradox out of nothing.

Resilience night (2026-12-26), constraint "focus on people who are already symptomatic (MCI or mild
dementia), not prevention". That constraint is not neutral. Enrolling only people who have already
crossed the symptom threshold is conditioning on a COLLIDER, and the conditioning has a direction.

Setup. Each person has a resilience factor R (reserve, a protective variant, anything) and a
pathology growth rate g, INDEPENDENT by construction - R has no effect on how fast pathology
accumulates. Pathology is g*t. Symptoms begin when pathology exceeds a threshold that R raises, so
onset is (theta + k*R)/g, so larger R genuinely delays onset. k is how much protection R buys.

Now enrol only those symptomatic by time T. To be symptomatic despite a high R, a person needs a
high g. So within the enrolled sample R and g become POSITIVELY correlated even though they are
independent in the population. If cognitive decline after onset tracks g, high-reserve patients
will appear to decline FASTER - the much-discussed reserve paradox - with no biology behind it.

Two further cases are run. A factor with no protective effect (k=0) induces no artifact, confirming
the artifact needs genuine protection. And a factor that also truly slows progression shows the
artifact working the other way, erasing a real benefit.

Synthetic selection-bias demonstration. It does not show the reserve paradox IS an artifact - only
that the artifact is large enough to produce one, and that symptomatic-only designs cannot tell the
difference. Not medical advice.
"""

import numpy as np

RNG = np.random.default_rng(20261226)
N = 400_000
THETA = 1.0  # baseline pathology threshold for symptoms
T_ENROL = 1.0  # enrolment horizon (arbitrary time units)
G_MEAN, G_SD = 1.0, 0.30  # pathology growth rate in the population
K_GRID = (0.0, 0.10, 0.25, 0.50)  # how much pathology R lets a person tolerate
SLOWING_GRID = (0.0, 0.15)  # genuine reduction in growth rate per unit R


def run(k, slowing):
    r = RNG.normal(0.0, 1.0, N)
    g = RNG.normal(G_MEAN, G_SD, N) - slowing * r  # slowing>0 means R truly slows pathology
    g = np.clip(g, 0.05, None)
    onset = (THETA + k * r) / g
    sick = onset <= T_ENROL
    pop_corr = float(np.corrcoef(r, g)[0, 1])
    if sick.sum() < 1000:
        return pop_corr, float("nan"), float("nan"), sick.mean()
    sick_corr = float(np.corrcoef(r[sick], g[sick])[0, 1])
    # Apparent post-onset decline difference, top versus bottom reserve tertile among the enrolled.
    rs, gs = r[sick], g[sick]
    lo, hi = np.quantile(rs, [1 / 3, 2 / 3])
    diff = float(gs[rs >= hi].mean() - gs[rs <= lo].mean())
    return pop_corr, sick_corr, diff, float(sick.mean())


def main():
    print("Resilience studied only in the symptomatic - an induced reserve paradox")
    print("R and pathology growth are INDEPENDENT in the population by construction")
    print("=" * 78)
    for slowing in SLOWING_GRID:
        label = "no true effect" if slowing == 0 else f"R truly slows growth by {slowing}"
        print(f"[{label}]")
        print(
            f"{'k':>5} | {'enrol':>6} | {'corr pop':>9} | {'corr sick':>10} | {'decline diff':>12}"
        )
        print("-" * 78)
        for k in K_GRID:
            pop, sick, diff, frac = run(k, slowing)
            print(f"{k:>5.2f} | {frac:>6.1%} | {pop:>9.3f} | {sick:>10.3f} | {diff:>+12.3f}")
        print("-" * 78)
    print("Reading:")
    print("- Top block, k=0 - a factor with no protective effect induces nothing. The artifact is")
    print("  not a property of the design alone; it needs the factor to genuinely delay onset.")
    print("- Top block, k>0 - as protection grows, the enrolled sample shows an increasingly")
    print("  POSITIVE correlation between the protective factor and pathology growth rate, and a")
    print("  positive apparent decline difference, even though the two are independent in the")
    print("  population. The better the factor protects, the worse it looks after diagnosis.")
    print("- So the reserve paradox is exactly what a symptomatic-only design would produce from a")
    print("  genuinely protective factor with no effect on progression whatsoever.")
    print("- Bottom block is worse. When R truly slows progression, the artifact ERASES it - a")
    print("  population correlation of -0.447 reads as +0.012 in the enrolled sample once k=0.25.")
    print("  A genuinely protective factor that genuinely slows decline looks like it does")
    print("  nothing. The bias is an upward push on apparent growth rate, so it can either")
    print("  manufacture a paradox or hide a real benefit, depending on the truth.")
    print("- Practical consequence - a post-diagnosis association between a resilience factor and")
    print("  decline rate is uninterpretable on its own. Either sample at fixed AGE rather than at")
    print("  fixed symptom status, or measure pathology and condition on it, so the collider is")
    print(
        "  blocked. Reporting baseline pathology by resilience stratum is the minimum diagnostic -"
    )
    print("  if the high-reserve group carries more pathology at entry, the collider is open.")
    print("- Caveat - synthetic, linear growth, a single threshold, decline proportional to")
    print("  growth rate, and no measurement error or competing mortality. It bounds the")
    print("  direction and rough scale of the bias, not its exact size in any real cohort.")


if __name__ == "__main__":
    main()
