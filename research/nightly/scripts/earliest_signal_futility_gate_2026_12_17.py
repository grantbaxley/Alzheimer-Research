"""Retrospective test of a biomarker futility gate: does 'the marker moved' separate winners?

Earliest-signal night (2026-12-17), constraint "a testable prediction within 12 months". This is the
in-silico falsification the catalogue idea biomarker-futility-gate-platform asked for: tabulate, for
each major anti-amyloid and anti-tau arm, whether it moved a proximal biomarker (target engagement)
and whether it won on cognition, then ask whether a "marker moved" gate sorts winners from losers.

Two gate definitions are compared:
  - ENGAGEMENT gate: did ANY proximal marker move (free/total CSF tau, p-tau181, any amyloid drop)?
  - DISEASE-PROXIMAL gate: did a disease-proximal marker move - deep amyloid clearance toward
    amyloid-NEGATIVITY, tau-PET reduction, or plasma p-tau217 - not mere engagement?

And two ways to use a gate:
  - GO / graduate rule: keep (advance) an arm only if the gate is positive.
  - STOP / futility rule: drop an arm only if the gate is negative (fails to engage).

Arm classification is from the night's verified trial table (PMIDs in ARMS). WIN = robust cognitive
benefit; FAIL = no robust cognitive benefit. BIIB080/MAPTRx is excluded (no powered endpoint). This
models a trial-DESIGN property on published group-level results; it is not medical advice and says
nothing about any individual.
"""

# (name, outcome WIN/FAIL, engaged_any_marker, disease_proximal_marker_moved, PMID)
ARMS = [
    ("lecanemab", "WIN", True, True, "36449413"),  # deep amyloid clearance, p-tau217 down
    ("donanemab", "WIN", True, True, "37459141"),  # clearance to negativity, p-tau217 down
    ("aducanumab", "FAIL", True, False, "35542991"),  # amyloid down both trials; cognition split
    ("gantenerumab", "FAIL", True, False, "37966285"),  # shallow clearance, tau-PET unchanged
    ("solanezumab", "FAIL", False, False, "37458272"),  # no plaque clearance (amyloid rose)
    ("bapineuzumab", "FAIL", True, False, "24450891"),  # partial PIB/p-tau in APOE4 carriers
    ("gosuranemab", "FAIL", True, False, "38012285"),  # free N-terminal tau down; tau-PET not
    ("tilavonemab", "FAIL", True, False, "36730056"),  # N-terminal mAb (engagement class-expected)
    ("semorinemab", "FAIL", True, False, "37643887"),  # PD effects; isolated ADAS signal, negative
    ("zagotenemab", "FAIL", False, False, "38386949"),  # tau-PET unchanged, plasma p-tau rose
]


def confusion(gate_key):
    """Treat a positive gate as a GO prediction (this arm will win). Return TP, FP, FN, TN."""
    idx = {"engaged": 2, "proximal": 3}[gate_key]
    tp = fp = fn = tn = 0
    for arm in ARMS:
        win = arm[1] == "WIN"
        gate = arm[idx]
        if gate and win:
            tp += 1
        elif gate and not win:
            fp += 1
        elif not gate and win:
            fn += 1
        else:
            tn += 1
    return tp, fp, fn, tn


def report(label, gate_key):
    tp, fp, fn, tn = confusion(gate_key)
    sens = tp / (tp + fn) if (tp + fn) else float("nan")
    spec = tn / (tn + fp) if (tn + fp) else float("nan")
    print(f"{label}")
    print(
        f"    GO-rule (graduate if gate+): winners kept {tp}/{tp + fn}, "
        f"losers wrongly kept {fp}/{fp + tn}"
    )
    print(f"    sensitivity {sens:.2f}, specificity {spec:.2f}")


def main():
    n = len(ARMS)
    wins = sum(a[1] == "WIN" for a in ARMS)
    print("Retrospective biomarker futility-gate test")
    print("=" * 68)
    print(f"Arms: {n} ({wins} cognitive WIN, {n - wins} FAIL); BIIB080 excluded (no endpoint).")
    print("-" * 68)
    report("ENGAGEMENT gate (any proximal marker moved):", "engaged")
    print()
    report("DISEASE-PROXIMAL gate (amyloid-negativity / tau-PET / p-tau217):", "proximal")
    print("-" * 68)

    # STOP-rule view: dropping arms that FAIL to engage.
    dropped = [a[0] for a in ARMS if not a[2]]
    dropped_wins = [a[0] for a in ARMS if not a[2] and a[1] == "WIN"]
    print("STOP-rule using the ENGAGEMENT gate (drop arms that fail to engage):")
    print(f"    would drop: {dropped}")
    print(f"    winners wrongly dropped: {dropped_wins or 'none'}")
    print("-" * 68)
    print("Reading:")
    print("- As a GO/graduate rule the ENGAGEMENT gate is near-useless: it keeps both winners but")
    print("  also keeps most losers (specificity ~0.25) - gosuranemab lowered free N-terminal tau")
    print("  (p<1e-4) and failed; gantenerumab cleared amyloid and moved p-tau181, and failed.")
    print("- The DISEASE-PROXIMAL gate (deep amyloid clearance / tau-PET / p-tau217) separates the")
    print("  two winners from every loser on this set - so a GRADUATION biomarker must be disease-")
    print("  proximal, never engagement-only (free/total tau, p-tau181, a mere centiloid drop).")
    print("- As a STOP/futility rule even the engagement gate is safe: it drops only true non-")
    print("  engagers (solanezumab, zagotenemab), both real failures, and loses no winner.")
    print("- Verdict: target engagement is a good KILL switch, a bad GRADUATION criterion; and the")
    print("  cognitive endpoint is still required to graduate. Caveat: n=10 arms, outcomes are")
    print("  binarized, aducanumab is a contested post-hoc case, and this is retrospective.")


if __name__ == "__main__":
    main()
