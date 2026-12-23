"""Precision of individual slopes, model diagnostics and the export for trial simulation."""

import numpy as np
import pandas as pd

from .reference_model import covariances


def slope_reliability(sd_slope, sd_residual, sxx):
    """Share of the variance of least-squares slopes that is due to true slopes, under the model."""
    return sd_slope**2 / (sd_slope**2 + sd_residual**2 / sxx)


def design_reliability(p) -> pd.DataFrame:
    """Reliability for evenly spaced exams, from the fitted variances."""
    true_sd = np.hypot(p.patient_slope_sd, p.eye_slope_sd)
    rows = []
    for exams in (3, 4, 5, 6, 8, 10):
        for years in (1, 2, 3, 5, 8):
            sxx = np.sum((np.linspace(0, years, exams) - years / 2) ** 2)
            for noise, sd in (("fitted", p.residual_sd), ("fitted x 0.75", 0.75 * p.residual_sd),
                              ("fitted x 1.25", 1.25 * p.residual_sd)):  # fmt: skip
                for spread, tau in (
                    ("fitted", true_sd),
                    ("fitted x 0.5", true_sd / 2),
                    ("fitted x 1.5", 1.5 * true_sd),
                ):
                    rows.append(
                        (exams, years, noise, spread, sd / np.sqrt(sxx), slope_reliability(tau, sd, sxx))
                    )
    return pd.DataFrame(
        rows, columns=["exams", "years", "residual_sd", "slope_sd", "standard_error", "reliability"]
    )


def lines(exams: pd.DataFrame) -> pd.DataFrame:
    """Least-squares slope of each eye, with sums of squares."""
    g = exams.assign(tt=exams.t**2, ty=exams.t * exams.y, yy=exams.y**2).groupby(["patient_id", "eye_id"])
    s = g[["t", "y", "tt", "ty", "yy"]].sum().join(g.size().rename("exams"))
    s["years"] = g.t.max() - g.t.min()
    sxx = s.tt - s.t**2 / s.exams
    sxy = s.ty - s.t * s.y / s.exams
    return s.assign(sxx=sxx, slope=sxy / sxx).reset_index()[
        ["patient_id", "eye_id", "exams", "years", "sxx", "slope"]
    ]


def observed_reliability(exams, effects, p) -> pd.DataFrame:
    """Observed and model slopes side by side, by number of exams and length of follow-up."""
    d = lines(exams).merge(effects, on=["patient_id", "eye_id"], validate="one_to_one")
    d["model_slope"] = p.slope_db_per_year + d.patient_slope + d.eye_slope
    d["se"] = p.residual_sd / np.sqrt(d.sxx)
    d["reliability"] = slope_reliability(np.hypot(p.patient_slope_sd, p.eye_slope_sd), p.residual_sd, d.sxx)
    d["moved"] = (d.slope - d.model_slope).abs()
    groups = {
        "all": pd.Series("all", d.index),
        "exams": pd.cut(d.exams, [2, 3, 4, 5, 7, 10, 40], labels=["3", "4", "5", "6-7", "8-10", ">10"]),
        "years": pd.cut(d.years, [0.9, 2, 3, 5, 8, 40], labels=["1-2", "2-3", "3-5", "5-8", ">8"]),
    }
    rows = []
    for name, group in groups.items():
        for label, part in d.groupby(group, observed=True):
            rows.append(
                {
                    "by": name,
                    "group": label,
                    "patients": part.patient_id.nunique(),
                    "eyes": len(part),
                    "observed_slope_median": part.slope.median(),
                    "observed_slope_sd": part.slope.std(),
                    "model_slope_median": part.model_slope.median(),
                    "model_slope_sd": part.model_slope.std(),
                    "median_standard_error": part.se.median(),
                    "median_reliability": part.reliability.median(),
                    "median_change_from_pooling": part.moved.median(),
                    "observed_faster_than_1": (part.slope < -1).mean(),
                    "model_faster_than_1": (part.model_slope < -1).mean(),
                }
            )
    return pd.DataFrame(rows)


def split_half(exams: pd.DataFrame, boot_seed: int, resamples: int = 2000) -> pd.DataFrame:
    """Agreement of slopes from odd and even exams of the same eye. No true slope is involved."""
    rows = []
    for minimum in (6, 8, 10):
        size = exams.groupby("eye_id").eye_id.transform("size")
        part = exams[size >= minimum]
        a, b = (lines(part[part.position % 2 == k]).set_index("eye_id") for k in (1, 0))
        pair = a[["patient_id", "slope"]].join(b.slope.rename("slope_even"), how="inner")
        x = pair[["slope", "slope_even"]]
        owners = pair.groupby("patient_id").indices
        if len(owners) < 20:  # too few to describe
            rows.append((minimum, len(owners), len(pair), np.nan, np.nan, np.nan))
            continue
        names, rng = list(owners), np.random.default_rng([boot_seed, minimum])
        values, draws = x.to_numpy(), []
        for _ in range(resamples):
            pick = np.concatenate([owners[names[i]] for i in rng.integers(0, len(names), len(names))])
            draws.append(pd.DataFrame(values[pick]).corr("spearman").iloc[0, 1])
        low, high = np.percentile(draws, [2.5, 97.5])
        rows.append((minimum, len(names), len(pair), x.corr("spearman").iloc[0, 1], low, high))
    return pd.DataFrame(rows, columns=["minimum_exams", "patients", "eyes", "spearman", "low", "high"])


