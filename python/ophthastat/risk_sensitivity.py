"""H3's coefficients, intervals and R2 when slopes are noisy and a few patients are extreme.

H3 itself is not changed or tuned. Development patients and synthetic ones only.
"""

import copy

import numpy as np
import pandas as pd
from scipy import stats

from . import risk_synthetic
from .reliability import slope_reliability
from .risk_inputs import risk_settings
from .sensitivity_checks import Context
from .sensitivity_data import X, fit_h3

Z = stats.norm.ppf(0.975)
TERMS = ["intercept", *X]


def synthetic_settings(c: Context) -> dict:
    """Phase 5's generator with this phase's scenarios and its own random numbers."""
    s = copy.deepcopy(risk_settings(c.inputs.project))
    s["synthetic"]["seed"] = c.settings["run"]["seed"]
    s["synthetic"]["scenarios"] = {f"phase 7 {k}": v for k, v in c.settings["risk"]["scenarios"].items()}
    return s


def patient_rows(d) -> list[np.ndarray]:
    return list(d.groupby("patient_id").indices.values())


def resampled_fit(rng, d, rows) -> np.ndarray:
    """Coefficients after drawing patients. Every copy counts as another patient."""
    drawn = rng.integers(0, len(rows), len(rows))
    index = np.concatenate([rows[k] for k in drawn])
    copies = np.repeat(np.arange(len(drawn)), [len(rows[k]) for k in drawn])
    return fit_h3(d.iloc[index].assign(patient_id=copies))["beta"]


def _r2(y, mean, base, patient) -> float:
    e = pd.DataFrame({"p": patient, "e": (y - mean) ** 2, "b": (y - base) ** 2}).groupby("p").mean()
    return 1 - e.e.sum() / e.b.sum()


def coverage_block(c: Context, name: str, true: dict, first: int, count: int) -> list[dict]:
    """Three kinds of interval for each coefficient, and R2 against noisy and against true slopes."""
    s, rows = synthetic_settings(c), []
    r = c.settings["risk"]
    for k in range(first, first + count):
        d = risk_synthetic.simulate(s, f"phase 7 {name}", k, true)
        train, new = d[d.set == "train"].reset_index(drop=True), d[d.set == "new"]
        f = fit_h3(train)
        kinds = {"model": f["se"], "patient sandwich": f["robust"]}
        if k < r["bootstrap_datasets"]:
            rng, own = np.random.default_rng([c.settings["run"]["seed"], 13, k]), patient_rows(train)
            draws = np.array([resampled_fit(rng, train, own) for _ in range(r["resamples"])])
            kinds["patient bootstrap"] = draws.std(0, ddof=1)
        for j, term in enumerate(X, 1):
            for kind, se in kinds.items():
                gap = abs(f["beta"][j] - true[term])
                rows.append(
                    {
                        "scenario": name,
                        "replicate": k,
                        "term": term,
                        "interval": kind,
                        "truth": true[term],
                        "estimate": f["beta"][j],
                        "se": se[j],
                        "covered": gap <= Z * se[j],
                    }
                )
        mean = np.column_stack([np.ones(len(new)), new[X]]) @ f["beta"]
        base = train.groupby("patient_id").y.mean().mean()
        for kind, y in (("noisy slopes", new.y), ("true slopes", new.true_slope)):
            rows.append(
                {
                    "scenario": name,
                    "replicate": k,
                    "term": f"R2 against {kind}",
                    "estimate": _r2(y, mean, base, new.patient_id),
                }
            )
    return rows


def coefficients(c: Context) -> list[dict]:
    """H3 on development patients with the usual, the patient-clustered and the bootstrap interval."""
    d = c.inputs.main.risk.reset_index(drop=True)
    f, rows, own = fit_h3(d), [], patient_rows(d)
    rng = np.random.default_rng([c.settings["run"]["seed"], 14])
    draws = np.array([resampled_fit(rng, d, own) for _ in range(c.settings["run"]["weight_bootstrap"])])
    for j, term in enumerate(TERMS):
        b = f["beta"][j]
        for kind, se in (("model", f["se"][j]), ("patient sandwich", f["robust"][j])):
            rows.append(
                {
                    "term": term,
                    "interval": kind,
                    "estimate": b,
                    "se": se,
                    "low": b - Z * se,
                    "high": b + Z * se,
                }
            )
        low, high = np.quantile(draws[:, j], [0.025, 0.975])
        rows.append(
            {
                "term": term,
                "interval": "patient bootstrap",
                "estimate": b,
                "se": draws[:, j].std(ddof=1),
                "low": low,
                "high": high,
            }
        )
    return rows


def error_shares(c: Context) -> list[dict]:
    """How much of the squared error comes from a few patients, and what R2 is without them.

    The patients are found by their outcomes, so the R2 without them describes sensitivity. It is not an
    estimate of accuracy.
    """
    i, s = c.inputs, c.settings["risk"]
    d = i.h3_predictions(i.main.risk)
    p = (
        pd.DataFrame({"p": d.patient_id, "e": (d["mean"] - d.y) ** 2, "b": (d.base - d.y) ** 2})
        .groupby("p")
        .mean()
    )
    p = p.sort_values("b", ascending=False)
    rows = [{"analysis": "all patients", "share_of_error": 1.0} | i.r2(d)]
    for share in s["top_shares"]:
        n = int(np.ceil(share * len(p)))
        rest = d[~d.patient_id.isin(p.index[:n])]
        rows.append(
            {
                "analysis": f"without the {share:.0%} of patients with the largest errors",
                "share_of_error": p.b.iloc[:n].sum() / p.b.sum(),
            }
            | i.r2(rest)
        )
    low, high = d.y.quantile(s["winsorise"])
    clipped = i.main.risk.assign(y=i.main.risk.y.clip(low, high))
    rows.append(
        {"analysis": "slopes winsorised at the 1st and 99th percentile"} | i.r2(i.h3_predictions(clipped))
    )
    edges = [0.0, *s["followup_years"], np.inf]
    for a, b in zip(edges[:-1], edges[1:], strict=True):
        part = d[(d.later_years >= a) & (d.later_years < b)]
        if part.patient_id.nunique() >= 30:
            rows.append({"analysis": f"later follow-up {a:g} to {b:g} years"} | i.r2(part))
    for label, part in (
        ("baseline MTD above -4 dB", d[d.baseline_mtd_db > -4]),
        ("baseline MTD -4 dB or worse", d[d.baseline_mtd_db <= -4]),
    ):
        rows.append({"analysis": label} | i.r2(part))
    return rows


def ceiling(c: Context) -> list[dict]:
    """Reliability of the later slopes, the largest R2 that even a perfect predictor could show."""
    rows, d = [], c.inputs.main.risk
    noise = c.settings["validation"]["truth"]["residual_sd"]
    for name, s in c.settings["risk"]["slope_shapes"].items():
        for growth in (0.0, 0.05, 0.10):
            sd = noise * np.exp(-growth * (d.baseline_mtd_db - d.baseline_mtd_db.mean()))
            variance = float((sd**2 / d.sxx).mean())
            total = s["slope_sd"] ** 2
            rows.append(
                {
                    "slope_sd": s["slope_sd"],
                    "case": name,
                    "noise_growth": growth,
                    "median_reliability": float(np.median(slope_reliability(s["slope_sd"], sd, d.sxx))),
                    "largest_r2": total / (total + variance),
                }
            )
    return rows
