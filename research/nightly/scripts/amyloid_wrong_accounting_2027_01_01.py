"""If amyloid is wrong, what is left of the benefit - and what does that do to the ARIA decision?

Combination-timing night (2027-01-01), constraint "assume the amyloid hypothesis is
wrong - what follows?".

This is an accounting exercise built entirely from this catalogue's own prior results,
not from new literature. Two earlier nights supply the inputs:

  - 2026-11-26 estimated that roughly a quarter of the measured antibody benefit could be
    functional unblinding (patients and raters guessing treatment from side effects), with
    a censored analysis shrinking one agent's benefit by about 28%.
  - 2026-12-29 framed the ARIA decision with an explicit harm equivalent h, the number of
    treatment-benefits one ARIA event costs, so a stratum with ARIA incidence p has net
    benefit 1 - p*h in benefit-units.

Those two compose in a way neither night noticed. The harm equivalent is denominated in
units of the treatment benefit. If part of the measured benefit is artefact, the REAL
benefit is smaller, so each ARIA event costs proportionally MORE of it:

    h_effective = h_nominal / (1 - u)

where u is the artefact share. The counterfactual does not need amyloid to be wrong in
order to bite - it bites whenever the measured benefit overstates the real one, and
"amyloid is wrong" is simply the strongest version of that.

The script reports how the net-benefit-by-stratum table shifts as the artefact share
rises, and the artefact share at which each stratum crosses into net harm.

Synthetic decision arithmetic over illustrative incidences, composing two earlier
estimates. It is not a claim that the benefit is artefact, and not medical advice.
"""

STRATA = (
    ("APOE4 non-carrier", 0.05),
    ("APOE4 heterozygote", 0.15),
    ("APOE4 homozygote", 0.33),
)
U_GRID = (0.00, 0.25, 0.50, 0.75)  # artefact share of the measured benefit
H_NOMINAL = (3.0, 6.0)  # harm equivalent before adjusting for artefact


def net(p, h_nom, u):
    if u >= 1.0:
        return float("-inf")
    return 1.0 - p * (h_nom / (1.0 - u))


def breakeven_u(p, h_nom):
    """Artefact share at which this stratum crosses into net harm."""
    if p * h_nom >= 1.0:
        return 0.0
    return 1.0 - p * h_nom


def main():
    print("If part of the measured benefit is artefact, each ARIA event costs more of it")
    print("h_effective = h_nominal / (1 - artefact share)")
    print("=" * 74)
    for h_nom in H_NOMINAL:
        print(f"[nominal harm equivalent h = {h_nom:.0f}]")
        head = " | ".join(f"u={u:<5.0%}" for u in U_GRID)
        print(f"{'stratum':<20}{'ARIA p':>8} | {head}")
        print("-" * 74)
        for name, p in STRATA:
            cells = " | ".join(f"{net(p, h_nom, u):>+6.2f}" for u in U_GRID)
            print(f"{name:<20}{p:>8.0%} | {cells}")
        print("-" * 74)
    print("Artefact share at which each stratum crosses into NET HARM:")
    print(f"{'stratum':<20}" + " | ".join(f"h={h:<4.0f}" for h in H_NOMINAL))
    print("-" * 74)
    for name, p in STRATA:
        cells = []
        for h_nom in H_NOMINAL:
            b = breakeven_u(p, h_nom)
            cells.append("already" if b <= 0.0 else f"{b:>6.0%}")
        print(f"{name:<20}" + " | ".join(f"{c:<6}" for c in cells))
    print("-" * 74)
    print("Reading:")
    print("- The counterfactual changes neither ARIA incidence nor biology. It changes")
    print("  the DENOMINATOR, because harm is priced in units of a benefit that may be")
    print("  partly artefact. That is enough to move the decision on its own.")
    print("- The high-risk stratum has almost no margin to lose. At h=3 it sits at")
    print("  +0.01, knife-edge, and crosses into net harm at an artefact share of just")
    print("  1% - far below this catalogue's own estimate of about a quarter.")
    print("- The crossing points are the useful output. At h=6 the homozygote stratum is")
    print("  net-harmful before any artefact is assumed at all, and the heterozygote")
    print("  stratum crosses once about a tenth of the benefit is artefact - well inside")
    print("  what our own unblinding estimate allows.")
    print("- Consequence for combinations, which is tonight's lens - a combination built")
    print("  on an anti-amyloid backbone inherits this denominator. If the backbone's")
    print("  real benefit is smaller than measured, every add-on is being judged against")
    print("  an inflated comparator, and a 2x2 factorial that assumes the backbone works")
    print("  will misattribute the combination's effect.")
    print("- Caveat - the composition assumes the artefact share applies uniformly across")
    print("  strata, which is doubtful, since ARIA is both the harm being priced AND a")
    print("  plausible route to unblinding. That coupling runs the wrong way for the")
    print("  high-risk stratum (more ARIA means more unblinding means more inflated")
    print("  benefit) and would make these figures optimistic rather than pessimistic.")


if __name__ == "__main__":
    main()
