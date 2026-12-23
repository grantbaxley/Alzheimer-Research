"""A signal hidden in failed trials: stage-stratified meta-analysis recovers what trials cancel.

Cross-domain night (2026-12-22), constraint "look for a signal in the last 10 years of negative or
failed results". The verified AD pattern across negative trials is directional: anti-amyloid benefit
concentrates in EARLY / low-tau strata (donanemab, lecanemab subgroups) while harm concentrates at
LATE stage or high dose (BACE inhibitors, semagacestat). If a true effect is stage-dependent -
benefit early, harm late - a trial that enrolls a mix can net to ~0 and "fail", yet the signal is
real and recoverable by STRATIFYING on stage across the failures.

This toy simulates K underpowered trials, each enrolling early- and late-stage participants, with a
true per-person effect POSITIVE early and NEGATIVE late (so each trial's overall effect is ~0,
ns). It shows: every trial's primary is null; naive pooling of all trials stays null (the strata
cancel); but a stage-stratified meta-analysis recovers a clear early benefit and late harm.

Borrowed principle (oncology checkpoint inhibitors, CETP inhibitors): a run of failures is often a
wrong-POPULATION result, not a wrong-idea result, and re-reading the negatives by the right stratum
turns them informative. Synthetic design/meta-analysis demonstration; not a claim about AD biology,
and not medical advice.
"""

import numpy as np
from scipy import stats

RNG = np.random.default_rng(20261222)
K = 12  # failed trials
N = 200  # participants per trial
B_EARLY = 0.30  # true benefit in the early-stage stratum (SD units)
B_LATE = 0.30  # true harm in the late-stage stratum (SD units)
NOISE = 1.0


def trial(frac_early=0.5):
    early = RNG.random(N) < frac_early
    effect = np.where(early, B_EARLY, -B_LATE)
    outcome = effect + RNG.normal(0.0, NOISE, N)
    return outcome, early


def pooled_t(values):
    """One-sample t vs 0 for a concatenated effect-estimate array."""
    t = stats.ttest_1samp(values, 0.0)
    return float(np.mean(values)), float(t.pvalue)


def main():
    print("Signal hidden in failed trials: stage-stratified recovery")
    print("=" * 66)
    primary_ns = 0
    all_vals, early_vals, late_vals = [], [], []
    for _ in range(K):
        out, early = trial()
        p_primary = stats.ttest_1samp(out, 0.0).pvalue
        if p_primary >= 0.05:
            primary_ns += 1
        all_vals.append(out)
        early_vals.append(out[early])
        late_vals.append(out[~early])
    allv = np.concatenate(all_vals)
    ev = np.concatenate(early_vals)
    lv = np.concatenate(late_vals)

    print(f"  trials with a NULL primary endpoint        : {primary_ns}/{K}")
    m, p = pooled_t(allv)
    print(f"  naive pooled effect (all strata together)  : {m:+.3f} SD  (p = {p:.2f})")
    m, p = pooled_t(ev)
    print(f"  stage-stratified: EARLY stratum pooled      : {m:+.3f} SD  (p = {p:.1e})")
    m, p = pooled_t(lv)
    print(f"  stage-stratified: LATE stratum pooled       : {m:+.3f} SD  (p = {p:.1e})")
    print("-" * 66)
    print("Reading:")
    print("- Every trial's primary is null and naive pooling stays null, because an early benefit")
    print("  and a late harm cancel within each mixed-stage trial.")
    print("- A stage-stratified meta-analysis across the SAME failed trials recovers a clear early")
    print("  benefit and late harm - the signal was in the negatives, hidden by mixing stages.")
    print("- This matches the verified AD direction (anti-amyloid benefit early/low-tau; harm")
    print("  late/high dose) and the oncology/CETP lesson: failures are often wrong-population,")
    print("  not wrong-idea. Re-read the negatives by stage before abandoning a mechanism.")
    print("- Caveat: this assumes a genuinely stage-dependent effect; if the true effect is zero")
    print("  everywhere, stratifying will manufacture nothing (both strata read ~0). Real stage")
    print("  stratification across trials also risks multiplicity and ecological confounding.")


if __name__ == "__main__":
    main()
