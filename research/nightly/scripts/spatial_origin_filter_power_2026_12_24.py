"""Can regional ORDER of vulnerability pick the true driver? Yes - until a rival tracks atlas bias.

Causal-chain night (2026-12-24), constraint "look at the earliest region affected (entorhinal
cortex, locus coeruleus) and ask why there". The spatial origin of AD pathology is a free,
already-collected observation and a tempting filter - a causal hypothesis ought to predict WHERE
disease starts, so a hypothesis whose driver is regionally enriched in entorhinal cortex and locus
coeruleus looks confirmed. This asks what that inference can actually establish.

Two experiments. The first overturned the objection this script was written to demonstrate.

(1) COLLINEARITY. Regional brain profiles share broad gradients, so a rival's profile correlates
(rho) with the true driver's. The expectation was that this guts the filter. It does not. The
binding constraint is the NUMBER of regions compared, and coarsening to 6 Braak-like stages is
nearly free.

(2) ATLAS BIAS, the real threat. Regional vulnerability is not observed directly - it is measured,
and the measurement carries its own regional biases (tissue sampling, neuron density, region size,
how reliably a region can be staged). Model that as a bias factor B contaminating the observation
with weight beta, and let one rival track B instead of the true driver. That rival can win, and
adding regions does not help - it sharpens the wrong answer.

Synthetic identifiability demonstration. It says nothing about which hypothesis is true and nothing
about Alzheimer's biology; it bounds what a spatial-match argument can support.
"""

import numpy as np
from scipy.stats import rankdata

RNG = np.random.default_rng(20261224)
TRIALS = 3000
M_DECOYS = 5
SIGMA_OBS = 0.5  # white noise in the observed ordering
BRAAK_BINS = 6
K_LIST = (12, 34, 100)
RHO_LIST = (0.0, 0.5, 0.7, 0.9)
BETA_LIST = (0.0, 0.5, 1.0, 2.0)  # weight of the atlas-bias factor in the observation


def coarsen(v, bins):
    """Bin a continuous ordering into equal-count ordered stages (Braak-like)."""
    return np.ceil(rankdata(v, axis=-1) * bins / v.shape[-1])


def rank_corr(a, b):
    """Spearman correlation along the last axis (Pearson on ranks)."""
    ra = rankdata(a, axis=-1)
    rb = rankdata(b, axis=-1)
    ra = ra - ra.mean(-1, keepdims=True)
    rb = rb - rb.mean(-1, keepdims=True)
    den = np.sqrt((ra**2).sum(-1) * (rb**2).sum(-1))
    return (ra * rb).sum(-1) / np.where(den == 0, np.nan, den)


def run(k, rho, coarse=False, beta=0.0):
    """Fraction of trials where the TRUE driver outscores every rival."""
    d_true = RNG.normal(size=(TRIALS, k))
    bias = RNG.normal(size=(TRIALS, k))
    observed = d_true + beta * bias + RNG.normal(0.0, SIGMA_OBS, size=(TRIALS, k))
    if coarse:
        observed = coarsen(observed, BRAAK_BINS)
    noise = RNG.normal(size=(TRIALS, M_DECOYS, k))
    decoys = rho * d_true[:, None, :] + np.sqrt(max(1.0 - rho**2, 0.0)) * noise
    if beta > 0.0:
        decoys[:, 0, :] = bias  # one rival simply tracks the atlas bias
    cands = np.concatenate([d_true[:, None, :], decoys], axis=1)
    scores = rank_corr(cands, observed[:, None, :])
    return float(np.mean(np.argmax(scores, axis=1) == 0))


def main():
    print("Spatial-origin filter - can regional ordering pick the true driver?")
    print(f"1 true hypothesis vs {M_DECOYS} rivals; chance = {1 / (1 + M_DECOYS):.0%}")
    print("=" * 70)
    print("(1) COLLINEAR RIVALS - rho = rival's correlation with the true driver")
    print(f"{'regions':>8} | {'rho':>5} | {'continuous':>11} | {'Braak-binned':>13}")
    print("-" * 70)
    for k in K_LIST:
        for rho in RHO_LIST:
            print(f"{k:>8} | {rho:>5.1f} | {run(k, rho):>10.0%} | {run(k, rho, True):>12.0%}")
        print("-" * 70)
    print("(2) ONE RIVAL TRACKS THE ATLAS BIAS - beta = bias weight in the observation")
    print(f"{'regions':>8} | {'beta':>5} | {'power':>7}")
    print("-" * 70)
    for k in K_LIST:
        for beta in BETA_LIST:
            print(f"{k:>8} | {beta:>5.1f} | {run(k, 0.5, beta=beta):>6.0%}")
        print("-" * 70)
    print("Reading:")
    print("- Collinearity is NOT the problem this script expected. With 34+ regions the filter")
    print("  picks the true driver essentially always, even against rivals correlated at 0.7.")
    print("  Only the 12-region case degrades, and adding regions fixes it.")
    print("- Braak-like binning into 6 ordered stages is nearly free. Rank correlation over many")
    print("  regions tolerates coarse ordinal staging, so staging coarseness is not the limit.")
    print("- An atlas-bias rival is the real failure mode. Once the measured ordering is as much")
    print("  bias as biology (beta ~ 1), a rival that merely tracks the bias ties or beats the")
    print("  truth, and MORE REGIONS DO NOT HELP - they sharpen the wrong answer.")
    print("- Practical consequence - a spatial match is worth more than assumed, but only after")
    print("  measurement-bias rivals are modelled. Pre-register each rival's regional profile,")
    print("  report their mutual correlations, and enter a deliberate bias profile as a rival.")
    print("  If the bias profile wins, the spatial argument is measuring the atlas, not biology.")
    print("- Caveat - synthetic, Gaussian, equal-count stage bins. A hypothesis predicting a")
    print("  specific cell type or axon geometry claims more than a regional average, which")
    print("  would raise power further.")


if __name__ == "__main__":
    main()
