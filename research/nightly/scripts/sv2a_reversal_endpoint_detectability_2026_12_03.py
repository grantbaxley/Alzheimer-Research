"""Can an SV2A-PET "reversal" endpoint actually detect a synapse-density rise in people?
(night of 2026-12-03, frontier-scan lens, "brain as an ecosystem" constraint; revisit of
restore-before-the-floor).

The idea `restore-before-the-floor` wants to enrol people whose synaptic substrate is still
intact and read out a plastic compartment that can move UPWARD under treatment - proposed primary
readout: synaptic-density PET (SV2A: [11C]UCB-J or [18F]SynVesT-1). The literature scan this night
found the premise is unproven: the ONLY clean within-person rise in the SV2A signal ever reported
is ~+3-6% after ~28 h of sleep deprivation (Elmenhorst 2026, PMID 42335020); every therapeutic
attempt (CT1812/SPARC pilot, escitalopram, psilocybin, anti-amyloid antibodies) showed no
within-person rise. The scan also found that formal minimal-detectable-change (MDC) thresholds for
these tracers are essentially unpublished - a gap this script fills with a plain measurement-error
calculation, so the idea's reversal endpoint can be judged on numbers.

Two questions:
  (1) INDIVIDUAL readout. How large must one person's SV2A change be to exceed measurement noise
      (the smallest detectable change, MDC95 = 1.96 * s_d, where s_d is the SD of the test-retest
      percent difference)? Compared against the only rise ever seen (sleep deprivation, +3-6%).
  (2) GROUP-MEAN readout. How many people per arm does a two-arm trial need to detect a true mean
      reversal of a given size at 80% power?  n/arm = 2 * (z_a + z_b)^2 * s_long^2 / delta^2.

Test-retest inputs are taken from the imaging literature. Where a study reports mean +/- SD of the
signed percent difference (Khattar 2026 DVR; Elmenhorst), that SD is s_d directly. Where a study
reports absolute test-retest variability aTRV (mean of |percent difference|, Finnema 2018), s_d is
recovered as s_d = aTRV * sqrt(pi/2) ~ 1.25 * aTRV (the mean-absolute-to-SD factor for a
zero-centred normal). A structural measurement-error calculation, not a claim about any drug or
person; it says what the endpoint can and cannot see. Not medical advice.
"""

from __future__ import annotations

import math

Z_A = 1.959963985  # two-sided alpha = 0.05
Z_B = 0.841621234  # power = 0.80
ATRV_TO_SD = math.sqrt(math.pi / 2)  # mean|Delta| -> SD of a zero-centred normal difference

# (label, same-day s_d %, longitudinal s_d %, provenance)
CONFIGS = [
    # label, same-day s_d %, longitudinal s_d %, provenance
    (
        "V_T single region, typical",
        0.044 * ATRV_TO_SD * 100,
        8.5,
        "Finnema 2018; Tuncel 2021 longit.",
    ),
    ("V_T small/variable region", 0.090 * ATRV_TO_SD * 100, 11.0, "Finnema worst region aTRV ~9%"),
    ("DVR, white-matter reference", 5.7, 7.0, "Khattar 2026 (SD of signed diff)"),
]

OBSERVED_RISE = (3.0, 6.0)  # the only within-person SV2A rise ever reported (sleep deprivation)
GROUP_DELTAS = (3.0, 5.0, 8.0)  # candidate true mean reversal sizes, %


def mdc95(s_d_pct: float) -> float:
    """Smallest within-person change (percent) that exceeds test-retest noise at 95%."""
    return Z_A * s_d_pct


def n_per_arm(delta_pct: float, s_long_pct: float) -> float:
    return 2.0 * (Z_A + Z_B) ** 2 * s_long_pct**2 / delta_pct**2


def main() -> None:
    print("SV2A-PET as a reversal endpoint: what it can and cannot detect.\n")
    print("(1) INDIVIDUAL readout - smallest real within-person change vs measurement noise.")
    print(f"  {'measurement':<30}{'same-day s_d':>14}{'MDC95 (one person)':>22}")
    for label, sd_same, _sd_long, _prov in CONFIGS:
        print(f"  {label:<30}{sd_same:>12.1f}%{mdc95(sd_same):>20.1f}%")
    lo, hi = OBSERVED_RISE
    print(
        f"\n  The only within-person SV2A RISE ever reported is +{lo:.0f} to +{hi:.0f}% "
        "(sleep deprivation,"
    )
    print("  Elmenhorst 2026); every therapy tried showed ~0. So an individual's reversal would")
    print("  have to clear an ~11-22% noise floor - 2-5x larger than anything ever observed.\n")

    print("(2) GROUP-MEAN readout - people/arm (two-arm, 80% power) to detect a true mean rise.")
    hdr = "measurement (longitudinal s_d)"
    print(f"  {hdr:<34}" + "".join(f"{('+' + str(int(d)) + '%'):>12}" for d in GROUP_DELTAS))
    for label, _sd_same, sd_long, _prov in CONFIGS:
        cells = "".join(f"{math.ceil(n_per_arm(d, sd_long)):>12d}" for d in GROUP_DELTAS)
        print(f"  {label + ' (' + format(sd_long, '.1f') + '%)':<34}{cells}")

    print("\nReading. On a GROUP mean, a sleep-deprivation-sized reversal (+5%) is detectable with")
    print("  only a few dozen per arm - the endpoint is not hopeless if powered on the cohort mean")
    print("  and read with the more precise DVR/white-matter metric. But the idea's intent is an")
    print("  INDIVIDUAL, substrate-gated reversal readout, and there the MDC is ~11-22%: no person")
    print("  has ever shown an SV2A rise near that, and no drug has moved the signal up at all. So")
    print("  the gate logic survives, but SV2A-PET-up cannot be the primary reversal endpoint yet;")
    print("  it belongs as an exploratory group-mean readout, paired with a fluid 'toward-normal'")
    print("  marker (CSF neurogranin fell under gantenerumab in DIAN-TU - the only treatment-")
    print("  responsive synaptic marker shown to move toward normal). Structural error model;")
    print("  assumes normal, independent test-retest noise and no systematic drift.")


if __name__ == "__main__":
    main()
