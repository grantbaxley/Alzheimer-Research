"""Repurposing night (2026-12-11): how much should an observational repurposing headline shrink?

Lens "safe drugs with a reason to work"; the pick asks, when a claims-data signal and a Mendelian-
randomization estimate disagree, how big is the gap - the likely size of healthy-user bias. This
gives a calibration: the VanderWeele-Ding E-value (Ann Intern Med 2017, DOI 10.7326/M16-2607) is the
minimum strength of association (risk-ratio scale) an unmeasured confounder would need with BOTH the
drug and the outcome to fully explain away an observed association. Compare each repurposing HR's
E-value against a SOURCED benchmark for healthy-user/healthy-adherer bias: adherence to PLACEBO is
associated with ~0.56 mortality odds (Simpson 2006 BMJ, DOI 10.1136/bmj.38875.675486.55), i.e. a
confounder of strength ~1/0.56 = 1.79 is empirically ordinary. If a repurposing signal's E-value is
at or below ~1.79, healthy-adherer confounding ALONE can account for it; it clears the benchmark
only when the E-value exceeds it.

This is a standard sensitivity analysis with assumed/illustrative inputs, not fit to any cohort and
not a claim about any real person or drug. Not medical advice.
"""

from __future__ import annotations

import math

# Healthy-adherer benchmark: good vs poor PLACEBO adherence, mortality OR ~0.56 (Simpson 2006).
# As a confounding strength on the risk-ratio scale: 1/0.56.
HEALTHY_ADHERER_OR = 0.56
BENCHMARK_RR = 1.0 / HEALTHY_ADHERER_OR

# Typical observational "protective" hazard/risk ratios seen in AD repurposing claims analyses.
OBSERVED_HRS = [0.90, 0.85, 0.80, 0.75, 0.70, 0.60, 0.50]


def evalue(rr: float) -> float:
    """VanderWeele-Ding E-value for a risk ratio. For protective rr<1, use 1/rr."""
    rr_high = rr if rr >= 1 else 1.0 / rr
    return rr_high + math.sqrt(rr_high * (rr_high - 1.0))


def main() -> None:
    print("Healthy-user-bias calibration for observational repurposing signals.\n")
    print(f"Benchmark: placebo-adherence mortality OR = {HEALTHY_ADHERER_OR} (Simpson 2006), so an")
    print(
        f"a healthy-adherer confounder has strength ~{BENCHMARK_RR:.2f} on the risk-ratio scale.\n"
    )
    print(f"  {'observed HR':>12}{'E-value':>10}{'vs benchmark':>16}")
    for hr in OBSERVED_HRS:
        e = evalue(hr)
        verdict = "explained away" if e <= BENCHMARK_RR else "SURVIVES"
        print(f"  {hr:>12.2f}{e:>10.2f}{verdict:>16}")

    print("\nReading (repurposing verdict):")
    print(
        f"- A confounder as strong as the healthy-adherer benchmark (~{BENCHMARK_RR:.2f}) can fully"
    )
    print("  explain any signal whose E-value is at or below it - with NO true drug effect.")
    # find the HR where the E-value crosses the benchmark
    crossing = None
    for hr in [round(x, 3) for x in [0.9 - 0.001 * i for i in range(401)]]:
        if evalue(hr) > BENCHMARK_RR:
            crossing = hr
            break
    print(
        f"- The crossing is near HR ~ {crossing:.2f}: protective HRs weaker than this (closer to 1)"
    )
    print(
        "  are within reach of healthy-adherer bias alone; only HRs below it clear the benchmark."
    )
    print("- A claims-data '40-70% lower risk' headline (HR ~0.3-0.6) may clear the benchmark,")
    print(
        "  but such headlines usually ATTENUATE to HR ~0.8-0.9 under active-comparator / new-user"
    )
    print("  designs - squarely in the explain-away zone. Shrink the headline accordingly.")
    print("- A cis-pQTL / drug-target MR is immune to this bias, so the GAP between")
    print("  a claims HR and an MR estimate reads the healthy-user bias size - run the MR first")
    print("  before believing a repurposing signal anchored only in observational data.")
    print("Standard E-value sensitivity analysis; assumed inputs, not fit to data.")


if __name__ == "__main__":
    main()
