"""Rebuilding memory as a reliability problem: a k-out-of-N redundancy model of the reversal window.
(night of 2026-12-07, reversal-biology lens "Rebuilding - synapses, circuits, cells", engineering
constraint "feedback loops, failure modes, redundancy"; the ace-inhibitor revisit is in the log.)

Engineering framing. A memory ensemble (engram) is stored REDUNDANTLY across N synaptic "votes".
Reading the memory is a quorum/threshold operation: recall succeeds when at least k of the N votes
fire together. Two things can break it, and they are different failure modes:

  - STRUCTURE (s): the fraction of the N synapses that still physically exist. Losing synapses is a
    structural failure; restoring recall then needs REBUILDING synapses.
  - GAIN (p): the probability a surviving synapse actually fires on a retrieval cue (cholinergic
    tone, excitability, cue match). Low gain is a RETRIEVAL/ACCESS failure with the hardware intact
    ("silenced-but-alive"); restoring recall then needs only turning the gain back up.

A quorum readout of redundant parts is a k-out-of-N reliability system, so recall probability is
    R(s, p) = P[ Binomial(round(s*N), p) >= k ].
This script asks three engineering questions:
  1. How does recall degrade as synapses are lost - gracefully, or off a cliff? (redundancy ->
     graceful-then-catastrophic.)
  2. Free recall vs recognition: model recognition as a LOWER quorum k. Does the recall-recognition
     gap track the "silenced-but-alive" reserve, giving a staging readout?
  3. The reversal window: from a given damaged state, how much GAIN restore recovers recall, and
     below what surviving-synapse fraction does no feasible gain restore it, so only structural
     rebuilding can?

This is a STRUCTURAL / illustrative reliability model to reason about failure modes and a reversal
window. It is not fit to patient data and makes no quantitative claim about any real brain, drug or
person. Not medical advice.
"""

from __future__ import annotations

from scipy.stats import binom

N = 100  # redundant synaptic "votes" encoding one ensemble (scale is arbitrary)
K_RECALL = 40  # quorum for effortful free recall (demanding readout)
K_RECOG = 18  # quorum for recognition / cued retrieval (easier readout)
P_HEALTHY = 0.75  # per-synapse retrieval gain, healthy
P_LOWGAIN = 0.45  # reduced gain: early "access" failure with synapses still present
TARGET = 0.80  # recall probability we call "functional"


def recall(s, p, k):
    """P[at least k of round(s*N) surviving synapses fire], s,p in [0,1]."""
    n_alive = int(round(s * N))
    if n_alive < k:
        return 0.0  # fewer survivors than the quorum: unreadable regardless of gain
    return float(binom.sf(k - 1, n_alive, p))


def min_gain_to_target(s, k, target=TARGET):
    """Smallest per-synapse gain p that restores recall to target at surviving fraction s."""
    if recall(s, 1.0, k) < target:
        return None  # even perfect gain cannot reach target: structure is the limit
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if recall(s, mid, k) >= target:
            hi = mid
        else:
            lo = mid
    return hi


def min_structure_to_target(p, k, target=TARGET):
    """Smallest surviving fraction s that reaches target at fixed gain p (the rebuild floor)."""
    for i in range(N + 1):
        s = i / N
        if recall(s, p, k) >= target:
            return s
    return None


def main() -> None:
    print(f"k-out-of-N redundancy model of memory recall. N={N} votes; free-recall")
    print(f"quorum k={K_RECALL}, recognition k={K_RECOG}. R(s,p)=P[Binom(round(s*N),p)>=k].\n")

    print("1) Graceful-then-catastrophic: recall vs surviving-synapse fraction s.")
    print(f"   (healthy gain p={P_HEALTHY:.2f} vs reduced p={P_LOWGAIN:.2f}, free-recall quorum)\n")
    print(f"   {'s':<8} {'R healthy':<14} {'R low-gain':<14}")
    for s in (1.0, 0.9, 0.8, 0.7, 0.6, 0.55, 0.5, 0.45, 0.4, 0.3):
        rh = recall(s, P_HEALTHY, K_RECALL)
        rl = recall(s, P_LOWGAIN, K_RECALL)
        print(f"   {s:<8.2f} {rh:<14.3f} {rl:<14.3f}")

    print(f"\n2) Access vs store: free recall (k={K_RECALL}) vs recognition (k={K_RECOG}).")
    print("   The recall-recognition GAP is the silenced-but-alive reserve - a staging readout.\n")
    print(f"   {'s':<8} {'free recall':<14} {'recognition':<14} {'gap':<12}")
    for s in (1.0, 0.8, 0.6, 0.5, 0.45, 0.4, 0.35, 0.3, 0.25, 0.2):
        fr = recall(s, P_HEALTHY, K_RECALL)
        rc = recall(s, P_HEALTHY, K_RECOG)
        print(f"   {s:<8.2f} {fr:<14.3f} {rc:<14.3f} {rc - fr:<12.3f}")

    print(f"\n3) The reversal window (free-recall quorum, target R>={TARGET:.2f}):")
    print("   from a damaged state, can GAIN alone recover recall, or is rebuild forced?\n")
    print(f"   {'s':<10} {'min gain p to target':<22} {'verdict':<22}")
    for s in (0.9, 0.8, 0.7, 0.6, 0.55, 0.5, 0.45, 0.4):
        g = min_gain_to_target(s, K_RECALL)
        if g is None:
            verdict, gtxt = "gain CANNOT; must rebuild", "-"
        else:
            verdict = "access lever suffices" if g <= P_HEALTHY else "needs supra-healthy gain"
            gtxt = f"{g:.3f}"
        print(f"   {s:<10.2f} {gtxt:<22} {verdict:<22}")

    floor_hi = min_structure_to_target(P_HEALTHY, K_RECALL)
    floor_lo = min_structure_to_target(P_LOWGAIN, K_RECALL)
    hard = K_RECALL / N
    print(f"\n   Rebuild floor (free recall): healthy gain needs s>={floor_hi:.2f};")
    print(f"   low gain needs s>={floor_lo:.2f}.")
    print(f"   Hard quorum floor: with s<{hard:.2f} fewer synapses survive than quorum k, so no")
    print("   gain and no cue can read the memory - the store itself is gone. Between that floor")
    print("   and the cliff is the reversible window where restoring gain (access), not synapses,")
    print("   recovers recall; the recall-recognition gap estimates how much window remains.")

    print("\nReading (engineer's view):")
    print("- Redundancy buys graceful degradation then a cliff: recall holds near-normal while")
    print("  synapses are lost, then collapses over a narrow band - so a normal test is NOT proof")
    print("  of an intact store, and the collapse is late and fast. Measure reserve pre-cliff.")
    print("- Two failure modes need two fixes. Low gain with synapses intact is an ACCESS")
    print("  failure that a feedback (closed-loop) gain restore reverses; synapse loss past the")
    print("  quorum is a STORE failure that only rebuilding reverses - and below the hard quorum")
    print("  floor, rebuilding generic synapses cannot restore the specific lost memory, only the")
    print("  capacity to form new ones.")
    print("- The recall-recognition gap is a cheap human-facing proxy for silenced-but-alive")
    print("  and should widen, then close, as disease crosses the window - testable vs SV2A-PET.")
    print("Structural reliability illustration only; parameters are assumed, not fit to data.")


if __name__ == "__main__":
    main()
