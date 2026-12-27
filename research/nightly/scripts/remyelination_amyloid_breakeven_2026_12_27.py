"""Red-teaming the remyelination go/no-go - the decision hangs on one unmeasured number.

Red-team night (2026-12-27), constraint "start from a single cell type" - oligodendrocyte.

The catalogue holds a go/no-go - if myelin repair lowers amyloid, remyelination is safe to combine
with anti-amyloid therapy; if oligodendrocytes are themselves a meaningful amyloid source, boosting
them could raise amyloid instead. A previous night judged the contradiction largely dissolved and
leaning GO. This script attacks that judgement by asking what would have to be true for it to flip.

Remyelination acts on amyloid through two opposing channels:

  benefit  = m * r   - m is the share of amyloid burden driven by the myelin-dysfunction pathway,
                       r is the fraction of that component a successful remyelination removes.
  penalty  = f * a   - f is the oligodendrocyte share of total brain Abeta PRODUCTION,
                       a is the fractional rise in oligodendrocyte Abeta output when you push
                       proliferation and remyelination.

Net relative change is penalty minus benefit, so the GO flips when f * a > m * r. The point of the
exercise is that f - how much of the brain's amyloid oligodendrocytes actually make, in humans - is
the parameter nobody has measured, and the whole decision rests on it.

This is an elasticity sketch, not a simulation of biology. It assumes the two channels are separable
and additive, which is the most generous possible framing for the GO; any interaction between them
would need its own treatment. Illustrative values throughout. Not medical advice.
"""

M_R_GRID = (0.10, 0.20, 0.40)  # benefit = myelin-driven share x fraction repaired
A_GRID = (0.25, 0.50, 1.00, 2.00)  # fractional rise in oligodendrocyte Abeta output
F_GRID = (0.01, 0.05, 0.10, 0.25)  # oligodendrocyte share of total Abeta production


def main():
    print("Remyelination go/no-go - what would flip it?")
    print("Flip when f * a > m * r   (oligodendrocyte penalty beats myelin-repair benefit)")
    print("=" * 76)
    print("Break-even oligodendrocyte production share f*, by benefit and activity rise:")
    print(f"{'benefit m*r':>12} | " + " | ".join(f"a={a:<5.2f}" for a in A_GRID))
    print("-" * 76)
    for mr in M_R_GRID:
        cells = []
        for a in A_GRID:
            fstar = mr / a
            cells.append(f"{fstar:>7.0%}" if fstar <= 1.0 else "  >100%")
        print(f"{mr:>12.0%} | " + " | ".join(f"{c:<7}" for c in cells))
    print("-" * 76)
    print("Net relative amyloid change (positive = remyelination RAISES amyloid), at m*r = 0.20:")
    print(f"{'f':>6} | " + " | ".join(f"a={a:<5.2f}" for a in A_GRID))
    print("-" * 76)
    for f in F_GRID:
        cells = [f"{f * a - 0.20:>+7.2f}" for a in A_GRID]
        print(f"{f:>6.0%} | " + " | ".join(f"{c:<7}" for c in cells))
    print("-" * 76)
    print("Reading:")
    print("- The GO survives comfortably unless oligodendrocytes make a LARGE share of brain")
    print("  amyloid. With a moderate benefit (20%) and oligodendrocyte output merely doubling")
    print("  (a=1.0), the penalty only wins once oligodendrocytes supply over 20% of production.")
    print("- The decision is far more sensitive to f than to a. Doubling the activity rise halves")
    print("  the break-even share, but f spans two orders of magnitude across plausible values")
    print("  and is the only term that can move the answer by itself.")
    print("- So the previous night's GO is defensible, but it is resting on an ASSUMPTION about f,")
    print("  not a measurement. The honest statement is conditional - remyelination lowers amyloid")
    print("  provided oligodendrocytes are a minor amyloid source, which has not been established")
    print("  in human brain.")
    print("- That makes the cheapest decisive work a measurement, not an experiment - estimate the")
    print("  oligodendrocyte share of APP and BACE1 expression from human single-nucleus data and")
    print("  bound f. If f lands near or above the break-even band, the go/no-go reopens and the")
    print("  factorial experiment becomes necessary rather than optional.")
    print("- Caveat - treating the channels as separable and additive flatters the GO. If pushing")
    print("  oligodendrocytes also repairs myelin, benefit and penalty are coupled and this")
    print("  decomposition understates the benefit; if remyelination fails in an amyloid-rich")
    print("  environment, it overstates it. Expression share is also only a proxy for production.")


if __name__ == "__main__":
    main()
