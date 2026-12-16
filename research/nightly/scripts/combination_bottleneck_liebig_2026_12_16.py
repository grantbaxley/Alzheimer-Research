"""Liebig's law of the minimum / Theory of Constraints applied to AD combination design.

Combination-timing night (2026-12-16), constraint "use a field outside medicine as the source".
Outside source: agronomy (Justus von Liebig's law of the minimum - yield is set by the scarcest
nutrient, not the total) and operations management (Goldratt's Theory of Constraints - throughput is
set by the single bottleneck; improving a non-bottleneck does nothing, and relieving the bottleneck
MOVES it to the next step).

Map to AD: treat the clinical outcome as limited by the WORST-functioning step in a multi-step
pathological cascade (outcome = min over step capacities). A therapy raises one step's capacity. The
model asks how to spend a fixed therapeutic "budget" across steps - the combination-design question.
It shows three things: (1) spending on a non-bottleneck step yields ~0 gain; (2) dumping all budget
on the current bottleneck wastes the excess once the bottleneck MOVES to the next step; (3) a
balanced / adaptive allocation that tracks the moving minimum (a combination, in the right order)
beats both - i.e. combine to raise the current limiter, then the next.

Abstract allocation model with illustrative capacities; it explores the consequence of a min-limited
cascade and says nothing established about Alzheimer's biology. Not medical advice.
"""

import numpy as np

# Baseline step capacities; step 0 is the current bottleneck, step 2 is comfortably above.
BASE = np.array([0.30, 0.55, 0.80])
BUDGET = 0.40  # total capacity increase to allocate across steps


def outcome(caps):
    """Clinical outcome = the limiting (minimum) step capacity (Liebig / bottleneck)."""
    return float(np.min(caps))


def water_fill(base, budget):
    """Allocate `budget` to raise the lowest steps first (classic water-filling), maximizing the
    minimum. Returns the resulting capacities."""
    caps = base.astype(float).copy()
    remaining = budget
    # Raise the current minimum(s) up toward the next level, repeatedly, until budget is spent.
    for _ in range(10000):
        m = caps.min()
        at_min = caps <= m + 1e-12
        n_at = int(at_min.sum())
        others = caps[~at_min]
        next_level = others.min() if others.size else m + remaining / n_at
        need = (next_level - m) * n_at
        if need <= remaining + 1e-12 and others.size:
            caps[at_min] = next_level
            remaining -= need
        else:
            caps[at_min] = m + remaining / n_at
            remaining = 0.0
            break
    return caps


def main():
    print("Liebig / Theory-of-Constraints view of AD combination design")
    print("=" * 68)
    print(f"Baseline step capacities : {BASE.tolist()}  -> outcome (min) = {outcome(BASE):.3f}")
    print(f"Therapeutic budget to allocate: {BUDGET}")
    print("-" * 68)

    # (1) All budget on a NON-bottleneck step (the already-highest).
    non_bottleneck = BASE.copy()
    non_bottleneck[2] += BUDGET
    # (2) All budget on the CURRENT bottleneck (naive single-target maximal push).
    all_on_bottleneck = BASE.copy()
    all_on_bottleneck[0] += BUDGET
    # (3) Balanced / adaptive water-filling across the limiting steps (a combination).
    balanced = water_fill(BASE, BUDGET)

    def row(label, caps):
        print(f"  {label:<36s}: caps {np.round(caps, 3).tolist()} -> {outcome(caps):.3f}")

    row("all budget on a NON-bottleneck step", non_bottleneck)
    row("all budget on the current bottleneck", all_on_bottleneck)
    row("balanced / adaptive (water-filling)", balanced)
    print("-" * 68)
    print("Reading:")
    print(f"- Non-bottleneck spend: outcome stays {outcome(BASE):.2f} - a single agent on the")
    print("  wrong step buys nothing, however large the dose.")
    print(f"- All on the bottleneck: outcome rises to {outcome(all_on_bottleneck):.2f}, but only")
    print("  until the bottleneck MOVES to the next step (step 1 at 0.55); the excess is wasted.")
    print(f"- Balanced/adaptive combination: outcome {outcome(balanced):.3f} - raise the current")
    print("  limiter, then the next. The combination-design rule: target the moving bottleneck.")
    print("- Implication: fixed single-target maximal dosing is Liebig-wasteful; the win is a")
    print("  combination/sequence relieving the current limiter, then the step it exposes.")
    print("- Caveat: real cascades are soft-min (partial compensation), not a hard minimum, and")
    print("  the step capacities are unmeasured; this is a design heuristic, not a dosing rule.")


if __name__ == "__main__":
    main()
