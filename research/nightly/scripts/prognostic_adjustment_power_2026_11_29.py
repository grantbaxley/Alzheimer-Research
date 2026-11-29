"""Borrowing from online experiments: how much smaller can a trial be if each person's own
predicted decline is used to adjust the result?
(night of 2026-11-29, trial-design lens, "use a field outside medicine" constraint).

Technology companies run thousands of experiments and cut the people needed by adjusting each
result for that person's behaviour before the experiment (the CUPED method). The medical analogue
adjusts for a prognostic score - a prediction of each participant's decline, built from data
outside the trial. If the score correlates rho with the outcome, the outcome's unexplained
variance falls by a factor (1 - rho^2), and so does the number of people needed, without bias
because the score is fixed before randomisation.

PART 1  people per arm for 80% power to detect the lecanemab-sized effect (0.45 CDR-SB points at
        18 months, spread of individual change SD 2.34 derived from the trial's interval;
        doi 10.1056/NEJMoa2212948), by the score's correlation with the outcome.
PART 2  a simulation check that the adjusted estimate stays unbiased and reaches the stated
        power, including when the score is miscalibrated (a constant offset and a slope error).
PART 3  the same for a prevention-sized effect (0.10 SD on a cognitive composite).

The correlations are ASSUMED and swept; the night's log reports the published ones. Synthetic
data; a design calculation, not a claim about any treatment. Not medical advice.
"""

from __future__ import annotations

import numpy as np
from scipy import stats

EFFECT, SD = 0.45, 2.34
RHOS = (0.0, 0.3, 0.5, 0.7)


def n_needed(effect: float, sd: float, rho: float, power: float = 0.8) -> float:
    z = stats.norm.ppf(0.975) + stats.norm.ppf(power)
    return 2 * (z * sd * np.sqrt(1 - rho**2) / effect) ** 2


def simulate(rho: float, n: int, rng, reps: int = 2000, offset=0.0, slope=1.0):
    """Return mean estimate and power of the score-adjusted analysis."""
    est, hits = [], 0
    for _ in range(reps):
        arm = np.repeat([0, 1], n)
        prognosis = rng.normal(0, 1, 2 * n)  # true standardised prognosis
        y = SD * (rho * prognosis + np.sqrt(1 - rho**2) * rng.normal(0, 1, 2 * n)) - EFFECT * arm
        score = offset + slope * prognosis  # the score used in the analysis
        x = np.column_stack([np.ones(2 * n), arm, score])
        beta, *_ = np.linalg.lstsq(x, y, rcond=None)
        resid = y - x @ beta
        cov = resid @ resid / (2 * n - 3) * np.linalg.inv(x.T @ x)
        est.append(-beta[1])
        hits += abs(beta[1] / np.sqrt(cov[1, 1])) > 1.96
    return float(np.mean(est)), hits / reps


def main() -> None:
    rng = np.random.default_rng(0)
    print("PART 1. People per arm, lecanemab-sized effect (0.45 points; SD of change 2.34)")
    base = n_needed(EFFECT, SD, 0.0)
    for rho in RHOS:
        n = n_needed(EFFECT, SD, rho)
        print(f"  score correlation {rho:.1f}: {n:6.0f} per arm ({1 - n / base:.0%} fewer)")

    print("\nPART 2. Simulation check at the Part 1 sample size (target power 0.80)")
    for rho in (0.5, 0.7):
        n = int(round(n_needed(EFFECT, SD, rho)))
        for label, off, sl in (("well calibrated", 0.0, 1.0), ("offset and slope wrong", 0.8, 0.5)):
            m, pw = simulate(rho, n, rng, offset=off, slope=sl)
            print(f"  rho {rho}, n={n}, {label:<24} mean estimate {m:.2f}, power {pw:.2f}")

    print("\nPART 3. Prevention-sized effect (0.10 SD on a cognitive composite)")
    for rho in RHOS:
        print(f"  score correlation {rho:.1f}: {n_needed(0.10, 1.0, rho):6.0f} per arm")

    print("\nReading. A prognostic score that correlates 0.5 with the outcome cuts the people")
    print("needed by a quarter; at 0.7, by half. The estimate stays unbiased, and a score that is")
    print("offset or on the wrong scale costs nothing because the analysis re-fits it - only")
    print("its correlation with the outcome matters. The gain depends entirely on how well")
    print("individual decline can be predicted. Published Alzheimer's prognostic scores")
    print("correlate 0.30-0.46 with change (doi 10.1002/trc2.70181), which by Part 1 saves")
    print("roughly 9-20% of participants - useful, not transformative; online experiments,")
    print("where the pre-period correlates about 0.7, save half. Synthetic data.")


if __name__ == "__main__":
    main()
