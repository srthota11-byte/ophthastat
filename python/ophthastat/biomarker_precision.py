"""Expected precision of E1, from ASSUMED variances. No visual field value is read."""

import math

import numpy as np
import pandas as pd
from scipy.stats import norm

COVARIATES = ["rnfl", "age", "iop"]


def standard_error(design, residual_sd, slope_sd, between_eye_share, intercept_sd) -> float:
    """SE of the RNFL-by-time coefficient with age and IOP in the model and variances known.

    ``design`` has one row per exam: patient_id, eye_id, t and the scaled baseline covariates.
    ``between_eye_share`` is the part of the intercept and slope variance shared by both eyes.
    """
    information = 0.0
    for _, d in design.groupby("patient_id", sort=False):
        t = d.t.to_numpy()
        main = np.column_stack([np.ones(len(d)), d[COVARIATES].to_numpy()])
        x = np.column_stack([main, main * t[:, None]])
        same = d.eye_id.to_numpy()[:, None] == d.eye_id.to_numpy()[None]
        shared = between_eye_share + (1 - between_eye_share) * same
        v = shared * (intercept_sd**2 + slope_sd**2 * np.outer(t, t)) + residual_sd**2 * np.eye(len(d))
        information = information + x.T @ np.linalg.solve(v, x)
    return math.sqrt(np.linalg.inv(information)[5, 5])


def precision_table(design, settings) -> pd.DataFrame:
    """One factor varied at a time, plus the grid of noise and slope spread."""
    rule, reference = settings["precision"], settings["reference_size"]
    factors = ["residual_sd", "slope_sd", "between_eye_share", "followup_multiplier", "rnfl_sd_multiplier"]
    cases = [("base", rule["base"])]
    cases += [(f, rule["base"] | {f: v}) for f in factors for v in rule[f] if v != rule["base"][f]]
    cases += [("residual_sd and slope_sd", rule["base"] | {"residual_sd": r, "slope_sd": s})
              for r in rule["residual_sd"] for s in rule["slope_sd"]
              if r != rule["base"]["residual_sd"] and s != rule["base"]["slope_sd"]]  # fmt: skip
    rows = []
    for varied, c in cases:
        d = design.assign(t=design.t * c["followup_multiplier"], rnfl=design.rnfl * c["rnfl_sd_multiplier"])
        se = standard_error(d, c["residual_sd"], c["slope_sd"], c["between_eye_share"], rule["intercept_sd"])
        z = norm.ppf(0.975)
        power = norm.sf(z - reference / se) + norm.cdf(-z - reference / se)
        rows.append({"varied": varied, **{f: c[f] for f in factors}, "se": se, "interval_width": 2 * z * se,
                     "smallest_with_80_percent_power": (z + norm.ppf(0.8)) * se,
                     "power_at_reference_size": power})  # fmt: skip
    return pd.DataFrame(rows)
