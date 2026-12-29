"""Turning a liability into a stratifier - how much window does an ARIA brake buy?

Repurposing night (2026-12-29), constraint "start from blood vessels and the
blood-brain barrier".

The catalogue holds an idea that intensive blood-pressure control, co-administered
with an anti-amyloid antibody, could act as a BRAKE on ARIA (amyloid-related imaging
abnormalities) without blunting amyloid clearance. Tonight asks the decision question
behind it - if such a brake worked, how much would it widen the treatable population,
and for whom?

The framing avoids fake precision. Rather than inventing utilities, harm is expressed
in units of the treatment's own benefit. Let h be the ARIA harm equivalent - how many
"treatment benefits" one ARIA event costs. Then for a stratum with ARIA incidence p,
net benefit in benefit-units is

    net = 1 - p * h

A stratum is worth treating when net > 0, that is when p < 1/h. A brake cutting ARIA
incidence by a relative factor r moves the threshold to p < 1/(h*(1-r)). The whole
question is which strata that flips.

Strata use published ARIA-E incidence bands by APOE4 genotype, the strongest known
stratifier - non-carriers lowest, homozygotes highest. The point is that a brake is
worth most exactly where risk is highest and almost nothing where it is already low,
so this idea's value depends on whether the high-risk stratum is one you would
otherwise refuse to treat.

Synthetic decision-analysis over illustrative incidences and an explicit value
parameter. It does not estimate anyone's risk and is not medical advice.
"""

STRATA = (
    ("APOE4 non-carrier", 0.05),
    ("APOE4 heterozygote", 0.15),
    ("APOE4 homozygote", 0.33),
)
H_GRID = (1.0, 3.0, 6.0, 10.0)  # ARIA harm equivalent, in units of treatment benefit
R_GRID = (0.0, 0.25, 0.50)  # relative reduction in ARIA incidence from the brake


def net(p, h, r):
    return 1.0 - p * (1.0 - r) * h


def main():
    print("ARIA brake - net benefit by stratum, in units of the treatment benefit")
    print("net = 1 - p*(1-r)*h ; positive means worth treating")
    print("=" * 72)
    for r in R_GRID:
        print(f"[brake cuts ARIA incidence by {r:.0%}]")
        head = " | ".join(f"h={h:<4.0f}" for h in H_GRID)
        print(f"{'stratum':<20}{'ARIA p':>8} | {head}")
        print("-" * 72)
        for name, p in STRATA:
            cells = " | ".join(f"{net(p, h, r):>+6.2f}" for h in H_GRID)
            print(f"{name:<20}{p:>8.0%} | {cells}")
        print("-" * 72)
    print("Break-even ARIA incidence (treat only if p is below this):")
    print(f"{'harm equiv h':>13} | " + " | ".join(f"r={r:<5.0%}" for r in R_GRID))
    print("-" * 72)
    for h in H_GRID:
        cells = []
        for r in R_GRID:
            thr = 1.0 / (h * (1.0 - r)) if h * (1 - r) > 0 else 1.0
            cells.append(f"{min(thr, 1.0):>6.0%}")
        print(f"{h:>13.0f} | " + " | ".join(cells))
    print("-" * 72)
    print("Reading:")
    print("- The brake is worth almost nothing to the low-risk stratum. At 5% ARIA")
    print("  incidence net benefit stays positive at every harm value tried, with or")
    print("  without a brake, so non-carriers were never the constraint.")
    print("- The brake's entire value sits in the high-risk stratum, over a narrow band")
    print("  of harm values. At h=3 the homozygote stratum is already positive (+0.01);")
    print("  at h=6 it is negative (-0.98) and a 50% brake just flips it (+0.01); at")
    print("  h=10 even a 50% brake leaves it negative (-0.65).")
    print("- So the idea's worth turns on a parameter nobody has pinned down - how bad")
    print("  one ARIA event is relative to the treatment benefit. Most ARIA is")
    print("  radiographic and asymptomatic, arguing for a LOW h and so for the brake")
    print("  being largely unnecessary; the serious minority argues for a high h, where")
    print("  a partial brake is too weak to rescue the stratum anyway. The brake")
    print("  matters only in the middle.")
    print("- Practical consequence - before running a brake trial, state h explicitly")
    print("  and defend it. Justifying the trial on safety grounds implicitly assumes a")
    print("  high h, which is also the regime where a partial brake does not flip the")
    print("  decision.")
    print("- Caveat - a one-line decision rule with no dosing, no time dimension, and")
    print("  ARIA treated as one event type rather than a severity distribution.")
    print("  Incidence bands are illustrative published-order values, not an estimate")
    print("  for any agent or population. It also assumes the brake does not blunt")
    print("  efficacy, which is the idea's own open question and would push every")
    print("  number down.")


if __name__ == "__main__":
    main()