def simulated_slope_recovery(d: pd.DataFrame) -> pd.DataFrame:
    """Synthetic data only: what pooling does to error overall and in the fastest eyes."""
    rows = []
    for scenario, all_eyes in d.groupby("scenario"):
        fastest = all_eyes.true_slope <= all_eyes.true_slope.quantile(0.05)
        for group, part in (("all eyes", all_eyes), ("fastest 5% by true slope", all_eyes[fastest]),
                            ("3 exams", all_eyes[all_eyes.exams == 3]),
                            ("7 or more exams", all_eyes[all_eyes.exams >= 7])):  # fmt: skip
            row = {
                "scenario": scenario,
                "group": group,
                "eyes": len(part),
                "true_mean": part.true_slope.mean(),
            }
            for kind in ("observed", "model"):
                error = part[f"{kind}_slope"] - part.true_slope
                row[f"{kind}_mean"] = part[f"{kind}_slope"].mean()
                row[f"{kind}_rmse"], row[f"{kind}_bias"] = np.sqrt((error**2).mean()), error.mean()
            half = 1.959964 * part.model_slope_sd
            row["model_interval_coverage"] = ((part.model_slope - part.true_slope).abs() <= half).mean()
            rows.append(row)
    return pd.DataFrame(rows)


def residual_checks(residuals: pd.DataFrame) -> pd.DataFrame:
    """Spread and centre of residuals by fitted level, time, exam number and spacing."""
    d = residuals.sort_values(["eye_id", "t"]).copy()
    d["gap"] = d.groupby("eye_id").t.diff()
    groups = {
        "fitted level (dB)": pd.cut(d.fitted, [-40, -24, -18, -12, -6, -3, 10]),
        "years since first exam": pd.cut(
            d.t,
            [-1, 0, 1, 2, 4, 8, 40],
            labels=["first exam", "0 to 1", "1 to 2", "2 to 4", "4 to 8", "over 8"],
        ),
        "exam number": pd.cut(
            d.position, [0, 1, 2, 3, 5, 10, 40], labels=["1", "2", "3", "4-5", "6-10", ">10"]
        ),
        "years since previous exam": pd.cut(d.gap, [0, 0.5, 1, 1.5, 2.5, 40]),
    }
    rows = []
    for name, group in groups.items():
        for label, part in d.groupby(group, observed=True):
            means = part.groupby("patient_id").residual.mean()
            rows.append(
                {
                    "by": name,
                    "group": label if isinstance(label, str) else f"{label.left:g} to {label.right:g}",
                    "patients": len(means),
                    "exams": len(part),
                    "residual_mean": part.residual.mean(),
                    "residual_mean_se_by_patient": means.std() / np.sqrt(len(means)),
                    "residual_sd": part.residual.std(),
                    "residual_mad_sd": 1.4826 * (part.residual - part.residual.median()).abs().median(),
                }
            )
    return pd.DataFrame(rows)


def residual_links(exams: pd.DataFrame, p, seed: int, simulations: int = 50) -> pd.DataFrame:
    """Do residuals of the two eyes on one day, or of neighbouring exams, move together?

    M3 says that they do not. Fitted residuals are slightly correlated even when M3 is
    true, so the observed values are set against data simulated from M3 on the same visits.
    """
    patient_g, eye_g = covariances(p)
    d = exams.sort_values(["patient_id", "eye_id", "t"]).reset_index(drop=True)
    x = np.column_stack([np.ones(len(d)), d.t])
    centre = x @ [p.intercept_db, p.slope_db_per_year]
    solved = []
    for index in d.groupby("patient_id", sort=False).indices.values():
        z, eye = x[index], d.eye_id.to_numpy()[index]
        v = z @ patient_g @ z.T + (eye[:, None] == eye) * (z @ eye_g @ z.T)
        v += p.residual_sd**2 * np.eye(len(index))
        solved.append((index, np.linalg.cholesky(v), p.residual_sd**2 * np.linalg.inv(v)))

    day = d.assign(row=d.index, day=(d.age_years * 365.25).round())
    pairs = day.merge(day, on=["patient_id", "day"], suffixes=("", "_other"))
    pairs = pairs[pairs.eye_id < pairs.eye_id_other]
    size, following = d.groupby("eye_id").eye_id.transform("size"), d.eye_id.shift(-1) == d.eye_id
    gap = d.t.shift(-1) - d.t
    links = {"two eyes, same day": (pairs.row.to_numpy(), pairs.row_other.to_numpy())}
    for label, low, high in (("under 1 year", 0, 1), ("1 to 2 years", 1, 2)):
        rows = d.index[following & (size >= 6) & (gap >= low) & (gap < high)].to_numpy()
        links[f"neighbouring exams {label} apart, eyes with 6+ exams"] = (rows, rows + 1)

    def correlations(y):
        residual = np.empty(len(d))
        for index, _, shrink in solved:
            residual[index] = shrink @ (y[index] - centre[index])
        return [pd.Series(residual[a]).corr(pd.Series(residual[b]), "spearman") for a, b in links.values()]

    rng = np.random.default_rng(seed)
    expected = []
    for _ in range(simulations):
        y = centre.copy()
        for index, root, _ in solved:
            y[index] += root @ rng.standard_normal(len(index))
        expected.append(correlations(y))
    expected = np.array(expected)
    return pd.DataFrame(
        {
            "link": list(links),
            "pairs": [len(a) for a, _ in links.values()],
            "observed_spearman": correlations(d.y.to_numpy()),
            "expected_if_m3_true": expected.mean(axis=0),
            "expected_low": np.percentile(expected, 2.5, axis=0),
            "expected_high": np.percentile(expected, 97.5, axis=0),
        }
    )


