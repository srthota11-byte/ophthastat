"""Phase 0 feasibility arithmetic. Every input is either the GRAPE visit schedule
or a value taken from the literature; no outcome data are used and nothing here
is a study result. Writes audit/results/planning.json.

Usage: python audit/planning_calculations.py --raw data/raw
"""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.stats import norm

from audit_datasets import read_grape

Z80 = norm.ppf(0.975) + norm.ppf(0.80)
# Mean true MD slope in dB/year, Montesano 2024 (10.1167/tvst.13.4.15). Their model
# makes true slopes exponential, so the SD equals the absolute mean.
MEAN_SLOPE = 0.377
# Within-eye MD standard deviations: low, moderate, high from Chauhan 2008
# (10.1136/bjo.2007.135012); 1.97 is the clinical estimate in Montesano 2024.
RESIDUAL_SD = {"low": 0.5, "moderate": 1.0, "clinical_1.97": 1.97, "high": 2.0}


def slope_information(raw):
    _, follow, _ = read_grape(raw / "grape" / "VF and clinical information.xlsx")
    return follow.groupby(["subject", "eye"])["years"].apply(lambda t: ((t - t.mean()) ** 2).sum()).to_numpy()


def grape_slope_precision(sxx):
    out = {}
    for name, sd in RESIDUAL_SD.items():
        se = sd / np.sqrt(sxx)
        reliability = MEAN_SLOPE**2 / (MEAN_SLOPE**2 + se**2)
        out[name] = {"median_slope_se_db_per_year": round(float(np.median(se)), 2),
                     "median_slope_detectable_at_80pct_power": round(float(np.median(se) * Z80), 2),
                     "median_reliability_of_single_eye_slope": round(float(np.median(reliability)), 2)}
    return out


def riley_shrinkage(n, events, nagelkerke=0.15, shrinkage=0.9):
    """Most candidate parameters allowed by Riley's shrinkage criterion (10.1136/bmj.m441)."""
    p = events / n
    r2_max = 1 - np.exp(2 * (p * np.log(p) + (1 - p) * np.log(1 - p)))
    r2 = nagelkerke * r2_max
    return round(float(n * (shrinkage - 1) * np.log(1 - r2 / shrinkage)), 1)


def auc_half_width(auc, events, nonevents):
    """95% half-width, Hanley-McNeil variance, treating observations as independent."""
    q1, q2 = auc / (2 - auc), 2 * auc**2 / (1 + auc)
    v = (auc * (1 - auc) + (events - 1) * (q1 - auc**2) + (nonevents - 1) * (q2 - auc**2)) / (events * nonevents)
    return round(float(1.96 * np.sqrt(v)), 2)


def per_arm(times, sd, effect, mean=MEAN_SLOPE, slope_sd=MEAN_SLOPE):
    """Two-sample comparison of slopes, one eye per patient, no dropout, a
    proportional effect that shrinks the treated mean and SD alike."""
    t = np.asarray(times, float)
    noise = sd**2 / ((t - t.mean()) ** 2).sum()
    var = slope_sd**2 * (1 + (1 - effect) ** 2) + 2 * noise
    return int(np.ceil(Z80**2 * var / (effect * mean) ** 2))


def main(raw):
    sxx = slope_information(raw)
    even = np.arange(0, 2.01, 0.25)
    clustered = [0] * 3 + [0.5, 1.0, 1.5] + [2.0] * 3
    result = {
        "note": "Planning arithmetic from literature values and GRAPE visit times. Hypothetical effects. Not results.",
        "grape_slope_precision": grape_slope_precision(sxx),
        "candidate_parameters_supported": {
            f"{k} ({e}/{n})": riley_shrinkage(n, e) for k, e, n in
            [("GRAPE PLR2", 40, 263), ("GRAPE MD", 27, 263), ("GRAPE PLR3", 14, 263),
             ("Harvard MD", 44, 500), ("Harvard TD pointwise", 47, 500), ("Harvard MD fast", 10, 500)]},
        "auc_0.75_95ci_half_width": {
            "GRAPE PLR2 all eyes": auc_half_width(.75, 40, 223), "GRAPE PLR3 all eyes": auc_half_width(.75, 14, 249),
            "Harvard MD released test split": auc_half_width(.75, 18, 182),
            "Harvard MD all labelled": auc_half_width(.75, 44, 456)},
        "majority_class_accuracy_grape": {"plr2": round(223 / 263, 3), "plr3": round(249 / 263, 3), "md": round(236 / 263, 3)},
        "hypothetical_trial_per_arm_80pct_power_30pct_effect": {
            sched: {str(sd): per_arm(t, sd, 0.3) for sd in (0.0, 1.0, 1.97)}
            for sched, t in (("9 visits evenly spaced over 2 years", even), ("9 tests clustered at the ends of 2 years", clustered))},
    }
    target = Path(__file__).parent / "results" / "planning.json"
    target.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, default=Path("data/raw"))
    main(ap.parse_args().raw)
