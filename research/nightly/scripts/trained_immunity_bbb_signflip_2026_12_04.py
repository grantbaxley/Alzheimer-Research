"""When does peripheral immune training flip from protective to harmful for amyloid?
(night of 2026-12-04, modeling lens, "start from blood vessels and the BBB" constraint; revisit of
trained-immunity-net-sign.)

The revisit asks for the net SIGN of peripheral innate-immune training on amyloid pathology. The
literature gives no single sign: a single LPS hit worsens amyloid (Wendeln 2018, 10.1038/s41586-
0023-4) and ASC specks from activated microglia cross-seed amyloid (Venegas 2017, 10.1038/
nature25158), yet BCG/beta-glucan training and repeated-dose tolerance are protective, and the
human vaccine epidemiology trends protective. So the honest modeling question is not "what is the
sign" but "what ratio of effects, and in what vascular regime, decides it".

Start from the blood vessels. Peripheral immune training reaches amyloid by (at least) two routes
with OPPOSITE signs:
  (protective) it raises perivascular / blood-brain-barrier CLEARANCE of soluble amyloid
               (monocyte-assisted efflux, LRP1, glymphatic/perivascular drainage): k_bbb up.
  (harmful)    it raises SEEDING / aggregation of amyloid (ASC-speck cross-seeding, chronic
               neuroinflammation): k_agg up.
A minimal two-compartment kinetic model (soluble m, aggregate a) is integrated to a fixed horizon;
training level x in [0,1] multiplies k_bbb by (1 + G_CLEAR*x) and k_agg by (1 + G_SEED*x). The
read-out is aggregate (plaque) load. Net sign of training = sign of load(x) - load(0).

Two questions with numbers:
  (1) For a grid of (clearance gain, seeding gain), is training protective or harmful, and where is
      the break-even ridge?
  (2) Does the break-even move with the VASCULAR REGIME - i.e. with how rate-limiting BBB clearance
      already is (baseline k_bbb)? Prediction: boosting clearance only helps when clearance is the
      bottleneck; where BBB efflux is already adequate, the harmful seeding route wins.

A structural model with assumed rate constants, not a claim about any drug, vaccine or person. It
says what would have to be measured (the clearance/seeding gain ratio AND the baseline efflux rate)
before "boosting immunity helps clearance" can be assumed net-protective. Not medical advice.
"""

from __future__ import annotations

from scipy.integrate import solve_ivp

P0, K_BBB0, K_MICRO, K_AGG, K_PLAQUE, SEED = 1.0, 0.5, 0.3, 0.6, 0.03, 0.02
YEARS = 20.0


def plaque_load(x, g_clear, g_seed, k_bbb0=K_BBB0, additive=False):
    # g_clear is a proportional gain (multiplicative) or a fixed absolute capacity add (additive)
    k_bbb = k_bbb0 + g_clear * x if additive else k_bbb0 * (1 + g_clear * x)
    k_agg = K_AGG * (1 + g_seed * x)

    def rhs(_t, y):
        m, a = y
        conv = k_agg * m * (a + SEED)
        return [P0 - (k_bbb + K_MICRO) * m - conv, conv - K_PLAQUE * a]

    y0 = [P0 / (K_BBB0 + K_MICRO), 0.0]
    sol = solve_ivp(rhs, (0, YEARS), y0, method="LSODA", rtol=1e-8, atol=1e-10)
    return float(max(sol.y[1, -1], 0.0))


def net_effect(g_clear, g_seed, k_bbb0=K_BBB0, x=1.0, additive=False):
    """Percent change in plaque load at full training vs none (negative = protective)."""
    base = plaque_load(0.0, g_clear, g_seed, k_bbb0, additive)
    trained = plaque_load(x, g_clear, g_seed, k_bbb0, additive)
    return 100.0 * (trained - base) / base


