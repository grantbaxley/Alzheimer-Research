"""ADAD/Down-syndrome onset variance: how much timing is modifiable when amyloid is fixed.

Cross-domain night (2026-12-21), constraint "focus on Down syndrome / autosomal-dominant AD (ADAD) -
what do they reveal?". These are the strongest PRO-amyloid natural experiments: a PSEN1/PSEN2/APP
mutation (or trisomy-21 APP triplication) makes amyloid near-deterministic, and symptom onset is
largely predicted by WHICH mutation a family carries. But onset is not fixed to the year: within a
single mutation there is residual variability, and that residual - with the amyloid clock held fixed
by genotype - is modifier / resilience / measurement, NOT the amyloid driver.

This partitions onset-age variance into BETWEEN-mutation (the amyloid clock) and WITHIN-mutation
(modifiable without touching amyloid). Inputs are anchored to Ryman 2014 (PMID 24928124): mutation +
family predict individual onset with r^2 > 0.38, so the clock explains AT LEAST ~38% of onset
and the residual (up to ~62%) is modifier + measurement - an UPPER BOUND on the modifiable share,
because parental-AAO prediction understates the full clock. The protective variants that delayed
onset by a decade or more in single ADAD carriers (APOE3-Christchurch; RELN-COLBOS) show the tail of
the modifier distribution dwarfs its SD.

A variance-accounting toy on assumed parameters; it says nothing new about AD biology and is not
medical advice.
"""

import numpy as np

RNG = np.random.default_rng(20261221)
N_MUT = 40  # distinct ADAD mutations
PER_MUT = 300  # carriers per mutation
# Anchored to Ryman 2014 (PMID 24928124): mutation+family predict onset with r^2 > 0.38, so the
# amyloid "clock" explains ~38% of individual onset variance (a FLOOR - parental-AAO prediction
# understates the full clock), leaving up to ~62% as modifier/measurement residual (an upper bound).
BETWEEN_SD = 5.5  # SD of mutation-specific expected onset age (the amyloid clock), years
WITHIN_SD = 7.1  # residual within-mutation onset spread (modifier + measurement), years


def main():
    mut_mean = RNG.normal(48.0, BETWEEN_SD, N_MUT)  # each mutation's expected onset age
    onset = np.concatenate([RNG.normal(m, WITHIN_SD, PER_MUT) for m in mut_mean])
    labels = np.repeat(np.arange(N_MUT), PER_MUT)
    grand = onset.mean()
    # Between-mutation variance (amyloid clock) vs within-mutation variance (modifiable).
    group_means = np.array([onset[labels == k].mean() for k in range(N_MUT)])
    between_var = PER_MUT * np.sum((group_means - grand) ** 2) / (len(onset) - 1)
    within_var = np.sum(
        [np.sum((onset[labels == k] - group_means[k]) ** 2) for k in range(N_MUT)]
    ) / (len(onset) - 1)
    total = between_var + within_var

    print("ADAD onset-age variance decomposition (illustrative DIAN-like inputs)")
    print("=" * 72)
    print(f"  between-mutation SD (amyloid clock) : {np.sqrt(between_var):5.2f} yr")
    print(f"  within-mutation SD (modifiable)     : {np.sqrt(within_var):5.2f} yr")
    print(f"  within-mutation share of variance   : {within_var / total:5.1%}")
    print("-" * 72)
    print("Reading:")
    print("- Ryman 2014 (r^2>0.38): the amyloid clock explains at LEAST ~38% of onset timing -")
    print("  the pro-amyloid reading of ADAD/DS is intact and strong.")
    print("- But the residual (up to ~62%), with amyloid held fixed by genotype, is modifier +")
    print("  measurement: a bounded but real non-amyloid target for delaying onset, and an UPPER")
    print("  bound because parental-AAO prediction understates the full clock.")
    print("- Single extreme protective variants (APOE3-Christchurch ~3-decade delay; RELN-COLBOS)")
    print("  dwarf the typical modifier spread - both brake downstream TAU despite high amyloid -")
    print("  so the ceiling on a downstream (tau/APOE/Reelin) brake is high.")
    print("- Caveat: the SD split here is illustrative, chosen to hit Ryman r^2~0.38; a precise")
    print("  within-mutation residual SD in years is not established, and part of the residual is")
    print("  stochastic/measurement, not a steerable lever.")


if __name__ == "__main__":
    main()
