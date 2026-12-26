"""Each method of R1, R3 and R4 on invented outcomes with known truth, some of which must fail."""

import numpy as np
import pandas as pd
from scipy import stats

from . import noise_model as nm
from .risk_benchmarks import logistic
from .sensitivity_checks import (
    Context,
    impute,
    intensity,
    noise_of,
    rubin,
    truncate,
    unrecorded,
    weighted_slopes,
)

Z = stats.norm.ppf(0.975)
NOISES = {  # what is put into the data; the names are those of the fitted models
    "constant": {},
    "level": {"level_slopes": [0.5, 0.4, -0.3]},  # log SD at -30, -18 and 0 dB against -6 dB
    "heavy_tails": {"df": 5},
    "same_day": {"same_day_share": 0.4},
    "serial": {"serial_share": 0.5, "serial_years": 2.0},
}
VISITS = ("moderate", "strong", "hidden")


def design(c: Context, rng) -> pd.DataFrame:
    """Real visit times of some patients. No outcome is taken."""
    v = c.settings["validation"]
    d = c.inputs.main.rate[["patient_id", "eye_id", "t", "visit"]]
    people = d.patient_id.unique()
    keep = rng.choice(people, min(v["patients"], len(people)), replace=False)
    return d[d.patient_id.isin(set(keep))].reset_index(drop=True)


def _row(check, method, truth, estimate, se, **more) -> dict:
    return {"check": check, "method": method, "truth": truth, "estimate": estimate, "se": se} | more


def noise_job(c: Context, kind: str, r: int) -> list[dict]:
    """R4: the slope under the right and under the constant model, and the noise parameters."""
    rng = np.random.default_rng([c.settings["run"]["seed"], 20, list(NOISES).index(kind), r])
    p, made = c.settings["validation"]["truth"], dict(NOISES[kind])
    noise = noise_of(c.settings, kind if kind != "serial" else "constant")
    made |= {"knots": noise.knots}
    d = nm.synthetic(rng, design(c, rng), p, kind=made)
    rows, check = [], f"R4, {kind.replace('_', ' ')} noise"
    right = (
        nm.best_serial(d, noise_of(c.settings, "serial"), c.settings["r4"]["serial_years"])
        if kind == "serial"
        else nm.fit(d, noise)
    )
    fits = {"right noise model": right} | ({} if kind == "constant" else {"constant noise": nm.fit(d)})
    for name, f in fits.items():
        rows.append(_row(check, name, p["slope_db_per_year"], f.slope, f.slope_se, converged=f.converged))
    own = right.row()
    wanted = {
        "same_day_share": made.get("same_day_share"),
        "serial_share": made.get("serial_share"),
        "serial_years": made.get("serial_years"),
    }
    total = np.hypot(own["patient_slope_sd"], own["eye_slope_sd"])
    rows.append(
        _row(check, "SD of true slopes", np.hypot(p["patient_slope_sd"], p["eye_slope_sd"]), total, np.nan)
    )
    if name := fits.get("constant noise"):
        total = np.hypot(name.row()["patient_slope_sd"], name.row()["eye_slope_sd"])
        rows.append(
            _row(
                check,
                "SD of true slopes, constant noise",
                np.hypot(p["patient_slope_sd"], p["eye_slope_sd"]),
                total,
                np.nan,
            )
        )
    for k, value in wanted.items():
        if value:
            rows.append(_row(check, k.replace("_", " "), value, own[k], np.nan))
    if kind == "level":
        for at, value, found in zip(
            (-30, -18, 0), made["level_slopes"], right.extra["level_slopes"], strict=True
        ):
            rows.append(_row(check, f"log noise SD at {at} dB against -6 dB", value, found, np.nan))
    return [x | {"replicate": r} for x in rows]


