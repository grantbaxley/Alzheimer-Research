"""Before the animal reversal experiment: is a cheap FN1 Mendelian-randomization triage decisive?
(night of 2026-12-06, causal-chain lens, "testable prediction within 12 months" constraint; revisit
of fn1-staged-reversal-test.)

The decisive-but-slow experiment for the FN1/blood-brain-barrier idea is to lower fibronectin after
established pathology in APOE4 mice and measure clearance - a wet-lab study we cannot run. The
causal-chain question underneath it ("is fibronectin a CAUSE of AD risk or a reactive MARKER?") has
a much cheaper, 12-month, open-data answer: two-sample cis-pQTL Mendelian randomization of plasma
fibronectin against the open AD GWAS. The instrument already exists (deCODE/Ferkingstad 2021,
PMID 34857953; UKB-PPP/Sun 2023) and was built by the Nature Aging 2026 team - but pointed only at
vascular outcomes (white-matter hyperintensities, microbleeds, stroke), never at AD. Germline
instruments are immune to the reverse causation that wrecks fibronectin-AD biomarker correlations.

But a null MR is only informative if it was powered. This script asks: what causal effect (odds
ratio per SD of genetically-predicted fibronectin) could such an MR detect at 80% power, across
instrument strengths (variance in fibronectin explained by the cis-pQTL) and AD-GWAS sizes? And is
the rare protective variant rs140926439 (MAF ~0.005) usable as a standalone instrument?

Two-sample-MR power approximation (Burgess 2014): with a per-allele / instrument model, the MR test
behaves like a test on an effective sample N_eff * R2, so the detectable log-odds per SD at power
1-beta is b_min = (z_{1-alpha/2} + z_{1-beta}) / sqrt(N_eff * R2), with N_eff the effective number
of individuals in the binary outcome GWAS, N_eff = 4 / (1/n_case + 1/n_ctrl). Small-effect / linear
approximation; a structural power illustration, not a claim about any drug or person, and it uses
only public summary-statistic sizes. Not medical advice.
"""

from __future__ import annotations

import math

Z_A = 1.959963985  # two-sided alpha 0.05
Z_B = 0.841621234  # power 0.80

# Open AD GWAS outcome sizes (approx, public): (label, n_case, n_ctrl)
AD_GWAS = [
    ("Bellenguez 2022 (incl. proxy)", 111326, 677663),
    ("clinical-only subset (approx)", 39106, 46828),
    ("small clinical GWAS (approx)", 21982, 41944),
]
R2_INSTRUMENT = (0.01, 0.03, 0.10, 0.20)  # fibronectin variance explained by the cis-pQTL


def n_eff(n_case, n_ctrl):
    return 4.0 / (1.0 / n_case + 1.0 / n_ctrl)


def detectable_or_per_sd(n_case, n_ctrl, r2):
    b_min = (Z_A + Z_B) / math.sqrt(n_eff(n_case, n_ctrl) * r2)
    return math.exp(b_min)


def rare_variant_max_r2(maf, per_allele_sd):
    """R2 a single variant can explain for a standardized exposure, given MAF and per-allele SD."""
    return 2.0 * maf * (1 - maf) * per_allele_sd**2


def main() -> None:
    print("Smallest causal effect (odds ratio per SD of genetically-predicted fibronectin) an")
    print("open-data cis-pQTL MR could detect at 80% power. Closer to 1.00 = more decisive null.\n")
    hdr = "".join(f"{('R2=' + format(r, '.2f')):>11}" for r in R2_INSTRUMENT)
    print(f"  {'AD GWAS outcome':<34}" + hdr)
    for label, nca, nco in AD_GWAS:
        cells = "".join(f"{detectable_or_per_sd(nca, nco, r):>11.3f}" for r in R2_INSTRUMENT)
        print(f"  {label:<34}{cells}")
    ne = n_eff(*(AD_GWAS[0][1:]))
    print(f"\n  (Bellenguez effective N ~ {ne:,.0f}.)")

    print("\nThe rare protective variant rs140926439 (MAF ~0.005) as a STANDALONE instrument:")
    print(f"  {'per-allele effect on fibronectin':<40}{'max R2':>10}")
    for pa in (0.3, 0.6, 1.0):
        r2 = rare_variant_max_r2(0.005, pa)
        print(f"  {format(pa, '.1f') + ' SD/allele (unmeasured in humans)':<40}{r2:>10.4f}")

    print("\nReading. Against the full open AD GWAS, even a weak instrument (R2=1%) detects an")
    print("  odds ratio ~1.05 per SD, and a strong cis-pQTL (R2=10-20%) detects ~1.01-1.02. So a")
    print("  null MR would NOT be an underpowered shrug - it would bound the causal effect of")
    print("  fibronectin on AD to near zero and should deprioritise the whole FN1 reversal")
    print("  programme; a clear non-null, with colocalization, would justify the slow animal test.")
    print("  The rare variant alone cannot carry this: at MAF 0.005 it explains at most ~1% of")
    print("  fibronectin variance even under an implausibly large 1-SD/allele effect (and its real")
    print("  effect on fibronectin has never been measured), so it is a corroborating instrument,")
    print("  not the primary one - use the common cis-pQTL and triangulate, since the coding")
    print("  change may tag different biology than the pQTL. Caveat: this powers the CAUSAL")
    print("  test, not BBB-specificity, which needs multivariable MR on vascular traits.")
    print("  Approximate two-sample-MR power; public GWAS sizes only.")


if __name__ == "__main__":
    main()
