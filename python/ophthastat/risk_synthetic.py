"""Synthetic patients with a known link between baseline predictors and later slopes.

Predictors, visit patterns and noise are made up from rounded features of the cohort. No real
outcome is used. ``truth`` gives the coefficients that a correct analysis should recover.
"""

import zlib

import numpy as np
import pandas as pd
from scipy import stats

SHORT = ["age", "mtd", "psd"]


def scenario(settings: dict, name: str) -> dict:
    return settings["synthetic"]["base"] | settings["synthetic"]["scenarios"][name]


def _gamma(mean, sd):
    return stats.gamma((mean / sd) ** 2, scale=sd**2 / mean)


def draw_predictors(rng, patients: int, settings: dict) -> dict:
    """Arrays with one row per patient and one column per eye (right, left), in the units of the models."""
    d, unit = settings["synthetic"]["design"], settings["predictors"]
    own, between = d["mtd_psd_correlation"], d["between_eyes"]
    block = np.array([[1, own], [own, 1]])
    z = rng.multivariate_normal(np.zeros(4), np.kron([[1, between], [between, 1]], block), patients)
    uniform = np.clip(stats.norm.cdf(z), 1e-9, 1 - 1e-9)
    low, high = d["age"]["limits"]
    age = np.clip(rng.normal(d["age"]["mean"], d["age"]["sd"], patients), low, high)
    raw = {
        "baseline_age_years": np.column_stack([age, age]),
        "baseline_mtd_db": -2
        - _gamma(d["mtd"]["mean_below_limit"], d["mtd"]["sd"]).ppf(1 - uniform[:, [0, 2]]),
        "baseline_psd_db": d["psd"]["floor"]
        + _gamma(d["psd"]["mean_above_floor"], d["psd"]["sd"]).ppf(uniform[:, [1, 3]]),
    }
    return {unit[k]["short"]: (v - unit[k]["centre"]) / unit[k]["unit"] for k, v in raw.items()} | raw


def _signal(x: dict, s: dict):
    if s["shape"] == "curved":
        return -(x["mtd"] ** 2)
    return sum(s["direction"][k] * x[k] for k in SHORT)


def truth(settings: dict, name: str) -> dict:
    """Coefficients that give the predictors the stated share of the variance of true slopes."""
    s = scenario(settings, name)
    reference = _signal(draw_predictors(np.random.default_rng(1), 200_000, settings), s)
    scale = np.sqrt(s["signal"] / reference.var()) * s["slope_sd"]
    beta = {k: scale * s["direction"][k] if s["shape"] == "linear" else np.nan for k in SHORT}
    return beta | {"scale": scale, "centre": reference.mean(), "mean_slope": s["mean_slope"]}


def simulate(settings: dict, name: str, replicate: int, true: dict) -> pd.DataFrame:
    """One data set: training patients and new patients, one row per eye."""
    base, s = settings["synthetic"], scenario(settings, name)
    rng = np.random.default_rng([base["seed"], zlib.crc32(name.encode()), replicate])
    wanted = base["patients"] + base["new_patients"]
    n = int(wanted * 1.4) + 20  # some follow-ups will be too short
    x = draw_predictors(rng, n, settings)
    latent = true["mean_slope"] + true["scale"] * (_signal(x, s) - true["centre"])
    left = s["slope_sd"] ** 2 * (1 - s["signal"])
    patient_sd, eye_sd = np.sqrt(left * s["patient_share"]), np.sqrt(left * (1 - s["patient_share"]))
    patient = rng.normal(size=n) if not s["skewed"] else 1 - rng.exponential(size=n)
    slope = latent + patient_sd * patient[:, None] + rng.normal(0, eye_sd, (n, 2))

    d = base["design"]
    m, v = d["extra_exams"]["mean"], d["extra_exams"]["variance"]
    exams = 4 + rng.negative_binomial(m**2 / (v - m), m / v, n)
    last = exams.max()
    sd = s["noise_sd"] * np.exp(-s["noise_growth"] * (x["baseline_mtd_db"] + 6.7))
    day = rng.normal(size=(n, 1, last + 2)) * np.sqrt(s["noise_shared"])
    noise = sd[:, :, None] * (day + rng.normal(size=(n, 2, last + 2)) * np.sqrt(1 - s["noise_shared"]))
    level = x["baseline_mtd_db"] - noise[:, :, :2].mean(axis=2)  # the baseline is the mean of two noisy exams
    t, y = np.zeros((n, last)), np.zeros((n, 2, last))
    now = np.zeros(n)
    before, latest = level + noise[:, :, 0], level + noise[:, :, 1]
    limits = d["gap_limits_years"]  # as in the cohort; three times the real effect would run away
    link, gaps = d["phase2_timing"], rng.normal(d["log_gap"]["mean"], d["log_gap"]["sd"], (n, last))
    for k in range(last):
        pull = link["last_change"] * (latest - before) + link["last_mtd"] * (latest + 6.7)
        now = now + np.clip(np.exp(np.minimum(gaps[:, k] + s["timing"] * pull.mean(axis=1) / 5, 9)), *limits)
        t[:, k], before = now, latest
        latest = level + slope * now[:, None] + noise[:, :, k + 2]
        y[:, :, k] = latest
    seen = (np.arange(last) < exams[:, None]).astype(float)
    years = t[np.arange(n), exams - 1] - t[:, 0]
    centred = (t - (t * seen).sum(axis=1, keepdims=True) / exams[:, None]) * seen
    sxx = (centred**2).sum(axis=1)
    observed = (y * centred[:, None, :]).sum(axis=2) / sxx[:, None]

    keep = np.flatnonzero(years >= 2)[:wanted]
    if len(keep) < wanted:
        raise RuntimeError("too few synthetic patients with enough follow-up")
    both = rng.random(wanted) < base["two_eye_share"]
    eye = np.column_stack([np.ones(wanted, bool), both])
    who, side = np.nonzero(eye)
    p = keep[who]
    folds = np.empty(wanted, int)
    folds[: base["patients"]] = (
        rng.permutation(np.arange(base["patients"]) % settings["cross_validation"]["folds"]) + 1
    )
    folds[base["patients"] :] = 0
    out = pd.DataFrame(
        {
            "run": replicate,
            "set": np.where(who < base["patients"], "train", "new"),
            "patient_id": [f"S{i:04d}" for i in who],
            "eye_id": [f"S{i:04d}:{'RL'[j]}" for i, j in zip(who, side, strict=True)],
            "fold": folds[who],
            **{k: x[k][p, side] for k in SHORT},
            "y": observed[p, side],
            "true_slope": slope[p, side],
            "true_mean": latent[p, side],
            "sxx": sxx[p],
            "later_exams": exams[p],
            "later_years": years[p],
        }
    )
    out["fast"] = out.y < settings["outcome"]["fast_db_per_year"]
    return out
