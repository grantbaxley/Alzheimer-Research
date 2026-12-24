"""If nearly everyone has the earliest lesion, how much can it explain? A prevalence bound.

Causal-chain night (2026-12-24), constraint "look at the earliest region affected (entorhinal
cortex, locus coeruleus) and ask why there".

The locus coeruleus is the earliest site of abnormal tau, and in autopsy series pretangle tau is
close to universal in young adults - one series found it in 38 of 42 brains aged 4-29, nearly all
with no amyloid at all. The standard reading is that this makes the LC the origin of the disease.
But a lesion that almost everyone carries by age 30 cannot by itself explain a disease that most
people never get, and the originating authors were explicit that their conclusion depends on an
assumption they could not test - that pretangles neither regress nor stay transient. Post-mortem
material cannot measure progression within a person, so the conversion rate has never been observed.

This is just arithmetic, but the arithmetic is the point. If the pretangle is NECESSARY for AD, then
P(AD | pretangle) = lifetime risk / pretangle prevalence. The table reports that rate and
its complement - the share who must never convert - across plausible inputs. It then asks
how strong a second gating factor would have to be to account for the gap.

Nothing here is evidence about any individual, and the inputs are illustrative published aggregates,
not a measurement. The output is a bound on explanatory power, not an estimate of anyone's risk.
"""

PREVALENCE = (0.70, 0.80, 0.90)  # LC pretangle prevalence by early adulthood
LIFETIME_RISK = (0.10, 0.15, 0.20)  # illustrative lifetime AD risk
GATE_PREVALENCE = (0.10, 0.25, 0.50)  # how common a hypothetical second gating factor is


def main():
    print("How much can a near-universal earliest lesion explain?")
    print("=" * 72)
    print("Assuming the LC pretangle is NECESSARY for AD (the ordering claim):")
    print(f"{'prevalence':>11} | {'risk':>6} | {'P(AD|pretangle)':>15} | {'never convert':>13}")
    print("-" * 72)
    for p in PREVALENCE:
        for r in LIFETIME_RISK:
            conv = r / p
            print(f"{p:>11.0%} | {r:>6.0%} | {conv:>15.0%} | {1 - conv:>13.0%}")
        print("-" * 72)
    print("If conversion additionally requires a second gating factor of prevalence q,")
    print("its penetrance must be P(AD|pretangle) / q to reproduce the same lifetime risk:")
    print(f"{'P(AD|pretangle)':>15} | {'gate prev q':>11} | {'needed penetrance':>18}")
    print("-" * 72)
    for conv in (0.11, 0.17, 0.22):
        for q in GATE_PREVALENCE:
            need = conv / q
            flag = "  <- impossible (>1)" if need > 1 else ""
            print(f"{conv:>15.0%} | {q:>11.0%} | {need:>17.0%}{flag}")
        print("-" * 72)
    print("Reading:")
    print("- Across every plausible input, 71-89% of people carrying the earliest lesion never")
    print("  develop the disease. The LC pretangle is at best a weak marker of eventual AD.")
    print("- So the pretangle cannot be the explanation of WHO gets AD, even if the ordering")
    print("  claim is entirely correct. Being first in time is not the same as being causal,")
    print("  and 'why there' is a different question from 'why them'.")
    print("- A second gating factor has to be either common with modest penetrance or rare with")
    print("  high penetrance; a rare gate (10%) would need penetrance above 100% to carry the")
    print("  whole load, which rules that combination out. The gate is probably common.")
    print("- The causal action therefore sits in whatever GATES conversion, not in the origin")
    print("  lesion - which is where the leverage should be sought.")
    print("- Caveat - this assumes the pretangle is necessary, treats published prevalence and")
    print("  lifetime risk as fixed, and ignores competing mortality, which would raise the")
    print("  non-conversion share further. If pretangles regress, every figure here is a")
    print("  lower bound on non-conversion. Nobody has measured the regression rate.")


if __name__ == "__main__":
    main()
