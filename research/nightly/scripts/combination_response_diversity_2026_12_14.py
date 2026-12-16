"""Response diversity vs redundancy: decorrelated failure buys resilience a count cannot see.

Combination-timing night (2026-12-14), constraint "already symptomatic (MCI / mild dementia)".
This is the in-silico prototype the catalogue idea response-diversity-not-redundancy asked for.

Setup: a cognitive function is served by N parallel circuits; the function is preserved if at least
k of them survive (a quorum). Each circuit has the SAME marginal probability L of failing at a given
tau load (matched marginal vulnerability), but the circuits' failures are correlated with pairwise
correlation rho (an equicorrelation / single-common-factor model). Redundancy (N) and marginal
vulnerability (L) are held fixed; only the CORRELATION of failure changes.

The ecological insurance hypothesis (Yachi & Loreau 1999) predicts, and this shows, that at matched
N and L a function with DECORRELATED circuit failure (low rho) is preserved far more often than one
with CORRELATED failure (high rho) - and a redundancy-only metric (the circuit count N) is identical
across them, so it cannot see the difference. The combination-timing implication: a therapy that
DECORRELATES circuit vulnerability can buy more resilience than one that adds a vulnerable circuit.

Synthetic model of an abstract reliability property; it says nothing about Alzheimer's biology, and
is not medical advice. Parameters are illustrative.
"""

import numpy as np
from scipy import stats

RNG = np.random.default_rng(20261214)
N_FUNCTIONS = 200000


def function_survival(n_circuits, k_quorum, marginal_fail, rho, n_functions=N_FUNCTIONS):
    """Fraction of functions preserved (>= k of n circuits survive) under an equicorrelation model.
    Each circuit fails with marginal probability `marginal_fail`; failures share correlation `rho`
    via a single common factor. Marginal vulnerability and redundancy are identical across rho."""
    threshold = stats.norm.ppf(marginal_fail)  # circuit FAILS if its latent z < threshold
    common = RNG.standard_normal((n_functions, 1))
    idio = RNG.standard_normal((n_functions, n_circuits))
    z = np.sqrt(rho) * common + np.sqrt(1.0 - rho) * idio
    failed = z < threshold
    survivors = n_circuits - failed.sum(axis=1)
    return float(np.mean(survivors >= k_quorum))


def main():
    n, k = 5, 2  # 5 parallel circuits, function needs at least 2
    print("Response diversity vs redundancy (N=5 circuits, quorum k=2)")
    print("=" * 70)
    print("Function-preservation probability at matched marginal vulnerability L,")
    print("for correlated vs decorrelated circuit failure (same N, same L):")
    print(
        f"{'marginal L':>11} | {'rho=0.0':>8} {'rho=0.5':>8} {'rho=0.9':>8} | {'decorr - corr':>13}"
    )
    print("-" * 70)
    for load in [0.2, 0.3, 0.4, 0.5, 0.6]:
        s0 = function_survival(n, k, load, 0.0)
        s5 = function_survival(n, k, load, 0.5)
        s9 = function_survival(n, k, load, 0.9)
        print(f"{load:>11.2f} | {s0:>8.3f} {s5:>8.3f} {s9:>8.3f} | {s0 - s9:>13.3f}")

    print("-" * 70)
    print("Redundancy-only metric (circuit count) = 5 in every column above: it is blind to rho.")
    print()

    # Combination framing: at a fixed, hard marginal load, compare two 'interventions' -
    # add one redundant (equally vulnerable) circuit vs decorrelate existing failure.
    load = 0.5
    base = function_survival(n, k, load, 0.9)
    add_circuit = function_survival(n + 1, k, load, 0.9)  # redundancy +1, still correlated
    decorrelate = function_survival(n, k, load, 0.4)  # same N, lower correlation
    print(f"At a hard load (marginal L={load}), starting from N={n}, rho=0.9, quorum k={k}:")
    print(f"  baseline function preservation            : {base:.3f}")
    print(
        f"  add one more equally-vulnerable circuit   : {add_circuit:.3f}  "
        f"(+{add_circuit - base:.3f})"
    )
    print(
        f"  instead decorrelate failure (rho 0.9->0.4): {decorrelate:.3f}  "
        f"(+{decorrelate - base:.3f})"
    )
    print("-" * 70)
    print("Reading:")
    print("- At matched redundancy and matched marginal vulnerability, decorrelated circuit")
    print("  failure preserves function far more often than correlated failure; the gap is")
    print("  largest at intermediate load - exactly the symptomatic window.")
    print("- A redundancy/circuit-count metric cannot distinguish the two, so 'cognitive")
    print("  reserve as spare capacity' misses this axis: response diversity is a separate lever.")
    print("- Combination implication: when circuits already fail together (high rho),")
    print("  decorrelating their vulnerability can beat adding another circuit that fails too.")
    print("- Caveat: abstract reliability model; real per-circuit tau-response curves are")
    print("  unmeasured, and AD presents largely ONE stressor (tau) - the honest threat here.")


if __name__ == "__main__":
    main()
