"""A surrogate gate is destroyed by BYPASSABILITY, not by weak correlation with disease.

Inversion night (2026-12-28), constraint "start from sleep".

The catalogue holds a trial-design idea - use a surrogate (myelin imaging) as a GO/NO-GO GATE
rather than an endpoint, so target engagement is proven before paying for a cognitive sub-study.
Tonight asks what makes such a gate worth having, starting from sleep - the surrogate this project
has already parked as a lever.

The usual way to judge a surrogate is how well it correlates with disease. That is the wrong test
for a gate. What matters is whether an intervention can move the surrogate WITHOUT moving the
disease. Call that bypassability. Sleep metrics are extremely bypassable - any sedative reshapes
sleep EEG while touching nothing causal. Myelin imaging is less so, but not immune.

Setup. A pool of candidate interventions, each of one of three kinds:
  - genuine  : moves the disease D, and so moves the surrogate S through the disease path
(strength b)
  - bypass   : moves S directly (strength g) while leaving D untouched
  - inert    : moves neither
A gate passes an intervention when its surrogate change exceeds a threshold. The question is the
gate's positive predictive value - of those that PASS, what share actually move the disease.

PPV is governed by the mix of genuine versus bypass candidates and by how strongly the surrogate
reports disease relative to the direct path. A surrogate can correlate beautifully with disease
across people and still make a worthless gate, because a gate is evaluated on interventions, not
on people.

Synthetic decision-analysis. Illustrative pools, not estimates of any real programme. Not advice.
"""

import numpy as np

RNG = np.random.default_rng(20261228)
N = 200_000
B_GRID = (0.3, 0.6, 1.0)  # how strongly a disease change shows up in the surrogate
BYPASS_FRAC = (0.0, 0.1, 0.3, 0.6)  # share of candidates that move S without moving D
P_GENUINE = 0.15  # share that genuinely move D (the rest are inert or bypass)
G_DIRECT = 1.0  # how hard a bypass candidate moves S
NOISE = 0.35
GATE = 0.5  # surrogate change required to pass


def ppv(b, bypass_frac):
    """Positive predictive value of the surrogate gate over a candidate pool."""
    u = RNG.random(N)
    genuine = u < P_GENUINE
    bypass = (u >= P_GENUINE) & (u < P_GENUINE + bypass_frac)
    d_change = np.where(genuine, 1.0, 0.0)  # true disease movement
    s_change = b * d_change + np.where(bypass, G_DIRECT, 0.0)
    s_obs = s_change + RNG.normal(0.0, NOISE, N)
    passed = s_obs > GATE
    if passed.sum() == 0:
        return float("nan"), 0.0
    return float(genuine[passed].mean()), float(passed.mean())


def main():
    print("Surrogate gate - does passing it mean the disease moved?")
    print(f"Candidate pool: {P_GENUINE:.0%} genuinely move disease; rest inert or bypass")
    print("=" * 74)
    print(f"{'bypass share':>13} | " + " | ".join(f"b={b:<4.1f}" for b in B_GRID))
    print("-" * 74)
    for bf in BYPASS_FRAC:
        cells = []
        for b in B_GRID:
            v, _ = ppv(b, bf)
            cells.append(f"{v:>6.0%}")
        print(f"{bf:>13.0%} | " + " | ".join(f"{c:<6}" for c in cells))
    print("-" * 74)
    print("Reading:")
    print("- With no bypass route, the gate works well and gets better as the surrogate reports")
    print("  disease more strongly. This is the case the gate design was written for.")
    print("- Bypassability destroys it fast. Once a meaningful share of candidates can move the")
    print("  surrogate directly, most gate-passers are bypass candidates, and the gate selects")
    print("  FOR the interventions it was meant to screen out.")
    print(
        f"- It can go BELOW the {P_GENUINE:.0%} base rate - at 30% bypass with weak reporting the"
    )
    print("  gate scores 12%, so gating is worse than not gating. A weak gate is not merely")
    print("  uninformative; it actively prefers the wrong candidates.")
    print("- Raising b does NOT rescue a bypassable surrogate. Making the surrogate a better")
    print("  reporter of disease helps only when the direct path is closed; otherwise both signal")
    print("  and bypass get through together.")
    print("- Starting from sleep, this is the whole problem. Sleep metrics are about as bypassable")
    print("  as a surrogate gets - any sedative reshapes sleep architecture without touching the")
    print("  disease - so a sleep-gated trial would pass hypnotics and learn nothing. That is a")
    print("  property of the surrogate's manipulability, not of how well sleep correlates with")
    print("  pathology across people, which is the statistic usually quoted in its favour.")
    print("- Practical consequence for the gate design - score a candidate surrogate on")
    print("  BYPASSABILITY before adopting it, by asking what cheap intervention would move it")
    print("  without plausibly touching the disease. If such an intervention is easy to name, the")
    print("  gate is weak however good the cross-sectional correlation looks.")
    print("- Caveat - a three-kind pool with fixed shares, one threshold and additive noise. Real")
    print("  pools are untidy, bypass is a matter of degree not a category, and the shares are")
    print("  exactly what nobody knows in advance. This bounds the failure mode; it does not")
    print("  estimate any real gate value.")


if __name__ == "__main__":
    main()
