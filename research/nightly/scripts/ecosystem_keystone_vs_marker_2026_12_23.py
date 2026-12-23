"""Brain-as-ecosystem: abundance ranks passengers like the keystone; only perturbation ranks cause.

Cross-domain night (2026-12-23), constraint "treat the brain as an ecosystem - which change is
a CAUSE and which a downstream MARKER - and recall that two-state cell labels (A1/A2, M1/M2) are
deprecated for continua". Borrowing ecology's keystone-vs-passenger distinction: a keystone's
removal collapses the community, a passenger's does nothing, yet both can be abundant and correlate.

Toy ecosystem: a keystone reactive state K causally drives the outcome Y AND drives several
passenger states P1..Pm (Pi = a*K + noise). Every passenger correlates with Y (through K) but has
ZERO causal effect on Y. The model shows: (1) ranking nodes by observational association with Y
promotes passengers nearly as high as the keystone, so correlation cannot tell cause from marker;
(2) only a perturbation (knock a node down independently of K) reveals the keystone as the sole
causal lever; (3) collapsing
the keystone's CONTINUOUS state to a binary A1/A2-style label attenuates its signal below some
passengers', so a two-state label can make the real cause look like a weaker marker.

Synthetic causal-inference demonstration; it says nothing about which AD cell state is actually the
keystone, and is not medical advice.
"""

import numpy as np

RNG = np.random.default_rng(20261223)
N = 40000
B_K = 0.60  # causal effect of the keystone state K on the outcome Y
PASSENGERS = {"P1_astro_cont": 0.85, "P2_microglia": 0.90, "P3_complement": 0.70}  # loadings on K
NOISE = 0.55


def main():
    k = RNG.normal(0.0, 1.0, N)  # keystone reactive-state axis (a continuum)
    y = B_K * k + RNG.normal(0.0, NOISE, N)  # outcome driven only by the keystone
    nodes = {"K_keystone (continuum)": (k, B_K)}
    for name, a in PASSENGERS.items():
        nodes[name] = (a * k + RNG.normal(0.0, NOISE, N), 0.0)  # passenger: driven by K, not causal
    k_bin = (k > np.median(k)).astype(float)  # binary A1/A2-style label of the keystone

    print("Brain-as-ecosystem: cause vs downstream marker")
    print("=" * 70)
    print(f"{'node':<26}{'observational r with Y':>24}{'causal effect':>16}")
    print("-" * 70)
    for name, (vals, causal) in nodes.items():
        r = float(np.corrcoef(vals, y)[0, 1])
        print(f"{name:<26}{r:>24.2f}{causal:>16.2f}")
    r_bin = float(np.corrcoef(k_bin, y)[0, 1])
    print(f"{'K_keystone (BINARY label)':<26}{r_bin:>24.2f}{'(diluted)':>16}")
    print("-" * 70)
    print("Reading:")
    print("- Observational association ranks the passenger states nearly as high as the keystone")
    print("  (all are driven by K), so abundance/correlation cannot separate cause from marker.")
    print("- Only a PERTURBATION (knock a node down independently of K) shows the causal column:")
    print("  the keystone moves Y, every passenger moves it 0. Rank by intervention, not count.")
    print(f"- A binary A1/A2-style label of the keystone continuum drops its r to {r_bin:.2f},")
    print("  below some passengers' continuous r - so a two-state label can make the real cause")
    print("  look like a weaker marker. Keep the continuum; test the axis, not the label.")
    print("- Caveat: a linear synthetic DAG; it shows the identifiability point, not which AD")
    print("  reactive state is the keystone - that needs a real perturbation (genetics/knockdown).")


if __name__ == "__main__":
    main()
