"""Planning arithmetic for SAP 1.0. ASSUMED variances throughout; these are not results.

Uses GRAPE visit times and the baseline RNFL column, and protected patient counts.
No field value after baseline is read.   Usage: uv run python scripts/plan_precision.py
"""

import math

import numpy as np
import pandas as pd
from scipy.stats import chi2, nct, t

from ophthastat.access import load
from ophthastat.config import Project
from ophthastat.pipeline import write_csv


def e1_standard_error(visits, rnfl, residual_sd, slope_sd, intercept_sd=5.0):
    """SE of the RNFL-by-time coefficient (dB/year per 10 um), variances known.

    Half of the intercept and slope variance is shared by the two eyes. Intercepts
    and slopes are taken as uncorrelated.
    """
    information = np.zeros((4, 4))
    centre = rnfl[visits.eye_id.unique()].mean()
    for _, d in visits.groupby("patient_id"):
        years = d.years.to_numpy()
        x = (rnfl[d.eye_id].to_numpy() - centre) / 10
        design = np.c_[np.ones(len(d)), x, years, years * x]
        shared = 0.5 + 0.5 * (d.eye_id.to_numpy()[:, None] == d.eye_id.to_numpy()[None])
        within_patient = shared * (intercept_sd**2 + slope_sd**2 * np.outer(years, years))
        information += design.T @ np.linalg.solve(within_patient + residual_sd**2 * np.eye(len(d)), design)
    return math.sqrt(np.linalg.inv(information)[3, 3])


def paired_power(difference, sd, patients, alpha=0.05):
    df, shift = patients - 1, difference / sd * math.sqrt(patients)
    return float(nct.sf(t.ppf(1 - alpha / 2, df), df, shift))


def patients_for_residual_sd(margin=0.10):
    """Residual degrees of freedom so a 95% interval for the SD is within the margin."""
    df = 10
    while max(math.sqrt(chi2.ppf(0.975, df) / df), math.sqrt(df / chi2.ppf(0.025, df))) > 1 + margin:
        df += 1
    return df


def main():
    project = Project.load(".")
    eyes = load(project, "grape", "association_eyes")
    visits = load(project, "grape", "visits").loc[lambda d: d.eye_id.isin(eyes.eye_id)]
    rnfl = load(project, "grape", "baseline").set_index("eye_id").rnfl_mean_um
    rows = [
        {
            "quantity": "E1: SE of slope difference (dB/year per 10 um RNFL)",
            "assumption": f"residual SD {r} dB, true-slope SD {s} dB/year",
            "value": e1_standard_error(visits, rnfl, r, s),
        }
        for r in (1.0, 1.5, 2.0)
        for s in (0.3, 0.6)
    ]
    sizes = pd.read_csv(project.results / "partition_counts.csv")
    n = int(sizes[(sizes.cohort == "forecast") & (sizes.partition == "protected")].patients.item())
    for sd in (0.4, 0.6, 1.0):
        about = f"{n} protected patients, SD of patient-level loss difference {sd} dB"
        rows.append(
            {
                "quantity": "H1: 95% half-width of the MAE difference (dB)",
                "assumption": about,
                "value": t.ppf(0.975, n - 1) * sd / math.sqrt(n),
            }
        )
        rows.append(
            {
                "quantity": "H1: power for one comparison, true difference 0.10 dB",
                "assumption": about,
                "value": paired_power(0.10, sd, n),
            }
        )
        rows.append(
            {
                "quantity": "H1: the same at the first Holm step (0.05/3)",
                "assumption": about,
                "value": paired_power(0.10, sd, n, 0.05 / 3),
            }
        )
    rows.append(
        {
            "quantity": "Residual degrees of freedom to estimate a residual SD within 10%",
            "assumption": "criterion iii of Riley 2019, independent observations",
            "value": patients_for_residual_sd(),
        }
    )
    table = pd.DataFrame(rows)
    write_csv(table, project.results / "planning_precision.csv")
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
