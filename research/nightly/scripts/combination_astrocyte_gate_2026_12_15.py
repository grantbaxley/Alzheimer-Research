"""Astrocyte reactivity as a multiplicative GATE on amyloid-driven tau: a combination/timing toy.

Combination-timing night (2026-12-15), constraint "start from a single cell type" - the astrocyte.

Motivating finding (cited from the night's verified sources): abnormal amyloid is associated with
tau phosphorylation mainly in people with HIGH astrocyte reactivity (plasma GFAP) - i.e. astrocyte
reactivity appears to GATE the amyloid->tau step, not act in a separate additive channel.

Model that as a multiplicative gate on tau accrual:
    dTau/dt = k * A(t) * R(t) - d * Tau
where A is amyloid drive and R is astrocyte reactivity (0..1, the gate). Two consequences follow and
are shown numerically: (1) DECOUPLING - driving either factor toward zero nearly abolishes tau
accrual regardless of the other, so an astrocyte-reactivity lever is not interchangeable with an
amyloid lever; (2) TIMING - if reactivity is only high in a window (the GFAP-positive window), tau
accrual is concentrated there, so an astrocyte-directed arm applied IN the window captures most of
the benefit and applied after it captures little.

Abstract dynamical toy with illustrative parameters; it says nothing about Alzheimer's biology
beyond exploring the consequences of a multiplicative gate, and is not medical advice.
"""

T, DT = 20.0, 0.02  # years, step
K, D = 1.0, 0.10  # accrual gain, tau clearance rate


def integrate_tau(a_of_t, r_of_t):
    """Integrated tau burden (area under Tau(t)) given amyloid A(t) and reactivity R(t)."""
    tau = 0.0
    total = 0.0
    t = 0.0
    steps = int(T / DT)
    for _ in range(steps):
        tau += DT * (K * a_of_t(t) * r_of_t(t) - D * tau)
        tau = max(tau, 0.0)
        total += tau * DT
        t += DT
    return total


def const(x):
    return lambda t: x


def main():
    print("Astrocyte reactivity as a multiplicative gate on amyloid-driven tau")
    print("=" * 72)

    # Part 1: constant amyloid and reactivity; compare single vs combined 50% reductions,
    # plus 'shut the gate' (reactivity -> 0.1).
    base = integrate_tau(const(1.0), const(1.0))
    lowerA = integrate_tau(const(0.5), const(1.0))
    lowerR = integrate_tau(const(1.0), const(0.5))
    both = integrate_tau(const(0.5), const(0.5))
    gate_shut = integrate_tau(const(1.0), const(0.1))
    print("Integrated tau (fraction of baseline), constant A and R:")
    print(f"  baseline (A=1.0, R=1.0)                 : {base / base:.3f}")
    print(f"  amyloid -50% alone (A=0.5)              : {lowerA / base:.3f}")
    print(f"  astrocyte reactivity -50% alone (R=0.5) : {lowerR / base:.3f}")
    print(f"  both -50% (A=0.5, R=0.5)                : {both / base:.3f}")
    print(f"  shut the gate (R=0.1, amyloid untouched): {gate_shut / base:.3f}")
    print("  -> drive is the PRODUCT A*R: halving both gives 0.25 drive, and shutting either")
    print("     factor decouples amyloid from tau. The two levers are not interchangeable.")
    print()

    # Part 2: timing. Amyloid ramps up and plateaus; reactivity is high only in a window [5,12].
    def amyloid(t):
        return min(t / 8.0, 1.0)

    def reactivity_window(t):
        return 1.0 if 5.0 <= t < 12.0 else 0.15

    no_rx = integrate_tau(amyloid, reactivity_window)

    def lower_in_window(t):
        base_r = reactivity_window(t)
        return base_r * 0.3 if 5.0 <= t < 12.0 else base_r  # astrocyte arm during the window

    def lower_after_window(t):
        base_r = reactivity_window(t)
        return base_r * 0.3 if t >= 12.0 else base_r  # astrocyte arm started too late

    in_win = integrate_tau(amyloid, lower_in_window)
    after_win = integrate_tau(amyloid, lower_after_window)
    print("Timing (amyloid ramps/plateaus; reactivity high only in years 5-12):")
    print(f"  no astrocyte arm                         : {no_rx / no_rx:.3f}")
    print(f"  astrocyte arm DURING the window          : {in_win / no_rx:.3f}")
    print(f"  same arm started AFTER the window        : {after_win / no_rx:.3f}")
    print("  -> tau accrual is concentrated in the high-reactivity window, so the astrocyte arm")
    print("     only pays off if deployed while the gate is open (GFAP-positive).")
    print("-" * 72)
    print("Reading: a multiplicative astrocyte gate predicts (1) an astrocyte-reactivity arm and")
    print("an amyloid arm are complementary, not redundant, and either taken to zero decouples")
    print("amyloid from tau; (2) the astrocyte arm is timing-critical - worth deploying in the")
    print("GFAP-positive window, wasted after it. Caveat: the multiplicative form is assumed;")
    print("the human evidence is one cross-sectional interaction, and parameters are illustrative.")


if __name__ == "__main__":
    main()
