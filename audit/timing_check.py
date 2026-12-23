"""Phase 0 timing check on made-up data. It measures run time only; the numbers
it simulates are synthetic and are not study results. Needs statsmodels.

Usage: python audit/timing_check.py
"""
import time

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf


def null_trials(trials=10_000, per_arm=500, seed=1):
    """Two-stage slope comparison with no treatment effect; returns the rejection rate."""
    rng = np.random.default_rng(seed)
    t = np.arange(0, 2.01, 0.25)
    t -= t.mean()
    rejected = 0
    for _ in range(trials):
        slope = -rng.exponential(0.377, (2, per_arm))
        y = slope[..., None] * t + rng.normal(0, 1, (2, per_arm, t.size))
        fitted = (y * t).sum(-1) / (t**2).sum()
        se = np.sqrt((fitted.var(1, ddof=1) / per_arm).sum())
        rejected += abs(fitted[0].mean() - fitted[1].mean()) / se > 1.96
    return rejected / trials


def nested_data(patients=1000, visits=5, seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    for p in range(patients):
        level, slope = rng.normal(0, 4), rng.normal(0, 0.3)
        for eye in range(2):
            eye_level, eye_slope = rng.normal(0, 2), rng.normal(0, 0.2)
            for t in np.sort(rng.uniform(0, 5, visits)):
                rows.append((p, f"{p}_{eye}", t, -6 + level + eye_level + (-0.4 + slope + eye_slope) * t + rng.normal()))
    return pd.DataFrame(rows, columns=["patient", "eye", "t", "y"])


if __name__ == "__main__":
    start = time.perf_counter()
    rate = null_trials()
    print(f"10,000 null trials: {time.perf_counter() - start:.1f} s, rejection rate {rate:.4f}")
    data = nested_data()
    start = time.perf_counter()
    fit = smf.mixedlm("y ~ t", data, groups="patient", re_formula="~t",
                      vc_formula={"eye": "0 + C(eye)", "eye_t": "0 + C(eye):t"}).fit(method="lbfgs")
    print(f"nested mixed model on {len(data):,} rows: {time.perf_counter() - start:.1f} s, converged={fit.converged}")
