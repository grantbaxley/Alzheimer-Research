"""Minimal detectable change for within-person cognitive IMPROVEMENT endpoints.

Frontier-scan night (2026-12-18). Grounds the revisit idea improvement-endpoint-validation: to score
a reversal/improvement trial on its own terms you need a readout whose within-person improvement
exceeds its own retest noise. The standard bar is the minimal detectable change:

    MDC95 = 1.96 * sqrt(2) * SEM,   SEM = SD * sqrt(1 - ICC)      (Weir 2005, PMID 15705040)

so in within-person SD units (SD = 1):  MDC95 = 2.772 * sqrt(1 - ICC).

This computes MDC for candidate passive/at-home measures at their reported test-retest reliabilities
(M2C2 ambulatory burst battery ICC ~0.89-0.97, burst-AGGREGATED; connected-speech averaged ICC
~0.75) and asks which plausible within-person gains clear it: a RECOVERY-SLEEP rebound (a large,
real, reversible gain, the proposed positive control) versus a disease-modifying DRUG effect (small;
approved anti-amyloid drugs slow decline by a fraction of an SD, not raise cognition). It also shows
how averaging over a group shrinks the detectable change (MDC / sqrt(n)) - why 'improvement' is far
easier as a GROUP endpoint than as a per-person readout.

Illustrative effect sizes are labelled as such; the ICCs are from the revisit's cited sources. This
is a measurement-design calculation, not a clinical claim, and not medical advice.
"""

import math

CANDIDATES = [
    ("M2C2 burst battery (best, aggregated)", 0.97),
    ("M2C2 burst battery (low end, aggregated)", 0.89),
    ("connected-speech (averaged samples)", 0.75),
]

# Illustrative within-person gains, in SD units of the measure.
GAINS = [
    ("recovery-sleep rebound (full; often only partial)", 1.0),  # large, real, reversible
    ("optimistic disease-modifying drug, per person", 0.25),  # generous for an AD DMT
    ("typical approved anti-amyloid effect, per person", 0.10),  # slows decline, not a rise
]


def mdc_sd_units(icc):
    """MDC95 in within-person SD units (SD = 1)."""
    return 1.96 * math.sqrt(2.0) * math.sqrt(1.0 - icc)


def main():
    print("Minimal detectable change for within-person improvement endpoints")
    print("=" * 72)
    print("MDC95 = 1.96 * sqrt(2) * SD * sqrt(1 - ICC); shown in within-person SD units.")
    print("-" * 72)
    mdcs = [(name, icc, mdc_sd_units(icc)) for name, icc in CANDIDATES]
    for name, icc, m in mdcs:
        print(f"  {name:<34s} ICC={icc:.2f}  MDC95 = {m:.2f} SD per person")
    print("-" * 72)
    print("Can a plausible within-person gain be called 'real' (gain >= MDC95)?")
    for gname, gain in GAINS:
        marks = [f"{name.split()[0]}:{'YES' if gain >= m else 'no'}" for name, _icc, m in mdcs]
        print(f"  gain {gain:>4.2f} SD ({gname})")
        print("      " + "  ".join(marks))
    print("-" * 72)
    icc_mid = 0.89
    per_person = mdc_sd_units(icc_mid)
    print(f"Group endpoint (ICC {icc_mid}): per-person MDC {per_person:.2f} SD, but a group MEAN's")
    for n in (25, 100, 400):
        print(f"  MDC at n={n:<3d} = {per_person / math.sqrt(n):.3f} SD")
    print("-" * 72)
    print("Reading:")
    print("- Only a HIGH-reliability measure (M2C2, ICC~0.97; MDC~0.48 SD) can call a per-person")
    print("  gain real at all, and even then only a LARGE one: a recovery-sleep rebound clears it,")
    print("  a per-person drug effect (<=0.25 SD) does not.")
    print("- Lower-ICC measures (averaged speech, ICC~0.75; MDC~1.39 SD) cannot score per-person")
    print("  improvement at any realistic effect size - they are group-only.")
    print("- Averaging rescues the GROUP endpoint (MDC falls as 1/sqrt(n)): 'improvement' is")
    print("  reachable as a group contrast long before it is a personal readout.")
    print("- Design implication: validate an improvement ruler against a LARGE reversible")
    print("  positive control (recovery sleep) on a HIGH-ICC passive measure before trusting it on")
    print("  a small drug-induced within-person gain. Caveat: ICCs are from small studies, and")
    print("  practice effects can look like improvement - the positive control must outrun both.")


if __name__ == "__main__":
    main()
