"""Independent check of the R mixed model: REML likelihood and conditional forecasts.

Written from the formulas, not from the R code. The population step maximises the
REML likelihood directly. The conditioning step works on the random effects, where
the R code works on the exams themselves, so agreement is informative.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from .forecasting import PopulationParameters

NAMES = [
    "patient_intercept_sd",
    "patient_slope_sd",
    "patient_correlation",
    "eye_intercept_sd",
    "eye_slope_sd",
    "eye_correlation",
]


def _blocks(exams: pd.DataFrame, groups: int = 6):
    """Patients of similar size, padded to a common length so they can be solved together."""
    patients = sorted((g for _, g in exams.groupby("patient_id", sort=False)), key=len)
    for first in range(0, len(patients), -(-len(patients) // groups)):
        part = patients[first : first + -(-len(patients) // groups)]
        n = max(map(len, part))
        t, y = np.zeros((len(part), n)), np.zeros((len(part), n))
        real, eye = np.zeros((len(part), n), bool), np.full((len(part), n), -1)
        for i, g in enumerate(part):
            k = len(g)
            t[i, :k], y[i, :k], real[i, :k] = g.t, g.y, True
            eye[i, :k] = pd.factorize(g.eye_id)[0]
        both = real[:, :, None] & real[:, None, :]
        same = both & (eye[:, :, None] == eye[:, None, :])
        yield t, y, real, both, same


def _bilinear(g, t):
    a, b = t[:, :, None], t[:, None, :]
    return g[0, 0] + g[0, 1] * (a + b) + g[1, 1] * a * b


def _reml(theta, blocks):
    """REML log-likelihood with the fixed effects and residual variance profiled out."""

    def factor(v):
        root = np.array([[v[0], 0.0], [v[1], v[2]]])
        return root @ root.T

    patient, eye = factor(theta[:3]), factor(theta[3:])
    logdet, xx, xy, yy, n = 0.0, np.zeros((2, 2)), np.zeros(2), 0.0, 0
    for t, y, real, both, same in blocks:
        v = both * _bilinear(patient, t) + same * _bilinear(eye, t) + np.eye(t.shape[1])
        root = np.linalg.cholesky(v)
        x = np.stack([real, real * t], axis=2).astype(float)
        w = np.linalg.solve(root, np.concatenate([x, y[:, :, None]], axis=2))
        logdet += 2 * np.log(np.diagonal(root, axis1=1, axis2=2)).sum()
        cross = np.einsum("ijk,ijl->kl", w, w)
        xx, xy, yy, n = xx + cross[:2, :2], xy + cross[:2, 2], yy + cross[2, 2], n + int(real.sum())
    beta = np.linalg.solve(xx, xy)
    df = n - 2
    sigma2 = (yy - xy @ beta) / df
    value = -0.5 * (df * (1 + np.log(2 * np.pi * sigma2)) + logdet + np.linalg.slogdet(xx)[1])
    return value, beta, sigma2, patient * sigma2, eye * sigma2, np.linalg.inv(xx) * sigma2


def fit_reml(exams: pd.DataFrame) -> dict:
    """The full M3. ``exams`` needs patient_id, eye_id, t and y."""
    blocks = list(_blocks(exams))
    best = minimize(
        lambda v: -_reml(v, blocks)[0],
        [2.0, 0.0, 0.2, 2.0, 0.0, 0.2],
        method="L-BFGS-B",
        options={"maxiter": 500, "ftol": 1e-13, "gtol": 1e-6},
    )
    value, beta, sigma2, patient, eye, cov = _reml(best.x, blocks)
    out = {"intercept_db": beta[0], "slope_db_per_year": beta[1], "residual_sd": np.sqrt(sigma2)}
    for level, g in (("patient", patient), ("eye", eye)):
        out[f"{level}_intercept_sd"], out[f"{level}_slope_sd"] = np.sqrt(np.diag(g))
        out[f"{level}_correlation"] = g[0, 1] / np.sqrt(g[0, 0] * g[1, 1])
    return out | {"slope_se": np.sqrt(cov[1, 1]), "reml_log_likelihood": value}


def covariances(values) -> tuple[np.ndarray, np.ndarray]:
    def one(level):
        a, b = values[f"{level}_intercept_sd"], values[f"{level}_slope_sd"]
        r = values[f"{level}_correlation"]
        off = 0.0 if pd.isna(r) else r * a * b
        return np.array([[a * a, off], [off, b * b]])

    return one("patient"), one("eye")


@dataclass(frozen=True)
class NestedGaussian:
    """M2 and M3 as a ``ForecastModel``: effects given the eye's own history."""

    def condition(self, parameters: PopulationParameters, history: pd.DataFrame) -> dict:
        v = parameters.values
        patient, eye = covariances(v)
        g, s2 = patient + eye, v["residual_sd"] ** 2
        out = {}
        for name, h in history.groupby("eye_id"):
            z = np.column_stack([np.ones(len(h)), h.t])
            residual = h.mtd_db.to_numpy() - z @ [v["intercept_db"], v["slope_db_per_year"]]
            shrink = np.linalg.solve(np.eye(2) + g @ z.T @ z / s2, g)
            out[name] = (shrink @ z.T @ residual / s2, shrink)
        return out

    def forecast(self, parameters: PopulationParameters, effects: dict, landmarks: pd.DataFrame):
        v = parameters.values
        rows = []
        for eye, t in zip(landmarks.eye_id, landmarks.target_t, strict=True):
            z, (mean, cov) = np.array([1.0, t]), effects[eye]
            centre = z @ ([v["intercept_db"], v["slope_db_per_year"]] + mean)
            rows.append((eye, centre, np.sqrt(z @ cov @ z + v["residual_sd"] ** 2)))
        return pd.DataFrame(rows, columns=["eye_id", "mean_db", "sd_db"])
