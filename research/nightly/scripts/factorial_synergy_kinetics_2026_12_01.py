"""When is a clear-plus-produce combination MORE than the sum of its parts?
(night of 2026-12-01, combination-timing lens, "Down syndrome / autosomal-dominant" constraint;
revisit of clearance-vs-production-rate-limiting).

Populations with a fixed genetic cause (an extra APP copy in Down syndrome, or an APP/PSEN
mutation) let a combination be tested on a predictable timeline. Two obvious levers are lowering
amyloid PRODUCTION and raising its CLEARANCE. A 2x2 factorial trial can measure whether the two
together beat the sum of each alone - synergy - rather than just adding one drug to a backbone.
This script asks what the answer depends on.

A minimal kinetic model of soluble monomer m and aggregate load a:
    dm/dt = P                       production (raised by APP gene dose)
          - c * m                   first-order clearance
          - k * m * (a + SEED)      conversion to aggregate, autocatalytic when NONLINEAR
    da/dt = k * m * (a + SEED) - ca * a
Drug A lowers production P by a fraction; drug B raises clearance c by a factor. The read-out is
aggregate load a at a fixed time. Synergy is judged by Bliss independence: if the two drugs acted
independently, the fraction of aggregate REMAINING under both would be the product of the fractions
remaining under each alone. Synergy (positive) means the combination leaves LESS than that product;
antagonism (negative) means it leaves more.

Two worlds:
    LINEAR      the conversion term does not feed back on a (k * m * SEED only) - a plain
                production/clearance balance
    NONLINEAR   full autocatalytic term k * m * (a + SEED) - secondary nucleation, the dominant
                in-vitro mechanism for amyloid-beta 42

Assumed rate constants, swept where they matter; a structural illustration of when a factorial
would detect synergy, not a claim about any drug or person. Not medical advice.
"""

from __future__ import annotations

from scipy.integrate import solve_ivp

P0, C, K, CA, SEED = 1.0, 1.0, 0.6, 0.05, 0.02
YEARS = 20.0


def load_at_end(prod_cut, clear_boost, nonlinear):
    p = P0 * (1 - prod_cut)
    c = C * (1 + clear_boost)

    def rhs(_t, y):
        m, a = y
        conv = K * m * ((a if nonlinear else 0.0) + SEED)
        return [p - c * m - conv, conv - CA * a]

    sol = solve_ivp(rhs, (0, YEARS), [P0 / C, 0.0], method="LSODA", rtol=1e-8, atol=1e-10)
    return float(max(sol.y[1, -1], 0.0))


def interaction(prod_cut, clear_boost, nonlinear):
    base = load_at_end(0, 0, nonlinear)
    only_a = load_at_end(prod_cut, 0, nonlinear)
    only_b = load_at_end(0, clear_boost, nonlinear)
    both = load_at_end(prod_cut, clear_boost, nonlinear)
    rem_a, rem_b, rem_both = only_a / base, only_b / base, both / base
    bliss = rem_a * rem_b - rem_both  # positive = synergy (less remains than if independent)
    return 1 - rem_a, 1 - rem_b, 1 - rem_both, bliss


def main() -> None:
    print("A 2x2 factorial: drug A cuts production 40%, drug B doubles clearance (boost = 1.0).")
    print("Reduction in aggregate load at 20 years, and the Bliss synergy (positive = the")
    print("combination leaves less aggregate than if the two drugs acted independently).\n")
    print(f"  {'world':<12}{'A alone':>10}{'B alone':>10}{'both':>10}{'synergy':>12}")
    for label, nl in (("linear", False), ("nonlinear", True)):
        ra, rb, rboth, inter = interaction(0.40, 1.0, nl)
        print(f"  {label:<12}{ra:>10.0%}{rb:>10.0%}{rboth:>10.0%}{inter:>+12.0%}")

    hdr = "prod cut (down) / clearance boost (across)"
    print("\nBliss synergy (nonlinear world) by strength of each drug (positive = synergy):")
    print(f"  {hdr:<40}" + "".join(f"{b:>10.1f}" for b in (0.5, 1.0, 2.0)))
    for cut in (0.2, 0.4, 0.6):
        cells = "".join(f"{interaction(cut, b, True)[3]:>+10.0%}" for b in (0.5, 1.0, 2.0))
        print(f"  {cut:<40.1f}{cells}")

    print("\nFor comparison, the same grid in the LINEAR world:")
    print(f"  {hdr:<40}" + "".join(f"{b:>10.1f}" for b in (0.5, 1.0, 2.0)))
    for cut in (0.2, 0.4, 0.6):
        cells = "".join(f"{interaction(cut, b, False)[3]:>+10.0%}" for b in (0.5, 1.0, 2.0))
        print(f"  {cut:<40.1f}{cells}")

    print("\nReading. Measured properly (Bliss independence), the two levers are close to")
    print("independent in a plain production/clearance balance - the combination leaves about")
    print("what you would expect from each alone, so a factorial would show little synergy.")
    print("Real synergy appears only when aggregation feeds back on itself (the nonlinear term):")
    print("there, lowering production and raising clearance together tip the system below the")
    print("threshold where aggregate self-amplifies, so the combination leaves clearly less than")
    print("independent action predicts. So a 2x2 factorial is worth its cost mainly if the")
    print("biology is autocatalytic - and a positive factorial result is itself evidence that it")
    print("is. (An earlier version of this script scored interaction on the reduction-fraction")
    print("scale, which saturates at 100% and fakes antagonism; Bliss is the right scale.)")
    print("Structural model; assumed rates.")


if __name__ == "__main__":
    main()
