"""Turns two Phase 2 residual correlations into noise settings for the trial simulator.

A correlation between fitted residuals is not a variance component: fitting removes part of the
shared noise and adds negative correlation. So exams are simulated on the development visits with a
known share of shared noise, the same residuals are formed, and the share is found that gives back
the observed correlation. Only the visit pattern and the fitted M3 parameters are used.
"""

import numpy as np
import pandas as pd

from .config import Project
from .forecast_inputs import folder
from .pipeline import write_csv
from .reference_model import covariances

SAME_DAY = "two eyes, same day"
NEIGHBOURS = ("neighbouring exams under 1 year apart", "neighbouring exams 1 to 2 years apart")
SHARES = (0.0, 0.2, 0.4, 0.6, 0.8)


def _layout(exams):
    d = exams.sort_values(["patient_id", "eye_id", "t"]).reset_index(drop=True)
    day = d.assign(row=d.index, day=(d.age_years * 365.25).round())
    pairs = day.merge(day, on=["patient_id", "day"], suffixes=("", "_other"))
    pairs = pairs[pairs.eye_id < pairs.eye_id_other]
    links = {SAME_DAY: (pairs.row.to_numpy(), pairs.row_other.to_numpy())}
    size = d.groupby("eye_id").eye_id.transform("size")
    gap = d.t.shift(-1) - d.t
    same = d.eye_id.shift(-1) == d.eye_id
    for name, low, high in zip(NEIGHBOURS, (0, 1), (1, 2), strict=True):
        rows = d.index[same & (size >= 6) & (gap >= low) & (gap < high)].to_numpy()
        links[name] = (rows, rows + 1)
    return d, day.day, links


def simulated_links(exams, p, share, kind, correlation_years, seed, simulations=20) -> dict:
    """Mean residual correlations when ``share`` of the noise variance is shared.

    kind "visit": shared by both eyes on one day. kind "serial": shared by exams of one eye,
    fading over ``correlation_years``.
    """
    d, day, links = _layout(exams)
    patient_g, eye_g = covariances(p)
    variance = p.residual_sd**2
    solved = []
    for index in d.groupby("patient_id", sort=False).indices.values():
        t, eye, on = d.t.to_numpy()[index], d.eye_id.to_numpy()[index], day.to_numpy()[index]
        z = np.column_stack([np.ones(len(index)), t])
        same_eye = eye[:, None] == eye
        effects = z @ patient_g @ z.T + same_eye * (z @ eye_g @ z.T)
        if kind == "visit":
            shared = on[:, None] == on
        else:
            shared = same_eye * np.exp(-np.abs(t[:, None] - t) / correlation_years)
        noise = variance * (share * shared + (1 - share) * np.eye(len(index)))
        fitted = effects + variance * np.eye(len(index))
        jitter = 1e-9 * np.eye(len(index))
        solved.append((index, np.linalg.cholesky(effects + noise + jitter), variance * np.linalg.inv(fitted)))
    rng = np.random.default_rng(seed)
    found = {name: [] for name in links}
    residual = np.empty(len(d))
    for _ in range(simulations):
        for index, root, shrink in solved:
            residual[index] = shrink @ (root @ rng.standard_normal(len(index)))
        for name, (a, b) in links.items():
            found[name].append(pd.Series(residual[a]).corr(pd.Series(residual[b]), "spearman"))
    return {name: float(np.mean(v)) for name, v in found.items()}


def calibrate(exams, p, observed: dict, seed: int) -> pd.DataFrame:
    rows = []
    for kind, years, names in (("visit", None, [SAME_DAY]), ("serial", 2.0, NEIGHBOURS)):
        curve = [simulated_links(exams, p, s, kind, years, seed) for s in SHARES]
        for name in names:
            y = [c[name] for c in curve]
            rows.append(
                {
                    "noise": kind,
                    "correlation_years": years,
                    "link": name,
                    "observed_residual_correlation": observed[name],
                    **{f"if_share_{s:g}": v for s, v in zip(SHARES, y, strict=True)},
                    "matching_share": float(np.interp(observed[name], y, SHARES)),
                }
            )
    return pd.DataFrame(rows)


def run(project: Project, seed: int) -> None:
    """Needs the Phase 2 inputs. Writes one aggregate table; the simulator reads only the settings file."""
    exams = pd.read_parquet(folder(project) / "inputs" / "exams.parquet")
    results = project.results / "phase2"
    parameters = pd.read_csv(results / "population_parameters.csv")
    p = parameters[parameters.model == "M3"].iloc[0]
    links = pd.read_csv(results / "residual_links.csv")
    observed = {
        name: links.loc[links.link.str.startswith(name), "observed_spearman"].iloc[0]
        for name in (SAME_DAY, *NEIGHBOURS)
    }
    write_csv(calibrate(exams, p, observed, seed), project.results / "phase6a" / "noise_calibration.csv")
