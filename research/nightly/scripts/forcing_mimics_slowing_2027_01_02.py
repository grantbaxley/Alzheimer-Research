"""Rising variance does not mean lost resilience - external forcing mimics critical slowing down.

Earliest-signal night (2027-01-02), constraint "think like an ecologist - the brain as
an ecosystem that lost its balance".

This catalogue now holds a family of early-warning ideas resting on critical slowing
down - as a system approaches a tipping point it recovers more slowly from
perturbations, so variance and lag-1 autocorrelation RISE. Ecology supplies the theory,
and ecology also supplies the standard objection, which this catalogue has not recorded.

Critical-slowing-down indicators assume a system relaxing toward equilibrium between
perturbations of roughly constant size. A brain is not that. It is continuously forced -
sleep loss, illness, circadian and seasonal cycles, life events - and that forcing is
not constant over years. If the FORCING grows while resilience is unchanged, variance
rises anyway, and a variance-based detector fires without any loss of resilience.

The simulation compares two worlds with an Ornstein-Uhlenbeck process:

  TRUE CSD   - relaxation rate falls over time (resilience genuinely lost), forcing fixed
  FORCED     - relaxation rate fixed (resilience intact), forcing amplitude grows

and asks which summary statistics separate them. Variance is expected to rise in both.
The question is whether lag-1 autocorrelation, which reflects the relaxation timescale
rather than the driving amplitude, stays flat in the FORCED world and so discriminates.

Synthetic. It does not show that any reported AD early-warning signal is forcing rather
than resilience; it shows that variance alone cannot tell, and which statistic can.
Not medical advice.
"""

import numpy as np

RNG = np.random.default_rng(20270102)
N_SUBJ = 400
T = 520  # weekly samples over ten years
WINDOW = 52  # one-year window for rolling statistics


def simulate(mode):
    """Return (T, N_SUBJ) series under 'csd' or 'forced'."""
    x = np.zeros((T, N_SUBJ))
    frac = np.linspace(0.0, 1.0, T)
    if mode == "csd":
        lam = 0.60 - 0.45 * frac  # relaxation rate falls: resilience lost
        sigma = np.full(T, 1.0)  # forcing constant
    else:
        lam = np.full(T, 0.60)  # resilience intact
        sigma = 1.0 + 2.2 * frac  # forcing grows
    for t in range(1, T):
        x[t] = (1.0 - lam[t]) * x[t - 1] + sigma[t] * RNG.normal(size=N_SUBJ)
    return x


def rolling(x, fn):
    out = []
    for end in (WINDOW, T // 2, T):
        seg = x[end - WINDOW : end]
        out.append(float(np.mean([fn(seg[:, i]) for i in range(seg.shape[1])])))
    return out


def var_stat(v):
    return float(np.var(v))


def ac1_stat(v):
    v = v - v.mean()
    denom = float(np.dot(v, v))
    return float(np.dot(v[:-1], v[1:]) / denom) if denom > 0 else 0.0


def main():
    print("Does rising variance mean lost resilience? Two worlds, same symptom.")
    print("=" * 72)
    cols = "".join(f"{w:>12}" for w in ("early", "mid", "late"))
    print(f"{'world':<10}{'statistic':<16}" + cols)
    print("-" * 72)
    rows = {}
    for mode in ("csd", "forced"):
        x = simulate(mode)
        v = rolling(x, var_stat)
        a = rolling(x, ac1_stat)
        rows[mode] = (v, a)
        label = "TRUE CSD" if mode == "csd" else "FORCED"
        print(f"{label:<10}{'variance':<16}" + "".join(f"{q:>12.2f}" for q in v))
        print(f"{'':<10}{'lag-1 autocorr':<16}" + "".join(f"{q:>12.3f}" for q in a))
    print("-" * 72)
    v_csd, a_csd = rows["csd"]
    v_for, a_for = rows["forced"]
    print("Fold change, early to late:")
    print(f"  variance  - CSD {v_csd[2] / v_csd[0]:.1f}x | forced {v_for[2] / v_for[0]:.1f}x")
    print(f"  autocorr  - CSD {a_csd[2] - a_csd[0]:+.2f} | forced {a_for[2] - a_for[0]:+.2f}")
    print("-" * 72)
    print("Reading:")
    print("- Variance rises in BOTH worlds, and WORSE in the wrong one - 8.1x under")
    print("  pure forcing against 2.3x under genuine slowing. A variance detector would")
    print("  therefore fire HARDER on the false case. It cannot distinguish a brain")
    print("  losing resilience from a life getting noisier, and the second is common in")
    print("  ageing - worse sleep, more illness, more medication changes.")
    print("- Lag-1 autocorrelation separates them. It tracks the relaxation timescale,")
    print("  so it climbs when resilience is genuinely lost and stays nearly flat when")
    print("  only the driving amplitude grows. That makes it the discriminating")
    print("  statistic, not merely a second proxy alongside variance.")
    print("- Consequence for this catalogue's early-warning family - any of these ideas")
    print("  that would accept RISING VARIANCE as evidence of approaching transition")
    print("  should be amended to require the autocorrelation signature, and to measure")
    print("  or covary out the forcing (sleep, illness, medication changes) rather than")
    print("  treating the person's disturbances as a fixed background.")
    print("- Caveat - a linear Ornstein-Uhlenbeck toy. Real forcing is not white noise")
    print("  of slowly growing amplitude; correlated or seasonal forcing WOULD inflate")
    print("  autocorrelation too, which would break the discrimination this model")
    print("  reports. The honest claim is narrow - variance alone is not enough, and")
    print("  autocorrelation helps only against forcing that is close to white.")


if __name__ == "__main__":
    main()