def shifted_job(c: Context, r: int) -> list[dict]:
    """R1: later values are hidden, and the method must find the slope of the complete data."""
    v = c.settings["validation"]
    rng, p = np.random.default_rng([c.settings["run"]["seed"], 21, r]), v["truth"]
    seen = design(c, rng)
    gone = unrecorded(seen, v["horizon_years"])
    both = pd.concat([seen.assign(gone=False), gone.assign(gone=True)], ignore_index=True)
    both = nm.synthetic(rng, both.assign(visit=both.visit.fillna(0.0)), p)
    d = both[~both.gone].reset_index(drop=True)
    fitted = nm.fit(d)
    # Parameter uncertainty enters through a patient resample per imputation, as in the main analysis.
    rows, groups = [], list(d.groupby("patient_id").indices.values())
    draws, fits = [], []
    for _ in range(v["imputations"]):
        pick = rng.integers(0, len(groups), len(groups))
        copies = np.repeat(np.arange(len(pick)), [len(groups[k]) for k in pick]).astype(str)
        e = d.iloc[np.concatenate([groups[k] for k in pick])]
        e = e.assign(patient_id=copies, eye_id=copies + "/" + e.eye_id.astype(str).to_numpy()).reset_index(
            drop=True
        )
        own = nm.fit(e, start=fitted.start)
        draws.append(impute(rng, d, gone, own.row()))
    for hidden in (0.0, v["hidden_shift_db"]):
        full = nm.fit(both.assign(y=both.y + hidden * both.gone), start=fitted.start)
        for assumed in (0.0, v["hidden_shift_db"]):
            fits = [
                nm.fit(pd.concat([d, gone.assign(y=x + assumed)], ignore_index=True), start=fitted.start)
                for x in draws
            ]
            q = rubin([f.slope for f in fits], [f.slope_se**2 for f in fits])
            check = f"R1, unrecorded values shifted by {hidden:g} dB"
            rows.append(
                _row(check, f"imputed with a shift of {assumed:g} dB", full.slope, q["estimate"], q["se"])
            )
        rows.append(
            _row(
                f"R1, unrecorded values shifted by {hidden:g} dB",
                "recorded values only (M3)",
                full.slope,
                fitted.slope,
                fitted.slope_se,
            )
        )
    return [x | {"replicate": r} for x in rows]


def _visits(rng, end, level, slope, p, v, kind) -> list[tuple]:
    """Exams of both eyes on shared days. The next gap follows what was seen, or the unseen true slope."""
    gap, link = v["visit_gap_years"], v["informative_visits"].get(kind)
    t, rows, before = 0.0, [], None
    while True:
        y = level + slope * t + p["residual_sd"] * rng.standard_normal(2)
        rows.append((t, *y))
        pull = 0.0
        if kind == "hidden":
            pull = v["hidden_visits"] * (slope.mean() - p["slope_db_per_year"])
        elif before is not None:
            pull = link["last_change"] * (y - before).mean() + link["last_mtd"] * (
                y.mean() - p["intercept_db"]
            )
        wait = np.exp(np.log(gap["median"]) + gap["log_sd"] * rng.standard_normal() + pull)
        before = y
        t += np.clip(wait, *gap["limits"])
        if t > end:
            return rows


def visits_job(c: Context, kind: str, r: int) -> list[dict]:
    """R3: visits that follow what was seen, or something that no recorded value shows."""
    v = c.settings["validation"]
    rng, p = np.random.default_rng([c.settings["run"]["seed"], 22, VISITS.index(kind), r]), v["truth"]
    ends = design(c, rng).groupby("patient_id").t.max()
    frame = pd.DataFrame({"patient_id": np.repeat(ends.index.to_numpy(), 2)})
    frame["eye_id"] = frame.patient_id + np.tile(["/R", "/L"], len(ends))
    level, slope = nm.random_lines(rng, frame, p)
    parts = []
    for k, (who, end) in enumerate(ends.items()):
        for t, a, b in _visits(rng, end, level[2 * k : 2 * k + 2], slope[2 * k : 2 * k + 2], p, v, kind):
            parts += [(who, f"{who}/R", t, a), (who, f"{who}/L", t, b)]
    d = pd.DataFrame(parts, columns=["patient_id", "eye_id", "t", "y"]).sort_values(
        ["patient_id", "eye_id", "t"]
    )
    d = d[d.groupby("eye_id").t.transform("size") >= 3].reset_index(drop=True)
    d["position"], d["age_years"], d["mtd_db"], d["visit"] = (
        d.groupby("eye_id").cumcount() + 1,
        60 + d.t,
        d.y,
        d.t,
    )
    check = "R3, visits follow " + (
        "the unseen true slope" if kind == "hidden" else f"the last recorded values, {kind} link"
    )
    truth, f = p["slope_db_per_year"], nm.fit(d)
    rows = [_row(check, "M3", truth, f.slope, f.slope_se)]
    model, e = intensity(d, c.settings["r3"]["intensity_predictors"])
    weights = {
        "unweighted": np.ones(len(e)),
        "weighted": truncate(1 / e.intensity.to_numpy(), c.settings["r3"]["truncation"]),
    }
    for name, w in weights.items():
        rows += [
            _row(check, f"{k}, {name}", truth, b, se)
            for k, (b, se) in weighted_slopes(e.assign(y=e.mtd_db), w).items()
        ]
    rows.append(
        {
            "check": check,
            "method": "hazard ratio per 5 dB of last change",
            "estimate": model.set_index("term").hazard_ratio["last_change"],
            "truth": np.nan,
            "se": np.nan,
        }
    )
    return [x | {"replicate": r} for x in rows]


