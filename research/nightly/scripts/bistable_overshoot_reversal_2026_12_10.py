"""Inversion night (2026-12-10): if AD pathology is bistable, reversal needs OVERSHOOT.

Lens "work backwards from reversal"; constraint "combine two catalogue ideas into one". This models
the fusion of `vascular-bistability-hysteresis` (reversing a self-reinforcing collapse requires
pushing the driver below where it collapsed) with the amyloid dose/stop ideas
(`tau-halting-dose-ladder`, `reaccumulation-slope-readout`, `treat-to-target-proximal-biomarker`):
treat an aggregate pathology
load as a bistable system with autocatalytic (secondary-nucleation-like) self-reinforcement, and ask
what a "treat to clearance then stop" schedule (the donanemab natural experiment) actually does.

Minimal bistable ODE for a scalar load x (arbitrary units):

    dx/dt = s + a * x^n/(h^n + x^n) - (d + u(t)) * x

  s     primary seed/production influx (small, always on)
  a     maximum autocatalytic self-production (the self-reinforcing loop)
  n,h   cooperativity and half-saturation of the autocatalysis (Hill form)
  d     baseline clearance rate
  u(t)  EXTRA clearance added by treatment (drug on -> u>0; stopped -> u=0)

At u=0 the system can have THREE fixed points: a low stable state (healthy), an unstable threshold
(the basin boundary), and a high stable state (disease). Which one you relax to after stopping the
drug depends ONLY on which side of the unstable threshold you are on when you stop - not on how long
you treated. So the decisive quantity is whether treatment pushed the load BELOW the basin boundary
(overshoot), and the post-stop reaccumulation slope reads out which basin you are in.

Illustrative dynamical-systems model with assumed, clearly-labelled parameters; not fit to data and
not a claim about any real person or drug. Not medical advice.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp

S = 0.10  # primary seed influx
A = 4.0  # max autocatalytic self-production
N = 4.0  # Hill cooperativity
H = 1.5  # half-saturation load
D = 0.60  # baseline clearance rate


def rhs(x, u):
    return S + A * x**N / (H**N + x**N) - (D + u) * x


def fixed_points(u, grid=None):
    """Find sign changes of rhs on a grid, refine by bisection, classify stability."""
    if grid is None:
        grid = np.linspace(0.0, 12.0, 4000)
    vals = rhs(grid, u)
    roots = []
    for i in range(len(grid) - 1):
        if vals[i] == 0.0:
            roots.append(grid[i])
        elif vals[i] * vals[i + 1] < 0:
            lo, hi = grid[i], grid[i + 1]
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                if rhs(lo, u) * rhs(mid, u) <= 0:
                    hi = mid
                else:
                    lo = mid
            roots.append(0.5 * (lo + hi))
    out = []
    for r in roots:
        eps = 1e-4
        slope = (rhs(r + eps, u) - rhs(r - eps, u)) / (2 * eps)
        out.append((r, "stable" if slope < 0 else "unstable"))
    return out


def min_u_to_abolish_high(umax=3.0):
    """Smallest added clearance u at which the high stable state disappears (fold)."""
    for u in np.linspace(0.0, umax, 3001):
        fps = fixed_points(u)
        stable_high = [x for x, kind in fps if kind == "stable" and x > H]
        if not stable_high:
            return u
    return None


def relax(x0, u, t_end=400.0):
    sol = solve_ivp(lambda t, y: rhs(y[0], u), (0, t_end), [x0], rtol=1e-8, atol=1e-10)
    return sol.y[0, -1]


def main() -> None:
    print("Bistable pathology-load model; is 'treat to clearance then stop' enough to reverse?\n")

    fps0 = fixed_points(0.0)
    print("Fixed points with NO treatment (u=0):")
    for x, kind in fps0:
        print(f"  x* = {x:6.3f}   ({kind})")
    stable = [x for x, k in fps0 if k == "stable"]
    unstable = [x for x, k in fps0 if k == "unstable"]
    if len(stable) < 2 or not unstable:
        print("  (parameters not bistable - adjust S/A/N/H/D)")
        return
    x_high = max(stable)
    x_thresh = unstable[0]
    print(
        f"\n  Healthy (low) basin: x < {x_thresh:.3f};  disease (high) basin: x > {x_thresh:.3f}."
    )
    print(
        f"  The unstable fixed point x={x_thresh:.3f} IS the basin boundary / point of no return."
    )

    u_fold = min_u_to_abolish_high()
    print(f"\nMinimum added clearance to abolish the disease state (fold): u_fold ~ {u_fold:.3f}.")
    print("  Below u_fold the disease state still exists, so stopping too early snaps back to it.")

    print(
        "\n'Treat to a clearance target, then stop' - final state depends ONLY on the stop level:"
    )
    print(f"  (basin boundary at u=0 is x={x_thresh:.3f}; start from disease state x={x_high:.3f})")
    head = f"  {'stop at x':>12}{'below boundary?':>18}{'reaccum dx/dt':>16}{'final state':>14}"
    print(head)
    for x_stop in [x_high * f for f in (0.9, 0.6, 0.4, 0.3, 0.2, 0.1)]:
        below = "yes" if x_stop < x_thresh else "no"
        slope = rhs(x_stop, 0.0)  # reaccumulation rate right after stopping
        final = relax(x_stop, 0.0)
        tag = "-> HEALTHY" if final < x_thresh else "-> disease"
        print(f"  {x_stop:>12.3f}{below:>18}{slope:>16.4f}{tag:>14}")

    print("\nReading (inversion verdict):")
    print(
        f"- Removing the trigger is not enough: unless treatment drives load below x={x_thresh:.3f}"
    )
    print(
        "  (the basin boundary), stopping lets it climb back to disease - an OVERSHOOT requirement."
    )
    print("- The decisive variable is the STOP LEVEL vs the boundary, not duration; a deeper")
    print("  clearance that crosses the boundary 'sticks' after stopping, a shallow one does not.")
    print(
        "- The post-stop REACCUMULATION SLOPE is the readout: negative/near-zero means the healthy"
    )
    print("  basin (reversal held); clearly positive means you stopped above the boundary. This is")
    print("  what the donanemab 'stop when amyloid clears' schedule measures in humans.")
    print("- If the real system is monostable (a sharp threshold, no second stable state), load")
    print(
        "  reaccumulates regardless of depth; bimodal final states and path-dependence are how to"
    )
    print("  tell a true basin from a mere threshold.")
    print("Illustrative bistable model; assumed parameters, not fit to data.")


if __name__ == "__main__":
    main()