def breakeven_seed_gain(g_clear, k_bbb0=K_BBB0, additive=False):
    """Seeding gain at which training is net-neutral, for a given clearance gain (bisection)."""
    lo, hi = 0.0, 20.0
    if net_effect(g_clear, hi, k_bbb0, additive=additive) < 0:
        return None  # clearance wins even at huge seeding gain
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        protective = net_effect(g_clear, mid, k_bbb0, additive=additive) < 0
        (lo, hi) = (mid, hi) if protective else (lo, mid)
    return 0.5 * (lo + hi)


def main() -> None:
    print("Net effect of full immune training on 20-yr plaque load (negative = protective).")
    print("Rows: clearance gain G_CLEAR (protective). Cols: seeding gain G_SEED (harmful).\n")
    seeds = (0.0, 0.5, 1.0, 2.0)
    print(f"  {'G_CLEAR (row)':<18}" + "".join(f"{g:>10.1f}" for g in seeds))
    for gc in (0.5, 1.0, 2.0, 4.0):
        cells = "".join(f"{net_effect(gc, gs):>+9.0f}%" for gs in seeds)
        print(f"  {gc:<18.1f}{cells}")

    print("\nBreak-even seeding gain (G_SEED at which training is net-neutral) by vascular regime,")
    print("  i.e. by baseline BBB efflux k_bbb (lower = clearance more rate-limiting), under the")
    print("  two ways training could raise clearance. A clearance 'gain' of 1.0 is used for both")
    print("  (multiplicative: double k_bbb; additive: add 0.5 absolute, = doubling at the balanced")
    print("  k_bbb0=0.5). Higher break-even = more tolerant of seeding = more robustly protective.")
    print(f"  {'baseline k_bbb':<16}{'regime':<26}{'multiplicative':>15}{'additive':>12}")
    regimes = ((0.15, "clearance rate-limiting"), (0.5, "balanced"), (2.0, "efflux adequate"))
    for kb, regime in regimes:
        bm = breakeven_seed_gain(1.0, kb, additive=False)
        ba = breakeven_seed_gain(0.5, kb, additive=True)
        fm = "always wins" if bm is None else f"{bm:.2f}"
        fa = "always wins" if ba is None else f"{ba:.2f}"
        print(f"  {kb:<16.2f}{regime:<26}{fm:>15}{fa:>12}")

    print("\nReading. The net sign is not a constant. Two things decide it, and the numbers warn")
    print("  against the easy optimism that 'immune training boosts clearance, so it helps'.")
    print("  (1) Training is protective only when the clearance gain exceeds the seeding gain by a")
    print("  MARGIN: in the balanced regime, equal gains (G_CLEAR=G_SEED=1) still leave plaque")
    print("  ~11% HIGHER, because the seeding route is autocatalytic (feeds on existing aggregate)")
    print("  while clearance is linear. The harmful route punches above its weight.")
    print("  (2) The break-even moves the OPPOSITE way to the naive 'clearance is rate-limiting so")
    print("  boosting helps most' story. Because training acts multiplicatively on efflux,")
    print("  doubling a WEAK baseline efflux adds little in absolute terms, so a low-efflux brain")
    print("  flips to net-harmful at a small seeding gain (break-even G_SEED ~0.34), while a brain")
    print("  with strong baseline efflux tolerates far more seeding (~0.86). The unsettling")
    print("  implication: the aged, low-efflux brain that most needs help is where a proportional")
    print("  immune-clearance boost helps least and the seeding route wins most easily - matching")
    print("  with Wendeln's single-hit amyloid worsening.")
    print("  SENSITIVITY: (2) hinges on training acting multiplicatively on efflux. If training")
    print("  instead added a FIXED absolute clearance capacity, a low-efflux brain would benefit")
    print("  most and the direction would reverse - so the decisive unmeasured quantity is whether")
    print("  the immune clearance effect scales with, or adds to, baseline efflux. Either way the")
    print("  sign needs the gain RATIO and the baseline efflux rate, not the direction of training")
    print("  alone. Structural model; assumed rate constants.")


if __name__ == "__main__":
    main()