def shapes(residuals, effects, exams) -> pd.DataFrame:
    slopes = lines(exams)
    series = {
        "residuals": residuals.residual,
        "patient intercepts (shrunken)": effects.drop_duplicates("patient_id").patient_intercept,
        "patient slopes (shrunken)": effects.drop_duplicates("patient_id").patient_slope,
        "eye intercepts (shrunken)": effects.eye_intercept,
        "eye slopes (shrunken)": effects.eye_slope,
        "observed slopes, 6+ exams over 3+ years": slopes.slope[(slopes.exams >= 6) & (slopes.years >= 3)],
    }
    rows = []
    for name, x in series.items():
        q = x.quantile([0.01, 0.05, 0.5, 0.95, 0.99])
        rows.append({"quantity": name, "n": len(x), "sd": x.std(), "skewness": x.skew(),
                     "excess_kurtosis": x.kurt(), **{f"p{int(k * 100):02d}": v for k, v in q.items()}})  # fmt: skip
    return pd.DataFrame(rows)


def trial_parameters(fit: pd.Series, boot: pd.DataFrame, exams: pd.DataFrame) -> dict:
    """Aggregate inputs for later trial simulation. No simulation is run here."""
    good = boot[~boot.failed.astype(bool)]

    def entry(name):
        x = good[name].astype(float).dropna()
        low, high = np.percentile(x, [2.5, 97.5])
        return {
            "estimate": float(fit[name]),
            "bootstrap_se": float(x.std()),
            "low": float(low),
            "high": float(high),
        }

    names = ["intercept_db", "slope_db_per_year", "patient_intercept_sd", "patient_slope_sd",
             "patient_correlation", "eye_intercept_sd", "eye_slope_sd", "eye_correlation", "residual_sd"]  # fmt: skip
    patient, eye = covariances(fit)
    gaps = exams.sort_values(["eye_id", "t"]).groupby("eye_id").t.diff().dropna()
    size, span = exams.groupby("eye_id").size(), exams.groupby("eye_id").t.max()
    quantiles = [0.05, 0.25, 0.5, 0.75, 0.95]

    def spread(x):
        return {f"p{int(q * 100):02d}": float(x.quantile(q)) for q in quantiles}

    return {
        "label": "Estimates from an observational clinic population under unrecorded care (UWHVF development "
        "patients). Not untreated natural history, not confirmed glaucoma, and not treatment effects.",
        "source_model": f"M3, {fit.step}, REML",
        "population": {
            "patients": int(exams.patient_id.nunique()),
            "eyes": int(exams.eye_id.nunique()),
            "exams": len(exams),
        },  # fmt: skip
        "parameters": {n: entry(n) for n in names if pd.notna(fit[n])},
        "covariance_patient_intercept_slope": patient.tolist(),
        "covariance_eye_intercept_slope": eye.tolist(),
        "covariance_units": [["dB^2", "dB^2/year"], ["dB^2/year", "dB^2/year^2"]],
        "correlation_of_the_two_eyes_true_slopes": float(patient[1, 1] / (patient[1, 1] + eye[1, 1])),
        "bootstrap": {
            "resamples": len(boot),
            "failed": int(boot.failed.sum()),
            "singular": int(good.singular.sum()),
        },  # fmt: skip
        "visit_spacing_years": spread(gaps),
        "exams_per_eye": spread(size),
        "followup_years": spread(span),
        "prespecified_ranges": {
            "source": "SAP 1.0, section 13",
            "residual_sd_db": [0.94, 1.5, 1.97],
            "mean_slope_db_per_year": -0.377,
            "slope_shapes": ["exponential", "gaussian", "log-gamma"],
        },
        "limitations": [
            "Diagnosis, treatment, pressure, test strategy and reliability are not recorded.",
            "Eyes were selected for abnormal early fields and for returning for at least a year.",
            "Mean total deviation here is not the instrument's mean deviation.",
            "Residual SD includes real short-term change and lack of fit, so it exceeds test-retest noise.",
            "Slopes are assumed normal and residuals constant; see the Phase 2 diagnostics.",
        ],
    }
