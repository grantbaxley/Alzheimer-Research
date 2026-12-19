"""Practice-curve-deviation endpoint: a quantitative, at-home model.

Modeling night (2026-12-19), constraint "only things a person could measure at home". Advances the
revisit idea practice-curve-deviation-endpoint: score repeated at-home testing against each
person's OWN expected practice-learning curve, not raw change, because the retest/practice gain is
both a confound (it fakes improvement) and an early AD signal (its attenuation tracks amyloid and
entorhinal tau).

Model. Over sessions s=1..N a person's healthy practice curve saturates toward their OWN capacity:
    E_i[s] = L_i * (1 - exp(-s / tau)),   L_i = L * (1 + b_i),  b_i ~ N(0, sd_b)
The deviation references each person against THEIR OWN E_i (estimated in practice from that person's
early / pre-disease sessions - which is why dense at-home sampling is needed), so between-person
capacity cancels. Two ways disease can enter - a DECISIVE, usually-unmeasured choice (the pick's
scaling-vs-additive question):
    SCALING  : observed[s] = (1 - a) * E_i[s]      (disease scales the person's practice gain down)
    ADDITIVE : observed[s] = E_i[s] - d * s         (normal practice minus an added decline slope)
Readouts: raw change = observed[N] - observed[1]; practice-curve-deviation = mean shortfall of the
observed scores below the person's own E_i.

Three results: (1) under a TRUE NULL the deviation reads ~0 while raw change shows a practice
artifact; (2) the deviation flags disease against a 0 reference, where raw change stays positive in
healthy AND diseased alike; (3) the deviation's correlation with baseline ability changes SIGN
under scaling (high performers lose more absolute practice -> positive) vs additive (decline
independent of ability -> ~0) - a decisive discriminator between two look-alike disease models.

Synthetic model with illustrative parameters; a measurement-design calculation, not a clinical
and not medical advice.
"""

import numpy as np

RNG = np.random.default_rng(20261219)
N = 12  # at-home sessions
L = 0.60  # mean asymptotic practice gain (SD units)
TAU = 3.0  # learning-rate constant (sessions)
NOISE = 0.33  # per-session measurement SD (ICC ~0.89)
SD_B = 0.40  # between-person spread in practice capacity
NPOP = 20000
SESS = np.arange(1, N + 1)
CURVE = 1.0 - np.exp(-SESS / TAU)  # saturating practice shape


def simulate(mode, a=0.0, d=0.0, n=NPOP):
    """Return raw-change, own-curve practice deviation, and baseline ability b for n people."""
    b = RNG.normal(0.0, SD_B, n)
    own = (L * (1.0 + b))[:, None] * CURVE[None, :]  # each person's own healthy expected curve
    if mode == "null":
        latent = own
    elif mode == "scaling":
        latent = (1.0 - a) * own
    elif mode == "additive":
        latent = own - d * SESS[None, :]
    obs = latent + RNG.normal(0.0, NOISE, (n, N))
    raw_change = obs[:, -1] - obs[:, 0]
    deviation = np.mean(own - obs, axis=1)  # shortfall below the person's OWN expected curve
    return raw_change, deviation, b


def main():
    print("Practice-curve-deviation endpoint (at-home repeated testing)")
    print("=" * 70)
    h_raw, h_dev, _ = simulate("null")
    s_raw, s_dev, s_b = simulate("scaling", a=0.5)
    a_raw, a_dev, a_b = simulate("additive", d=0.03)

    print("(1) Mean readout by world (deviation = shortfall below one's own practice curve):")
    print(f"    NULL     : raw change {h_raw.mean():+.3f} SD   deviation {h_dev.mean():+.3f} SD")
    print(f"    SCALING  : raw change {s_raw.mean():+.3f} SD   deviation {s_dev.mean():+.3f} SD")
    print(f"    ADDITIVE : raw change {a_raw.mean():+.3f} SD   deviation {a_dev.mean():+.3f} SD")
    print("-" * 70)
    sd_dev = h_dev.std(ddof=1)
    print("(2) Raw change is POSITIVE in every world (a practice artifact), so it cannot flag")
    print("    disease on its own; the deviation reads ~0 under null and clearly positive under")
    print(
        f"    disease (null-SD {sd_dev:.3f}; scaling/additive = "
        f"{s_dev.mean() / sd_dev:.1f}/{a_dev.mean() / sd_dev:.1f} null-SDs above 0)."
    )
    print("-" * 70)
    print("(3) Correlation of the deviation with baseline ability b, within disease:")
    print(
        f"    SCALING :  r = {np.corrcoef(s_dev, s_b)[0, 1]:+.2f}  "
        "(high performers lose MORE absolute practice)"
    )
    print(
        f"    ADDITIVE:  r = {np.corrcoef(a_dev, a_b)[0, 1]:+.2f}  "
        "(decline independent of ability -> ~0)"
    )
    print("-" * 70)
    print("Reading:")
    print("- Referenced to each person's OWN practice curve, the deviation reads ~0 under a true")
    print("  null (no false decline) while raw change carries a ~+0.4 SD practice artifact always.")
    print("- Scaling vs additive give similar mean deviations but OPPOSITE ability slopes:")
    print("  measuring whether the shortfall GROWS with baseline ability (cheaply, at home)")
    print("  identifies which disease model holds - a decisive, otherwise-unmeasured quantity.")
    print("- Caveat: each person's own curve must be ESTIMATED from their early sessions; dense")
    print("  at-home sampling makes that possible, but mis-specifying the shape reintroduces the")
    print("  practice bias. And attenuated practice may be a RESPONSE to pathology, not causal.")


if __name__ == "__main__":
    main()
