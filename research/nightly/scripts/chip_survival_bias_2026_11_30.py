"""Can early deaths make a risk factor look protective against dementia?
(night of 2026-11-30, prevention-population lens, "immune system outside the brain" constraint).

People who carry clonal mutations in their blood-forming cells (clonal haematopoiesis, CHIP) have
been reported to develop Alzheimer's LESS often. They also die earlier, mostly of heart disease.
If the same hidden frailty raises both the risk of dying and the risk of dementia, early deaths
remove the frailest carriers first, and the carriers left at risk are unusually robust - which
can make a factor with NO effect on dementia look protective.

Synthetic cohort from age 70, followed 15 years:
    frailty Z (gamma, mean 1, variance VAR_Z) multiplies both hazards
    death hazard        = base_death * Z * (CHIP_DEATH_HR if carrier)
    dementia hazard     = base_dementia * Z**SHARE * (TRUE_HR if carrier), rising with age
The estimated "effect" of CHIP on dementia is the age-stratified (Mantel-Haenszel) ratio of
dementia incidence rates in carriers and non-carriers - what an age-time-scale cause-specific
analysis targets. (A crude ratio over the whole follow-up adds a second bias: carriers' surviving
person-time is younger, and dementia rises steeply with age.)

ASSUMED: base rates, frailty variance and how strongly frailty is shared are swept; CHIP raises
death by 1.4 to 2 times (roughly the size reported for cardiovascular death). Synthetic; shows how
large a spurious protection the mechanism can produce, not what any study found.
"""

from __future__ import annotations

import numpy as np

N, YEARS, DT = 400_000, 15.0, 0.25
BASE_DEATH, BASE_DEMENTIA, AGE_GROWTH = 0.03, 0.006, 0.12  # per year at 70; dementia rises ~12%/yr


def observed_ratio(rng, var_z, share, chip_death_hr, true_hr=1.0, prevalence=0.15):
    z = rng.gamma(1 / var_z, var_z, N)
    chip = rng.random(N) < prevalence
    alive, free = np.ones(N, bool), np.ones(N, bool)
    num = den = 0.0  # Mantel-Haenszel rate ratio, stratified by time since age 70
    for step in range(int(YEARS / DT)):
        t = step * DT
        at_risk = alive & free
        hd = BASE_DEATH * z * np.where(chip, chip_death_hr, 1.0)
        ha = BASE_DEMENTIA * np.exp(AGE_GROWTH * t) * z**share * np.where(chip, true_hr, 1.0)
        pt = [DT * (at_risk & (chip == g)).sum() for g in (0, 1)]
        dementia = at_risk & (rng.random(N) < 1 - np.exp(-ha * DT))
        death = alive & ~dementia & (rng.random(N) < 1 - np.exp(-hd * DT))
        ev = [(dementia & (chip == g)).sum() for g in (0, 1)]
        total = pt[0] + pt[1]
        if total > 0:
            num += ev[1] * pt[0] / total
            den += ev[0] * pt[1] / total
        free &= ~dementia
        alive &= ~death
    return num / den


def main() -> None:
    rng = np.random.default_rng(0)
    print("Observed dementia rate ratio, carriers vs non-carriers, when CHIP has NO effect on")
    print("dementia (true ratio 1.00). Frailty shared between death and dementia:\n")
    print(f"  {'frailty variance':<18}{'shared?':<10}{'death x1.4':>12}{'death x2.0':>12}")
    for var_z in (0.5, 1.0, 2.0):
        for share, label in ((0.0, "no"), (1.0, "fully")):
            cells = "".join(f"{observed_ratio(rng, var_z, share, hr):>12.2f}" for hr in (1.4, 2.0))
            print(f"  {var_z:<18}{label:<10}{cells}")
    print("\n  For comparison, a true protective effect of 0.80 with frailty variance 1, shared:")
    print(f"    observed {observed_ratio(rng, 1.0, 1.0, 2.0, true_hr=0.8):.2f}")
    print("\nReading. With age handled properly, early deaths cause no bias unless the same")
    print("frailty raises both death and dementia. If it does, losing the frailest carriers early")
    print("produces an apparent protection of about 2-19% here, depending on how much people vary")
    print("in frailty and how much CHIP raises death; and it adds to any real effect (a true 0.80")
    print("is observed as 0.70). A reported protection much larger than about 20% cannot be")
    print("explained by survival bias alone. Assumed parameters.")


if __name__ == "__main__":
    main()
