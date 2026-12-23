"""Is the wait for the next exam related to what was already seen? (specification, section 8)"""

import numpy as np
import pandas as pd
from scipy import stats

PREDICTORS = ["last_mtd", "last_change", "log_previous_wait", "exam_number", "age_decades"]


def timing_rows(exams: pd.DataFrame, unit_db: float) -> pd.DataFrame:
    """One row per exam from the second onwards. Only the two outcomes look ahead."""
    d = exams.sort_values(["eye_id", "t"]).copy()
    eye = d.groupby("eye_id")
    d["last_mtd"] = d.mtd_db / unit_db
    d["last_change"] = eye.mtd_db.diff() / unit_db
    d["log_previous_wait"] = np.log(eye.t.diff())
    d["exam_number"], d["age_decades"] = d.position, d.age_years / 10
    d["log_wait"] = np.log(eye.t.shift(-1) - d.t)
    d["returned"] = d.log_wait.notna().astype(float)
    return d[d.position >= 2].reset_index(drop=True)


def clustered_ols(rows: pd.DataFrame, outcome: str, predictors, cluster="patient_id") -> pd.DataFrame:
    """Least squares with a patient-level sandwich variance (CR1) and t intervals."""
    d = rows.dropna(subset=[outcome, *predictors])
    x = np.column_stack([np.ones(len(d)), d[list(predictors)].to_numpy(float)])
    y = d[outcome].to_numpy(float)
    bread = np.linalg.inv(x.T @ x)
    beta = bread @ x.T @ y
    scores = pd.DataFrame(x * (y - x @ beta)[:, None]).groupby(d[cluster].to_numpy()).sum().to_numpy()
    groups, (n, k) = len(scores), x.shape
    v = bread @ (scores.T @ scores) @ bread * groups / (groups - 1) * (n - 1) / (n - k)
    se, q = np.sqrt(np.diag(v)), stats.t.ppf(0.975, groups - 1)
    out = pd.DataFrame({"term": ["intercept", *predictors], "estimate": beta, "se": se})
    out["low"], out["high"] = beta - q * se, beta + q * se
    return out.assign(rows=n, eyes=d.eye_id.nunique(), patients=groups)


def visit_timing(exams: pd.DataFrame, unit_db: float) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows = timing_rows(exams, unit_db)
    wait = clustered_ols(rows, "log_wait", PREDICTORS).assign(outcome="wait for next exam")
    for c in ("estimate", "low", "high"):
        wait[f"ratio_{c}"] = np.exp(wait[c])
    returned = clustered_ols(rows, "returned", PREDICTORS).assign(outcome="any later exam (probability)")
    model = pd.concat([wait, returned], ignore_index=True)
    # Plain medians, so the model can be checked by eye.
    seen = rows[rows.returned == 1].assign(wait_years=lambda d: np.exp(d.log_wait))
    groups = {
        "last MTD (dB)": pd.cut(seen.mtd_db, [-40, -18, -12, -6, -2, 10]),
        "change since previous exam (dB)": pd.cut(seen.last_change * unit_db, [-40, -3, -1, 1, 3, 40]),
    }
    plain = []
    for name, group in groups.items():
        for label, part in seen.groupby(group, observed=True):
            q = part.wait_years.quantile([0.25, 0.5, 0.75])
            plain.append(
                {
                    "group": name,
                    "range": str(label),
                    "patients": part.patient_id.nunique(),
                    "exams": len(part),
                    "wait_q1": q[0.25],
                    "wait_median": q[0.5],
                    "wait_q3": q[0.75],
                }  # fmt: skip
            )
    return model, pd.DataFrame(plain)
