"""Within-person coupling cannot tell a steerable target from a shared-decline marker.

Cross-domain night (2026-12-20), constraint "assume the amyloid hypothesis is wrong". Advances the
revisit ptau217-athome-slope-coupling: a within-person test of whether a change in plasma p-tau217
tracks a change in an at-home cognition slope is proposed as a cheap necessary-condition screen for
a "steerable target". This toy asks what a POSITIVE coupling would, and would not, prove.

Two worlds, each with a latent per-person decline driver U (the true, maybe non-amyloid, process):
  STEERABLE : M = a*U + noise;  C = b*M + noise      (cognition is downstream of the marker M)
  MARKER    : M = a*U + noise;  C = c*U + noise      (M and C both downstream of U; M is not causal)
Within-person first differences dM, dC are correlated in BOTH worlds (they share U's increments), so
an observational at-home coupling test passes in both. Only a PERTURBATION of M independent of U,
an actual intervention lowering the marker, separates them: STEERABLE moves C, MARKER does not.

Under "amyloid is wrong", p-tau217 may be the MARKER world (a downstream readout of a non-amyloid
driver), so a positive within-person correlation would mislead anyone into treating it as steerable.
A synthetic identifiability demonstration, not a claim about AD biology; not medical advice.
"""

import numpy as np

RNG = np.random.default_rng(20261220)
N = 6000  # people
V = 6  # at-home visits
A, B, C_ = 1.0, 0.6, 0.6  # marker loading, steerable cognition-on-marker, shared cognition-on-U
NM, NC = 0.05, 0.05  # measurement noise SD for marker and cognition


def series(world):
    """Return per-visit marker M and cognition C arrays (N x V) for the given world."""
    slope = RNG.normal(0.15, 0.10, (N, 1))  # per-person decline slope of the latent driver U
    u = slope * np.arange(V)[None, :]
    m = A * u + RNG.normal(0.0, NM, (N, V))
    if world == "steerable":
        c = B * (A * u) + RNG.normal(0.0, NC, (N, V))  # cognition tracks the marker's signal
    else:  # marker-only (shared upstream driver)
        c = C_ * u + RNG.normal(0.0, NC, (N, V))
    return m, c


def within_person_corr(m, c):
    """Pooled correlation of within-person first differences dM vs dC."""
    dm = np.diff(m, axis=1).ravel()
    dc = np.diff(c, axis=1).ravel()
    return float(np.corrcoef(dm, dc)[0, 1])


def perturbation_response(world, delta=1.0):
    """Change in cognition when an intervention lowers the marker by `delta`, independent of U."""
    if world == "steerable":
        return -B * delta  # C = B*M, so dC = B*dM
    return 0.0  # C = C_*U; M absent from C's equation -> no response


def main():
    print("Within-person coupling vs shared decline (p-tau217 as a steerable target?)")
    print("=" * 74)
    for world in ("steerable", "marker"):
        m, c = series(world)
        r = within_person_corr(m, c)
        resp = perturbation_response(world)
        print(
            f"  {world:<10s}: within-person corr(dM, dC) = {r:+.2f}   "
            f"cognition response to lowering M by 1 = {resp:+.2f}"
        )
    print("-" * 74)
    print("Reading:")
    print("- Both worlds show a similar POSITIVE within-person coupling, so a passing at-home")
    print("  coupling test does NOT distinguish a steerable target from a mere downstream marker.")
    print("- Only a perturbation of the marker independent of the driver (an intervention arm)")
    print("  separates them: cognition moves under 'steerable', not under 'marker'.")
    print("- So the within-person coupling test is a sound NECESSARY-condition KILL (a decoupling")
    print("  rules the marker out) but never a sufficient one. Under 'amyloid is wrong', p-tau217")
    print("  may be the marker world, and a positive coupling would be a trap.")
    print("- Caveat: a synthetic identifiability point; real at-home noise and nonlinearity only")
    print("  make the two worlds harder to tell apart, never easier.")


if __name__ == "__main__":
    main()
