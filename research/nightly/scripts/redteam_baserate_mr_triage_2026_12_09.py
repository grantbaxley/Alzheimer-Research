"""Red-team the flagship by the base rate: what does the cheap MR triage actually buy for FN1?
(night of 2026-12-09, red-team lens "try to kill the best idea", constraint "signal in 10 years of
failed results"; revisit of target-the-leverage-node-not-the-root handled in the log.)

The catalogue's flagship is "lowering fibronectin (FN1) at the blood-brain barrier could REVERSE
Alzheimer's" - an idea with observational/one-paper support and a proposed cheap open-data
Mendelian-randomization (MR) triage before any expensive animal experiment. The red-team question:
starting from the HISTORICAL BASE RATE for this kind of idea (observational/genetic-support AD
target -> actually causal and drug-modifiable with benefit), which is low, what is the idea's
probability of a real target after a positive vs null MR, and is running the MR first worth it?

Bayesian diagnostic model. Treat the MR as a test for "FN1 is causal for AD".
    P(real | MR+) = sens*prior / (sens*prior + (1-spec)*(1-prior))
    P(real | MR-) = (1-sens)*prior / ((1-sens)*prior + spec*(1-prior))
Two honest wrinkles the red-team must keep:
  - MR tests LIFELONG genetic exposure, not LATE therapeutic reversal, so its sensitivity for a true
    *reversal* target is lower than for a true *causal* target (a reversal effect can exist with a
    null lifelong-MR). We model both.
  - A low prior means even a positive MR leaves the idea more-likely-false-than-true, and a null MR
    is a strong (but, for reversal, not total) kill.

Value of information: per 100 ideas like FN1, MR-first runs the expensive experiment only on MR+
ideas, trading a few missed true targets for a large cut in expensive experiments.

Illustrative decision model with assumed, clearly-labelled inputs (AD trial base rates, MR test
properties); not fit to data, and not a claim about any real person or drug. Not medical advice.
"""

from __future__ import annotations

# Historical base rates (public, approximate): overall AD clinical-trial success is ~2%; candidates
# with only observational/epi support fail often (e.g. semaglutide EVOKE null). Prior that this
# kind of idea is a real, drug-modifiable causal target:
PRIORS = {"pessimistic 0.02": 0.02, "central 0.05": 0.05, "generous 0.10": 0.10}

# MR as a test for a truly CAUSAL target (well-powered cis-MR + coloc):
SENS_CAUSAL = 0.80  # detects a true lifelong causal effect if powered
SPEC = 0.90  # a well-powered null correctly clears a non-causal target (pleiotropy costs some spec)
# MR as a test for a true late-REVERSAL target (lower: MR misses stage-specific/late effects):
SENS_REVERSAL = 0.50


def posteriors(prior, sens, spec):
    p_pos = sens * prior + (1 - spec) * (1 - prior)
    p_neg = (1 - sens) * prior + spec * (1 - prior)
    post_pos = sens * prior / p_pos
    post_neg = (1 - sens) * prior / p_neg
    return p_pos, post_pos, post_neg


def main() -> None:
    print("Red-team by the base rate: posterior that FN1 is a real target after the MR triage.\n")
    print(f"MR as test for a CAUSAL target: sens={SENS_CAUSAL}, spec={SPEC}.")
    print(f"{'prior':<18}{'P(MR+)':>10}{'P(real|MR+)':>14}{'P(real|MR-)':>14}")
    for label, prior in PRIORS.items():
        p_pos, post_pos, post_neg = posteriors(prior, SENS_CAUSAL, SPEC)
        print(f"{label:<18}{p_pos:>10.3f}{post_pos:>14.3f}{post_neg:>14.3f}")

    print(f"\nSame, but MR as test for a true REVERSAL target (sens={SENS_REVERSAL}; MR misses")
    print("late effects, so a null MR is a weaker kill for the reversal claim specifically):")
    print(f"{'prior':<18}{'P(MR+)':>10}{'P(rev|MR+)':>14}{'P(rev|MR-)':>14}")
    for label, prior in PRIORS.items():
        p_pos, post_pos, post_neg = posteriors(prior, SENS_REVERSAL, SPEC)
        print(f"{label:<18}{p_pos:>10.3f}{post_pos:>14.3f}{post_neg:>14.3f}")

    print("\nValue of information - per 100 ideas like FN1 (central prior 0.05, causal test):")
    prior = 0.05
    p_pos, post_pos, post_neg = posteriors(prior, SENS_CAUSAL, SPEC)
    true_targets = 100 * prior
    experiments_mr_first = 100 * p_pos
    true_kept = 100 * SENS_CAUSAL * prior
    true_missed = true_targets - true_kept
    fold = 100 / experiments_mr_first
    print(f"  ~{true_targets:.0f} of the 100 are real targets.")
    print("  Experiment-first: 100 expensive experiments to find them.")
    print(f"  MR-first: ~{experiments_mr_first:.0f} expensive experiments (only MR+), keeping")
    print(f"    ~{true_kept:.1f} of ~{true_targets:.0f} targets, missing ~{true_missed:.1f}.")
    print(f"  So the cheap MR cuts expensive experiments ~{fold:.1f}-fold at the cost of")
    print(f"  ~{true_missed:.1f} missed real target per 100 ideas - a good trade when the")
    print("  prior is low and the experiment is dear.")

    print("\nReading (red-team verdict):")
    print("- The base rate is the enemy. At a 5% prior, even a POSITIVE MR leaves FN1 ~30% likely")
    print("  real (causal test) - better, but still more-likely-false-than-true; a positive MR")
    print("  justifies the next experiment, it does not vindicate the idea.")
    print("- A NULL MR drives the causal posterior to ~1%, so as a KILL gate the MR is excellent.")
    print("  But for the REVERSAL claim specifically, MR sensitivity is low, so a null MR only")
    print("  deprioritises (posterior ~2-3%), it does not fully exclude a late-reversal effect.")
    print("- The rational order stands: run the cheap MR first. Its main value is KILLING, not")
    print("  confirming - which is exactly what a red-team night wants from it.")
    print("Illustrative Bayesian decision model; assumed inputs, not fit to data.")


if __name__ == "__main__":
    main()
