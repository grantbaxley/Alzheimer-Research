"""A two-arm titration trial cannot find an interior optimum - how many arms would?

Trial-design night (2026-12-30), constraint "combine two ideas already in the
catalogue into one".

Tonight merges two near-duplicate catalogue ideas - setting the anti-amyloid DOSE from
a vascular-integrity readout, and setting the escalation SLOPE from baseline microbleed
burden - into one idea about reserve-indexed EXPOSURE. This model asks a design question
that the merged idea raises and neither parent asked.

Modified titration of donanemab reduced ARIA risk while maintaining amyloid reduction,
which establishes that escalation rate and benefit are separable. But that trial compared
two schedules. If efficacy rises with escalation rate and saturates, while ARIA harm rises
super-linearly with rate, then net benefit over rate is an inverted U with an INTERIOR
optimum - and a two-arm comparison samples two points on that curve, so it can establish
that one beats the other while missing most of the available benefit.

    efficacy(r) = 1 - exp(-K * r)      saturating
    harm(r)     = r ** B               super-linear, B > 1
    net(r)      = efficacy(r) - h * harm(r)

h is the harm equivalent carried over from the previous night - how many
treatment-benefits one ARIA event costs. The output reports where the optimum sits and
what fraction of it a trial with n evenly spaced arms captures.

Synthetic design-analysis over illustrative curve shapes. The shapes are assumptions, not
measurements; the point is the sampling consequence, not the location of any real optimum.
Not medical advice.
"""

import numpy as np

K = 3.0  # how fast efficacy saturates with escalation rate
B = 2.5  # super-linearity of ARIA harm in escalation rate
H_GRID = (0.3, 0.6, 1.0)  # harm equivalent
ARM_GRID = (2, 3, 4, 6, 11)
GRID = np.linspace(0.0, 1.0, 1001)


def net(r, h):
    return (1.0 - np.exp(-K * r)) - h * (r**B)


def main():
    print("Titration rate - interior optimum and what a few arms capture")
    print("efficacy saturates with rate; ARIA harm is super-linear in rate")
    print("=" * 70)
    print(f"{'harm h':>7} | {'best rate':>10} | {'best net':>9}")
    print("-" * 70)
    best = {}
    for h in H_GRID:
        v = net(GRID, h)
        i = int(np.argmax(v))
        best[h] = (GRID[i], v[i])
        print(f"{h:>7.1f} | {GRID[i]:>10.2f} | {v[i]:>9.3f}")
    print("-" * 70)
    print("Fraction of the best achievable net benefit captured, by number of arms:")
    print(f"{'arms':>5} | " + " | ".join(f"h={h:<4.1f}" for h in H_GRID))
    print("-" * 70)
    for n in ARM_GRID:
        rates = np.linspace(0.0, 1.0, n)
        cells = []
        for h in H_GRID:
            got = max(net(r, h) for r in rates)
            cells.append(f"{max(got, 0.0) / best[h][1]:>6.0%}")
        print(f"{n:>5} | " + " | ".join(cells))
    print("-" * 70)
    print("Reading:")
    print("- The optimum is interior at every harm value tried, so there is a best")
    print("  escalation rate that is neither the fastest nor the gentlest schedule.")
    print("- Two arms spanning the full range capture a poor share - 86%, 52% and at")
    print("  the highest harm value ZERO, because both endpoints are then net-negative")
    print("  and the entire benefit lies strictly between them. Three arms recover")
    print("  96-100%; past four the returns are negligible.")
    print("- So a trial showing a gentler schedule beats a standard one is evidence")
    print("  that the curve slopes, NOT that the gentler schedule is optimal. Those")
    print("  are different claims and the two-arm design cannot separate them.")
    print("- Consequence for the merged idea - indexing exposure to vascular reserve")
    print("  is a claim that the optimal rate DIFFERS BY PATIENT, which needs the")
    print("  rate sampled at several levels within reserve strata. A two-arm trial")
    print("  per stratum cannot detect a shifted optimum, only a shifted ranking.")
    print("- Caveat - the curve shapes are assumed, not measured, and the saturation")
    print("  and super-linearity parameters do the work. If harm is roughly linear in")
    print("  rate the optimum moves to an endpoint and two arms suffice. The honest")
    print("  claim is conditional - IF harm accelerates faster than efficacy saturates,")
    print("  a two-arm design is underpowered in a way more participants cannot fix.")


if __name__ == "__main__":
    main()
