"""What effect must a 100-dollar-a-year intervention have to beat a 30,000-dollar drug? Little.

Reversal-biology night (2026-12-25), constraint "the idea must cost less than 100 dollars per person
per year". That constraint looks like a handicap. This asks what it actually costs in effect size.

An expensive therapy reaches only the people who can be diagnosed, confirmed by biomarker, and
infused or monitored - a small slice of those at risk. A cheap, safe intervention needs no diagnosis
and can reach most of the at-risk population. Cases averted scale with reach TIMES effect, so the
cheap arm trades effect size for reach, and the exchange rate is the whole question.

The model is deliberately plain arithmetic over a fixed horizon - no discounting, no competing
mortality, no disease progression model. It reports cases averted and cost per case averted for a
cheap/broad arm versus a dear/narrow arm, and solves for the crossover effect size at which the
cheap arm averts more cases.

This is a bound on what a cheap intervention would NEED, not a claim that any cheap intervention
delivers it. The honest kill sits at the bottom - reach multiplies efficacy, so if the true relative
risk reduction is zero, no amount of cheapness rescues it, and most cheap candidates' trials cannot
exclude zero. Illustrative inputs, not estimates of any real programme. Not medical advice.
"""

N_AT_RISK = 1_000_000  # people in the at-risk population
BASELINE_RISK = 0.15  # cases over the horizon with no intervention
HORIZON_YEARS = 10

COST_CHEAP = 100  # dollars per person per year (tonight's constraint)
COST_DEAR = 30_000  # dollars per person per year, roughly an antibody programme
REACH_CHEAP = 0.80  # no diagnosis needed, so most of the at-risk population
REACH_DEAR = 0.05  # needs diagnosis, biomarker confirmation, infusion capacity
RRR_DEAR = 0.27  # relative risk reduction of the expensive arm

RRR_CHEAP_GRID = (0.00, 0.01, 0.02, 0.05, 0.10)
REACH_CHEAP_GRID = (0.40, 0.60, 0.80)


def arm(reach, rrr, cost_per_year):
    treated = N_AT_RISK * reach
    averted = treated * BASELINE_RISK * rrr
    spend = treated * cost_per_year * HORIZON_YEARS
    per_case = spend / averted if averted > 0 else float("inf")
    return treated, averted, spend, per_case


def main():
    print("Cheap-and-broad versus dear-and-narrow, over a 10-year horizon")
    print(f"At-risk population {N_AT_RISK:,}; baseline risk {BASELINE_RISK:.0%}")
    print("=" * 78)
    t_d, a_d, s_d, p_d = arm(REACH_DEAR, RRR_DEAR, COST_DEAR)
    print(f"DEAR arm  - reach {REACH_DEAR:.0%} ({t_d:,.0f} people), RRR {RRR_DEAR:.0%}")
    print(f"  cases averted {a_d:,.0f} | spend ${s_d / 1e9:.1f}B | cost per case ${p_d:,.0f}")
    print("-" * 78)
    print(f"CHEAP arm - ${COST_CHEAP}/person/year")
    print(f"{'reach':>6} | {'RRR':>4} | {'averted':>10} | {'spend':>9} | {'per case':>12}")
    print("-" * 78)
    for reach in REACH_CHEAP_GRID:
        for rrr in RRR_CHEAP_GRID:
            _, a, s, p = arm(reach, rrr, COST_CHEAP)
            per = "never" if a == 0 else f"${p:,.0f}"
            print(f"{reach:>6.0%} | {rrr:>4.0%} | {a:>10,.0f} | ${s / 1e9:>8.2f}B | {per:>12}")
        cross = (REACH_DEAR / reach) * RRR_DEAR
        print(f"  -> crossover - the cheap arm averts more cases once RRR exceeds {cross:.2%}")
        print("-" * 78)
    print("Reading:")
    print("- The exchange rate favours the cheap arm. Reaching 80% instead of 5% is a")
    print("  16-fold reach advantage, so a cheap intervention needs only about a 1.7% relative")
    print("  risk reduction to avert MORE cases than a 27%-effective therapy that reaches 5%.")
    print("- Cost per case averted differs by orders of magnitude, because the cheap spend is")
    print("  spread over many people while the dear arm's is concentrated on few.")
    print("- So the under-100-dollar constraint is not the handicap it looks. It buys reach,")
    print("  and reach substitutes for effect size steeply. A cheap intervention can be almost")
    print("  unmeasurably weak per person and still matter more in aggregate.")
    print("- THE KILL, and it is decisive. Reach multiplies efficacy, it does not create it. At")
    print("  RRR exactly zero the cheap arm averts nothing at any reach or spend - it reads")
    print("  never. Most cheap candidates have trials that cannot exclude zero, and a 1.7%")
    print("  effect is far below what a realistic trial can detect, so the crossover is easy")
    print("  to clear in arithmetic and nearly impossible to DEMONSTRATE. That asymmetry,")
    print("  not the biology, is why cheap interventions stay unproven.")
    print("- Caveat - plain arithmetic, no discounting, no competing mortality, no adherence")
    print("  decay, and it ignores that a population-wide intervention incurs harms across")
    print("  everyone treated while benefiting few - where a cheap drug's safety decides it.")


if __name__ == "__main__":
    main()
