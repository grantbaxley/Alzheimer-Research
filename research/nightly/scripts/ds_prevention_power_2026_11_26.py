"""How small could a clinical-endpoint prevention trial in Down syndrome be?
(night of 2026-11-26, repurposing lens, revisit of down-syndrome-condensed-window-trial).

In adults with Down syndrome the timing of Alzheimer's is predictable. In a population health
programme, the five-year chance of progressing from no symptoms to prodromal disease or dementia
was 21% from ages 40-44, 41% from 45-49 and 58% from 50 and over (Videla et al., JAMA Netw Open
2022, doi 10.1001/jamanetworkopen.2022.25573). This script converts those figures into a constant
yearly hazard, projects a three-year trial, and asks how many people per arm are needed to see a
given reduction in progression, compared with the numbers recruited by the trials now running
(about 58-60 per trial, amyloid primary endpoints).

Assumes a constant hazard within each age band and ignores deaths and drop-outs, which would
raise the numbers needed. Group-level arithmetic on published figures. Not medical advice.
"""

from __future__ import annotations

import numpy as np
from scipy import stats

FIVE_YEAR = {"40-44": 0.211, "45-49": 0.414, "50+": 0.575}
YEARS = 3


def three_year_risk(five_year: float) -> float:
    hazard = -np.log(1 - five_year) / 5
    return float(1 - np.exp(-hazard * YEARS))


def n_per_arm(p_control: float, reduction: float, power: float = 0.8) -> float:
    p_treated = p_control * (1 - reduction)
    z = stats.norm.ppf(0.975) + stats.norm.ppf(power)
    pbar = (p_control + p_treated) / 2
    num = (z * np.sqrt(2 * pbar * (1 - pbar))) ** 2
    return num / (p_control - p_treated) ** 2


def main() -> None:
    print("Three-year progression to symptomatic Alzheimer's, and people per arm for 80% power")
    print("(two-sided 5%), by age at entry and by the reduction a treatment achieves:\n")
    print(f"  {'age at entry':<14}{'3-yr risk':>10}{'30% cut':>10}{'50% cut':>10}{'70% cut':>10}")
    for band, five in FIVE_YEAR.items():
        p = three_year_risk(five)
        cells = "".join(f"{n_per_arm(p, r):>10.0f}" for r in (0.3, 0.5, 0.7))
        print(f"  {band:<14}{p:>10.0%}{cells}")
    mixed = np.mean([three_year_risk(FIVE_YEAR["45-49"]), three_year_risk(FIVE_YEAR["50+"])])
    print(
        f"\n  mixed 45-55 (average risk {mixed:.0%}): 50% cut needs {n_per_arm(mixed, 0.5):.0f}"
        " per arm"
    )
    print("\nReading. Because progression is so common after 45, a trial of about 100-150 people")
    print("per arm could see a halving of progression on a CLINICAL endpoint in three years -")
    print("a size that pooled trial-ready cohorts could reach. The trials now registered enrol")
    print("about 60 people and measure amyloid change, so they cannot answer the clinical")
    print("question. Constant hazards assumed; deaths and drop-outs ignored.")


if __name__ == "__main__":
    main()