def returners_job(c: Context, r: int) -> list[dict]:
    """R3: does weighting restore the mean gain if returning depends on a recorded or an unrecorded value?"""
    s, rows = c.settings["validation"]["selection"], []
    rng, n = np.random.default_rng([c.settings["run"]["seed"], 23, r]), s["patients"]
    for hidden in (False, True):
        x, u = rng.standard_normal((2, n))
        cause = u if hidden else x
        gain = s["gain"] + s["slope"] * cause + s["sd"] * rng.standard_normal(n)
        back = rng.random(n) < 1 / (1 + np.exp(-s["log_odds"] * cause))
        p = logistic(x[:, None], back, np.ones(n), x[:, None])
        w = truncate(1 / p[back], c.settings["r3"]["truncation"])
        check = "R3, return depends on " + ("an unrecorded value" if hidden else "a recorded value")
        for name, v in (("unweighted", np.ones(back.sum())), ("weighted", w)):
            g = gain[back]
            m = (v * g).sum() / v.sum()
            rows.append(_row(check, name, s["gain"], m, np.sqrt((v**2 * (g - m) ** 2).sum()) / v.sum()))
    return [x | {"replicate": r} for x in rows]


def expected_failure(check: str, method: str) -> bool:
    """Combinations whose assumption is broken on purpose. They are shown to fail, not required to pass."""
    if "unseen true slope" in check or "an unrecorded value" in check:
        return True
    if check.startswith("R3") and "unweighted" in method:
        return True
    if "shifted by -0.5" in check:
        return "-0.5" not in method
    if "shifted by 0 dB" in check:
        return "-0.5" in method
    return "constant noise" in method


def summary(rows, settings) -> pd.DataFrame:
    """Bias, coverage and a verdict. The band and the limit were fixed in the settings."""
    v = settings["validation"]
    d = pd.DataFrame(rows)
    out = []
    for (check, method), p in d.groupby(["check", "method"], sort=False):
        n, truth = len(p), p.truth.mean()
        error = p.estimate - p.truth
        mcse = error.std(ddof=1) / np.sqrt(n)
        slope = p.se.notna().all()
        # In R1 the target is the complete-data estimate of the same data set. Coverage is of its average.
        coverage = ((p.estimate - truth).abs() <= Z * p.se).mean() if slope else np.nan
        limit = max(3 * mcse, v["bias_limit"] * abs(truth)) if slope else np.nan
        ok = abs(error.mean()) <= limit and v["coverage_band"][0] <= coverage <= v["coverage_band"][1]
        aim = "assumption broken on purpose" if expected_failure(check, method) else "should hold"
        verdict = "described" if not slope else "recovered" if ok else "not recovered"
        out.append(
            {
                "check": check,
                "method": method,
                "replicates": n,
                "truth": truth,
                "mean_estimate": p.estimate.mean(),
                "bias": error.mean(),
                "bias_mcse": mcse,
                "empirical_sd": p.estimate.std(ddof=1),
                "mean_se": p.se.mean(),
                "coverage": coverage,
                "aim": aim,
                "verdict": verdict,
                "not_converged": int(p.converged.eq(False).sum()) if "converged" in p else 0,
            }
        )  # noqa: E712
    return pd.DataFrame(out)
