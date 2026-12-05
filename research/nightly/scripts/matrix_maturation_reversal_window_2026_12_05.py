"""Borrowing fibrosis's reversibility rule: when can perivascular BBB matrix still be cleared?
(night of 2026-12-05, cross-domain lens, "brain as ecosystem - cause vs marker" constraint; revisit
of fn1-clearance-restore.)

Hepatology/pulmonology learned that established fibrosis regresses only while the matrix is still
"labile" - recently deposited, cell-maintained, enzymatically degradable. Once it is cross-linked
to a mature, hypocellular, proteolysis-resistant scar (LOXL2/tissue transglutaminase), it does not
regress: blocking NEW deposition or NEW cross-linking then only halts progression (pirfenidone;
simtuzumab failed in established NASH fibrosis), it does not clear what is already mature. The
single transferable principle is that reversibility tracks the MATURATION STATE of the matrix, not
its amount (sources in the night's log).

APOE4 drives fibronectin accumulation at the blood-brain barrier (verified), and APOE4 may suppress
perivascular matrix-proteinase activity (the brain analog of the liver's MMP-blocked / TIMP-up
state). Whether that perivascular fibronectin is cross-linked has never been measured - and that is
exactly the quantity this model says decides reversibility.

Model. Immature matrix F_i and mature (cross-linked) matrix F_m at the barrier:
    dF_i/dt = s_dep*D*(1-block_dep) - k_mmp*mmp*F_i - k_x*(1-block_x)*F_i
    dF_m/dt =                         k_x*(1-block_x)*F_i - k_mmp_m*mmp_m*F_m
A persistent driver D (APOE4 - unlike hepatitis C it cannot be "cured") runs for T_ON years; then,
at "diagnosis", an intervention runs for a 10-year follow-up and we measure the RESTORABLE FRACTION
(how much of the accumulated matrix is cleared). To isolate clearance of the existing STOCK, the
clearance arms also stop new deposition. Levers: stop deposition (pirfenidone analog), restore
degradation of labile matrix (mmp up; APOE4 suppresses it to MMP_APOE4), block new cross-linking
(anti-LOXL2 / simtuzumab analog), and - the only lever that touches the scar - actively degrade
mature matrix (mmp_m up; a hypothetical de-cross-linker + collagenase). Assumed rate constants in
1/year; a structural illustration of the reversibility window, not a claim about any drug or person.
Not medical advice.
"""

from __future__ import annotations

from scipy.integrate import solve_ivp

S_DEP, K_MMP, K_X, K_MMP_M = 1.0, 0.5, 0.15, 0.02  # 1/year
MMP_APOE4 = 0.4  # APOE4 suppresses labile-matrix proteinase to 40% of healthy
FOLLOW = 10.0

# (label, block_dep, mmp, block_x, driver_on, mmp_m_mult)
INTERVENTIONS = [
    ("none (driver on, untreated)", 0.0, MMP_APOE4, 0.0, True, 1.0),
    ("stop deposition only", 0.9, MMP_APOE4, 0.0, True, 1.0),
    ("stop deposition + restore MMP", 0.9, 1.0, 0.0, True, 1.0),
    ("stop + restore MMP + block x-link", 0.9, 1.0, 0.9, True, 1.0),
    ("+ degrade mature scar (hypothetical)", 0.9, 1.0, 0.9, True, 15.0),
]


def _rhs(block_dep, mmp, block_x, driver, mmp_m_mult):
    def rhs(_t, y):
        fi, fm = y
        dep = S_DEP * (1.0 if driver else 0.0) * (1 - block_dep)
        xlink = K_X * (1 - block_x) * fi
        return [dep - K_MMP * mmp * fi - xlink, xlink - K_MMP_M * mmp_m_mult * fm]

    return rhs


def accumulate(t_on):
    """Run the driver for t_on years from zero; return (F_i, F_m) at diagnosis."""
    sol = solve_ivp(
        _rhs(0.0, MMP_APOE4, 0.0, True, 1.0),
        (0, t_on),
        [0.0, 0.0],
        method="LSODA",
        rtol=1e-8,
        atol=1e-10,
    )
    return float(sol.y[0, -1]), float(sol.y[1, -1])


def restorable_fraction(t_on, block_dep, mmp, block_x, driver, mmp_m_mult):
    fi0, fm0 = accumulate(t_on)
    total0 = fi0 + fm0
    sol = solve_ivp(
        _rhs(block_dep, mmp, block_x, driver, mmp_m_mult),
        (0, FOLLOW),
        [fi0, fm0],
        method="LSODA",
        rtol=1e-8,
        atol=1e-10,
    )
    total_end = float(sol.y[0, -1] + sol.y[1, -1])
    return 100.0 * (total0 - total_end) / total0


def main() -> None:
    t_ons = (3.0, 6.0, 10.0, 15.0)
    print("Restorable fraction (% of accumulated BBB matrix cleared over 10 yr) by intervention,")
    print("for increasing time the APOE4 driver ran before treatment (longer = more cross-linked).")
    print("Negative = matrix kept growing.\n")
    print(f"  {'intervention':<38}" + "".join(f"{('T=' + str(int(t))):>9}" for t in t_ons))
    for label, bd, mmp, bx, drv, mm in INTERVENTIONS:
        cells = "".join(f"{restorable_fraction(t, bd, mmp, bx, drv, mm):>+8.0f}%" for t in t_ons)
        print(f"  {label:<38}{cells}")

    print("\nMature (cross-linked) fraction of matrix at diagnosis - the irreversible floor:")
    print(f"  {'time driver ran (yr)':<38}" + "".join(f"{('T=' + str(int(t))):>9}" for t in t_ons))
    cells = "".join(f"{accumulate(t)[1] / sum(accumulate(t)):>8.0%} " for t in t_ons)
    print(f"  {'mature fraction':<38}{cells}")

    print("\nReading. The borrowed rule holds, quantitatively. Once new deposition is stopped and")
    print("  degradation restored, the restorable fraction tracks the LABILE fraction: what clears")
    print("  is ~100% minus the mature cross-linked floor, and that floor climbs from ~21% to ~64%")
    print("  as the driver runs 3 to 15 years - a reversibility window that closes with time.")
    print("  Blocking new cross-linking recovers only the little extra that would have matured")
    print("  during follow-up; the scar already present is untouched unless you can actively")
    print("  degrade mature matrix (last row), which no approved agent does. CAUSE vs MARKER: all")
    print("  of this assumes the matrix actually gates clearance; if perivascular fibronectin is")
    print("  only a downstream marker, clearing it recovers nothing at any stage. So the two")
    print(
        "  measurements that decide the whole fn1 reversal idea are (1) the cross-link maturation"
    )
    print("  state of brain perivascular fibronectin and (2) whether clearance recovers when it is")
    print("  lowered - neither has been done. Structural model; assumed 1/year rate constants.")


if __name__ == "__main__":
    main()
