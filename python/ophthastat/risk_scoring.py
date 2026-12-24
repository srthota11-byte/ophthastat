"""Patient-weighted scores for later slopes and fast progression, with patient-level intervals.

Each score is a function of weighted averages over patients. A bootstrap resample is a set of
patient counts, so both eyes of a patient always enter or leave together.
"""

import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import expit, logit

from .risk_benchmarks import patient_weights

CHUNK = 250


class Resampler:
    """Patient counts of every resample (rows) and the matching weight of every eye."""

    def __init__(self, patients, resamples: int, seed: int):
        names, self.index = np.unique(np.asarray(patients), return_inverse=True)
        self.patients, self.eye = len(names), patient_weights(patients)
        rng = np.random.default_rng([seed, self.patients])
        n = self.patients
        drawn = rng.multinomial(n, np.full(n, 1 / n), size=resamples)
        self.counts = np.vstack([np.ones(n, drawn.dtype), drawn])  # row 0 is the sample itself

    def means(self, columns: np.ndarray) -> np.ndarray:
        """Patient-weighted average of each column in every resample."""
        columns = np.asarray(columns, float).reshape(len(self.index), -1)
        totals = np.zeros((self.patients, columns.shape[1]))
        np.add.at(totals, self.index, columns * self.eye[:, None])
        return self.counts @ totals / self.patients

    def by_chunk(self, f) -> np.ndarray:
        """Apply ``f`` to eye weights (resamples by eyes), a few resamples at a time."""
        parts = np.array_split(self.counts, max(1, len(self.counts) // CHUNK))
        return np.concatenate([f(c[:, self.index] * self.eye) for c in parts])


def summary(draws: np.ndarray) -> dict:
    """Estimate (first draw) and 95% percentile interval of the rest."""
    rest = draws[1:][np.isfinite(draws[1:])]
    low, high = np.percentile(rest, [2.5, 97.5]) if len(rest) else (np.nan, np.nan)
    return {
        "estimate": float(draws[0]),
        "low": float(low),
        "high": float(high),
        "undefined": len(draws) - 1 - len(rest),
    }


def continuous(y, mean, comparator, boot: Resampler, sd=None, levels=()) -> dict[str, np.ndarray]:
    """Draws of each score. ``comparator`` is the training-mean prediction of the same eyes."""
    y, mean, comparator = (np.asarray(a, float) for a in (y, mean, comparator))
    e = mean - y
    m = boot.means(np.column_stack([e**2, (comparator - y) ** 2, abs(e), e, y, mean, mean * y, mean**2])).T
    with np.errstate(divide="ignore", invalid="ignore"):
        spread = m[7] - m[5] ** 2
        slope = np.where(spread > 1e-12, (m[6] - m[4] * m[5]) / spread, np.nan)
        out = {
            "mse": m[0],
            "rmse": np.sqrt(m[0]),
            "mae": m[2],
            "bias": m[3],
            "gain": m[1] - m[0],
            "r2": 1 - m[0] / m[1],
            "calibration_intercept": m[4] - slope * m[5],
            "calibration_slope": slope,
        }
    if sd is not None:
        sd = np.asarray(sd, float)
        half = np.column_stack([stats.norm.ppf(0.5 + v / 2) * sd for v in levels])
        inside = boot.means(np.column_stack([abs(e)[:, None] <= half, 2 * half])).T
        for i, v in enumerate(levels):
            out[f"coverage{v * 100:.0f}"], out[f"width{v * 100:.0f}"] = inside[i], inside[i + len(levels)]
    return out


def _ranked(event, score):
    order = np.argsort(-np.asarray(score, float), kind="stable")
    s = np.asarray(score, float)[order]
    ends = np.flatnonzero(np.r_[s[1:] != s[:-1], True])  # tied scores move together
    return order, ends, np.asarray(event, bool)[order]


def ranking(event, score, weights) -> np.ndarray:
    """AUROC and average precision for each row of eye weights."""
    order, ends, hit = _ranked(event, score)
    w = weights[:, order]
    tp, fp = np.cumsum(w * hit, axis=1)[:, ends], np.cumsum(w * ~hit, axis=1)[:, ends]
    zero = np.zeros((len(w), 1))
    d_tp, d_fp = np.diff(np.hstack([zero, tp]), axis=1), np.diff(np.hstack([zero, fp]), axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        auroc = (d_fp * (tp - d_tp / 2)).sum(axis=1) / (tp[:, -1] * fp[:, -1])
        precision = np.where(tp + fp > 0, tp / (tp + fp), 0)
        average = (d_tp * precision).sum(axis=1) / tp[:, -1]
    return np.column_stack([auroc, average])


def recalibrate(event, risk, weights, steps=25) -> np.ndarray:
    """Logistic calibration for each row of weights: intercept with slope 1, and slope with free intercept."""
    x, z = logit(np.clip(np.asarray(risk, float), 1e-9, 1 - 1e-9)), np.asarray(event, float)
    n = len(weights)
    level, a, b = np.zeros(n), np.zeros(n), np.ones(n)
    flat = np.ptp(x) < 1e-9
    with np.errstate(all="ignore"):
        for _ in range(steps):
            p = expit(level[:, None] + x)
            v = weights * p * (1 - p)
            level = level + np.clip((weights * (z - p)).sum(axis=1) / v.sum(axis=1), -2, 2)
            if flat:
                continue
            p = expit(a[:, None] + b[:, None] * x)
            v, r = weights * p * (1 - p), weights * (z - p)
            g0, g1 = r.sum(axis=1), (r * x).sum(axis=1)
            h0, h1, h2 = v.sum(axis=1), (v * x).sum(axis=1), (v * x * x).sum(axis=1)
            det = h0 * h2 - h1**2
            a = a + np.clip((h2 * g0 - h1 * g1) / det, -3, 3)
            b = b + np.clip((h0 * g1 - h1 * g0) / det, -3, 3)
    return np.column_stack([level, np.full(n, np.nan) if flat else b])


def classification(event, risk, reference, boot: Resampler) -> dict[str, np.ndarray]:
    """``reference`` is the training prevalence of the same eyes."""
    event, risk = np.asarray(event, float), np.asarray(risk, float)
    m = boot.means(np.column_stack([event, (risk - event) ** 2, (reference - event) ** 2])).T
    order = boot.by_chunk(lambda w: ranking(event, risk, w))
    line = boot.by_chunk(lambda w: recalibrate(event, risk, w))
    return {
        "prevalence": m[0],
        "auroc": order[:, 0],
        "average_precision": order[:, 1],
        "brier": m[1],
        "brier_gain": m[2] - m[1],
        "brier_skill": 1 - m[1] / m[2],
        "calibration_intercept": line[:, 0],
        "calibration_slope": line[:, 1],
    }


def flagged(event, flag, boot: Resampler) -> dict[str, np.ndarray]:
    event, flag = np.asarray(event, bool), np.asarray(flag, bool)
    tp, positives, flags = boot.means(np.column_stack([event & flag, event, flag])).T
    with np.errstate(divide="ignore", invalid="ignore"):
        return {
            "flagged": flags,
            "sensitivity": tp / positives,
            "specificity": 1 - (flags - tp) / (1 - positives),
            "ppv": tp / flags,
            "npv": 1 - (positives - tp) / (1 - flags),
        }


def net_benefit(event, risk, threshold: float, boot: Resampler) -> dict[str, np.ndarray]:
    event, flag, odds = np.asarray(event, bool), np.asarray(risk) >= threshold, threshold / (1 - threshold)
    tp, fp, positives = boot.means(np.column_stack([event & flag, ~event & flag, event])).T
    model, everyone = tp - odds * fp, positives - odds * (1 - positives)
    return {
        "model": model,
        "flag_all": everyone,
        "gain_over_best_default": model - np.maximum(everyone, 0),
    }


def as_rows(draws: dict, **labels) -> pd.DataFrame:
    return pd.DataFrame([{**labels, "measure": k, **summary(v)} for k, v in draws.items()])


def quick(y, mean, comparator, weights) -> tuple[float, float]:
    """R squared and gain of one data set without intervals, for simulations and shuffles."""
    w = weights / weights.sum()
    model, base = w @ (mean - y) ** 2, w @ (comparator - y) ** 2
    return 1 - model / base, base - model
