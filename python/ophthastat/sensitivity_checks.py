"""The plan's checks R1 to R6 on development patients. Every function returns aggregate rows only.

Each job is a top-level function of a ``Context``, so that jobs can run in any order on any worker.
"""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import optimize, stats

from . import noise_model as nm
from .reliability import lines, slope_reliability
from .risk_benchmarks import logistic, patient_weights
from .sensitivity_data import Inputs, X, fit_h3
from .visit_timing import timing_rows

SLOPE = "Mean slope (dB/year)"
RELIABILITY = "Median reliability of a slope from 2 to 3 years"
Z = stats.norm.ppf(0.975)


@dataclass
class Context:
    settings: dict
    inputs: Inputs


def slope_row(f, **labels) -> dict:
    return labels | {
        "measure": SLOPE,
        "estimate": f.slope,
        "se": f.slope_se,
        "low": f.slope - Z * f.slope_se,
        "high": f.slope + Z * f.slope_se,
        "exams": f.exams,
        "converged": f.converged,
    }


def counts(d) -> dict:
    return {"patients": d.patient_id.nunique(), "eyes": d.eye_id.nunique()}


# Any version of the cohort ------------------------------------------------------------------------


def score_variant(c: Context, name: str, rule: dict) -> list[dict]:
    """M3's slope, both H1 gains, H2 on the stored forecasts and H3, for one version of the rules."""
    i = c.inputs
    v = i.main if name == "main" else i.variant(name, rule)
    rows, only = [], rule.get("only")
    if only != "forecast":
        rows.append(slope_row(nm.fit(v.rate)) | counts(v.rate))
        rows.append(i.h3(v.risk) | {"exams": int(v.risk.later_exams.sum())})
    # Training exams follow the changed rules too, except where only the forecast task changes.
    train = i.main.rate if only == "forecast" else v.rate
    tasks = v.tasks[v.tasks.patient_id.isin(i.folds.index)]
    f, fits = i.cross_validated(train, tasks, v.history)
    exams = int(v.history.eye_id.isin(tasks.eye_id).sum()) + len(tasks)
    ok = all(x.converged for x in fits)
    rows += [r | {"exams": exams, "converged": ok} for r in i.gains(i.losses(f, tasks, v.history, v.targets))]
    history = rule.get("forecast", {}).get("minimum_history_fields")
    task = f"min{history}" if history else "min3"
    known = i.h2_rows(task).eye_id
    same_task = name in ("main", "cutoff_4", "cutoff_6", "linked_removed", "years_3", "fields_5") or history
    if same_task:  # the landmark and target of each eye are those of the stored forecasts
        eyes = set(known) & set(v.tasks.eye_id)
        if name in ("years_3", "fields_5"):
            eyes &= set(v.rate.eye_id)
        rows.append(i.h2(eyes, task=task))
    return [{"variant": name} | r for r in rows]


# R1. Values that were never recorded --------------------------------------------------------------


def unrecorded(rate: pd.DataFrame, horizon: float) -> pd.DataFrame:
    """One exam a year after each eye's last one, up to the horizon."""
    last = rate.groupby(["patient_id", "eye_id"], as_index=False).t.max()
    n = np.maximum(np.floor(horizon - last.t + 1e-9).astype(int), 0)
    rows = last.loc[last.index.repeat(n)].reset_index(drop=True)
    since = rows.groupby("eye_id").cumcount() + 1.0
    return rows.assign(since=since, t=rows.t + since)


def _line_covariance(patient, eye, t, eyes):
    a, ab = np.add.outer(t, t), np.multiply.outer(t, t)
    same = np.equal.outer(eyes, eyes)
    return (patient[0, 0] + patient[0, 1] * a + patient[1, 1] * ab) + same * (
        eye[0, 0] + eye[0, 1] * a + eye[1, 1] * ab
    )


def matrices(p) -> tuple:
    def one(level):
        a, b = p[f"{level}_intercept_sd"], p[f"{level}_slope_sd"]
        r = p[f"{level}_correlation"]
        r = 0.0 if r is None or np.isnan(r) else r
        return np.array([[a * a, r * a * b], [r * a * b, b * b]])

    return one("patient"), one("eye")


def impute(rng, seen: pd.DataFrame, gone: pd.DataFrame, p: dict, fixed=None) -> np.ndarray:
    """One draw of the unrecorded exams given everything recorded for the patient, under M3.

    ``fixed`` gives the means of recorded and unrecorded exams if the model has more fixed effects.
    """
    patient, eye = matrices(p)
    mean = fixed or (
        p["intercept_db"] + p["slope_db_per_year"] * seen.t.to_numpy(),
        p["intercept_db"] + p["slope_db_per_year"] * gone.t.to_numpy(),
    )
    out = np.empty(len(gone))
    a, b = seen.groupby("patient_id").indices, gone.groupby("patient_id").indices
    t0, t1 = seen.t.to_numpy(), gone.t.to_numpy()
    e0, e1 = seen.eye_id.to_numpy(), gone.eye_id.to_numpy()
    residual = seen.y.to_numpy() - mean[0]
    for who, rows in b.items():
        own = a[who]
        k = len(own)
        t, e = np.r_[t0[own], t1[rows]], np.r_[e0[own], e1[rows]]
        v = _line_covariance(patient, eye, t, e) + np.eye(len(t)) * p["residual_sd"] ** 2
        w = np.linalg.solve(v[:k, :k], v[:k, k:])
        centre, spread = w.T @ residual[own], v[k:, k:] - w.T @ v[:k, k:]
        root = np.linalg.cholesky(spread + 1e-9 * np.eye(len(rows)))
        out[rows] = mean[1][rows] + centre + root @ rng.standard_normal(len(rows))
    return out


def rubin(estimates, variances) -> dict:
    m, q, w = len(estimates), np.mean(estimates), np.mean(variances)
    b = np.var(estimates, ddof=1)
    total = w + (1 + 1 / m) * b
    df = (m - 1) * (1 + w / ((1 + 1 / m) * b)) ** 2 if b > 0 else 1e6
    half = stats.t.ppf(0.975, df) * np.sqrt(total)
    return {
        "estimate": q,
        "se": np.sqrt(total),
        "low": q - half,
        "high": q + half,
        "share_from_missing": (1 + 1 / m) * b / total,
    }


def imputed_slopes(rate, draws, horizon, shifts, m, seed) -> list[tuple]:
    """One imputation, analysed under every (kind, value) of the shift."""
    gone, rng = unrecorded(rate, horizon), np.random.default_rng([seed, int(10 * horizon), m])
    if gone.empty:
        raise ValueError("no exam is missing before this horizon")
    base, out, start = impute(rng, rate, gone, draws), [], None
    for kind, value in shifts:
        moved = base + (value if kind == "shift" else value * gone.since.to_numpy())
        f = nm.fit(pd.concat([rate[["patient_id", "eye_id", "t", "y"]], gone.assign(y=moved)]), start=start)
        start = f.start
        out.append((horizon, kind, value, m, f.slope, f.slope_se**2, len(gone) / (len(gone) + len(rate))))
    return out


def r1_shifts(s) -> list[tuple]:
    values = s["r1"]["shifts_db"] + s["r1"]["wider_shifts_db"]
    return [("shift", v) for v in values] + [("drift", v) for v in s["r1"]["drift_db_per_year"]]


def r1_rate(c: Context, horizon: float, m: int) -> list[tuple]:
    i = c.inputs
    if i.invented:
        p = nm.fit(i.main.rate).row()
    else:
        d = pd.read_parquet(i.project.root / "artifacts/phase2/r/parameter_bootstrap.parquet")
        p = d[~d.failed].iloc[m].to_dict()
    return imputed_slopes(i.main.rate, p, horizon, r1_shifts(c.settings), m, c.settings["run"]["seed"])


def folded(shift, sd):
    """E|N(shift, sd^2)|."""
    return sd * np.sqrt(2 / np.pi) * np.exp(-((shift / sd) ** 2) / 2) + shift * (
        1 - 2 * stats.norm.cdf(-shift / sd)
    )


def without_target(i: Inputs) -> tuple:
    """Eyes with a landmark but no exam one to three years later, with their history up to the landmark."""
    rule = i.project.study["forecast"]
    exams = i.clean()
    enough = exams[
        (exams.position >= rule["minimum_history_fields"]) & (exams.t >= rule["minimum_history_years"] - 1e-9)
    ]
    marks = enough.groupby("eye_id", as_index=False).first()
    marks = marks.rename(columns={"t": "landmark_t", "position": "history_fields"})
    marks["has_target"] = marks.eye_id.isin(set(i.main.tasks.eye_id))
    own = exams.merge(marks[["eye_id", "landmark_t"]], on="eye_id")
    own = own[own.t <= own.landmark_t + 1e-9].assign(y=lambda d: d.mtd_db)
    return marks, own[["patient_id", "eye_id", "t", "y", "age_years"]]


def r1_forecasts(c: Context) -> list[dict]:
    """H1: expected losses for eyes without a target if their unseen exams were shifted.

    The unseen exam is centred on M3's own forecast (favours M3) or on M0's (favours M0), plus the shift.
    """
    i, r = c.inputs, c.settings["r1"]
    m = i.main
    f, _ = i.cross_validated(m.rate, m.tasks, m.history)
    seen = i.losses(f, m.tasks, m.history, m.targets)
    marks, own = without_target(i)
    lost = marks[~marks.has_target].assign(target_t=lambda d: d.landmark_t + r["forecast_gap_years"])
    history = own[own.eye_id.isin(lost.eye_id)]
    g, _ = i.cross_validated(m.rate, lost, history)
    unseen = i.losses(g, lost, history, pd.Series(0.0, lost.eye_id))
    patients = pd.concat([seen, unseen]).patient_id
    rows = [
        {"part": "H1", "quantity": "eyes with a target", "value": len(seen)},
        {"part": "H1", "quantity": "eyes with a landmark and no target", "value": len(unseen)},
        {"part": "H1", "quantity": "patients with any landmark", "value": patients.nunique()},
    ]

    def expected(centre, shift):
        middle = (unseen["mean"] if centre == "M3" else unseen.m0) + shift
        loss = {
            k: folded((middle - unseen[k]).to_numpy(), unseen.sd.to_numpy()) for k in ("mean", "m0", "m1")
        }
        both = pd.concat(
            [
                seen[["patient_id", "abs_m0", "abs_m1", "abs_m3"]],
                unseen[["patient_id"]].assign(abs_m0=loss["m0"], abs_m1=loss["m1"], abs_m3=loss["mean"]),
            ]
        )
        return both.reset_index(drop=True)

    out = []
    for centre in ("M3", "M0"):
        for shift in r["shifts_db"] + r["wider_shifts_db"]:
            both = expected(centre, shift).assign(eye_id="")
            for row in i.gains(both):
                out.append({"part": "H1", "centre": centre, "kind": "shift", "value": shift} | row)
        for other, line in (("m0", 0.0), ("m0", c.settings["run"]["thresholds"]["h1_mae_db"]), ("m1", 0.0)):

            def gap(x, other=other, line=line, centre=centre):
                d = expected(centre, x)
                return (d[f"abs_{other}"] - d.abs_m3).groupby(d.patient_id).mean().mean() - line

            for low, high, way in (
                (0.0, r["h1_search_db"][1], "upward"),
                (r["h1_search_db"][0], 0.0, "downward"),
            ):
                crosses = gap(low) * gap(high) < 0
                out.append(
                    {
                        "part": "H1",
                        "centre": centre,
                        "kind": f"tipping point, {way}",
                        "measure": f"MAE gain over {other.upper()} reaches {line:g} dB",
                        "value": optimize.brentq(gap, low, high) if crosses else np.nan,
                        "note": "" if crosses else "not reached in the range searched",
                    }
                )
    # H2 cannot be refitted. How large would the gain among unseen eyes have to be?
    h2 = i.h2()
    n_seen, n_all = m.tasks.patient_id.nunique(), patients.nunique()
    for line in (0.0, c.settings["run"]["thresholds"]["h2_crps_db"]):
        out.append(
            {
                "part": "H2",
                "kind": "tipping point",
                "measure": f"CRPS gain of M4 reaches {line:g} dB",
                "value": (line * n_all - h2["estimate"] * n_seen) / (n_all - n_seen),
                "note": "gain needed among patients without any target",
            }
        )
    return rows + out


def r1_risk(c: Context) -> list[dict]:
    """H3 if eyes without a later slope followed the fitted rule with another level or strength."""
    i, r = c.inputs, c.settings["r1"]
    d = i.h3_predictions(i.main.risk)
    full = fit_h3(i.main.risk)
    clean = i.clean()
    first = clean[clean.position <= 2].groupby(["patient_id", "eye_id"])
    base = first.agg(
        age=("age_years", "first"), mtd=("mtd_db", "mean"), psd=("psd_db", lambda x: x.mean(skipna=False))
    )
    base = base.reset_index().dropna()
    base = base[~base.eye_id.isin(set(d.eye_id))].reset_index(drop=True)
    base = base.assign(age=(base.age - 60) / 10, mtd=(base.mtd + 6) / 5, psd=(base.psd - 4) / 3)
    fitted = np.column_stack([np.ones(len(base)), base[X]]) @ full["beta"]
    centre, noise = d.base.mean(), ((d.y - d["mean"]) ** 2).mean()
    rows = [
        {"part": "H3", "quantity": "eyes with a later slope", "value": len(d)},
        {"part": "H3", "quantity": "eyes without a later slope", "value": len(base)},
    ]
    seen = pd.DataFrame({"p": d.patient_id, "e": (d["mean"] - d.y) ** 2, "b": (d.base - d.y) ** 2})

    def r2(shift, strength):
        true = centre + strength * (fitted - centre) + shift
        new = pd.DataFrame(
            {"p": base.patient_id, "e": (fitted - true) ** 2 + noise, "b": (centre - true) ** 2 + noise}
        )
        p = pd.concat([seen, new]).groupby("p").mean()
        return 1 - p.e.sum() / p.b.sum(), len(p)

    for shift in r["h3_slope_shifts"]:
        for strength in r["h3_strength"]:
            value, n = r2(shift, strength)
            rows.append(
                {
                    "part": "H3",
                    "kind": "assumed",
                    "value": shift,
                    "strength": strength,
                    "measure": "R2 of H3",
                    "estimate": value,
                    "patients": n,
                }
            )
    line = c.settings["run"]["thresholds"]["h3_r2"]
    top = optimize.minimize_scalar(lambda k: -r2(0.0, k)[0], bounds=(0, 20), method="bounded").x
    crosses = r2(0.0, top)[0] > line
    rows.append(
        {
            "part": "H3",
            "kind": "tipping point",
            "measure": f"R2 reaches {line:g}",
            "value": optimize.brentq(lambda k: r2(0.0, k)[0] - line, 0, top) if crosses else np.nan,
            "note": "strength of prediction needed among eyes without a later slope",
        }
    )
    return rows


# R2. Early and late -------------------------------------------------------------------------------


def grouped_slopes(d, labels, cuts=()) -> tuple:
    """M3 with its own level and slope for each group; one set of variances."""
    names = list(dict.fromkeys(labels))
    names.sort()
    columns = {f"g{k}": (labels == n).astype(float) for k, n in enumerate(names)}
    x = np.column_stack([v for v in columns.values()] + [v * d.t.to_numpy() for v in columns.values()])
    noise = nm.Noise()
    blocks = list(nm._blocks(d, x, noise, 6))
    best = nm._maximise(blocks, noise, False, nm._start(noise, False))
    f = nm._finish(best, blocks, noise, False, ("one", "t"))
    k = len(names)
    return names, f.beta[k:], f.cov[k:, k:], f


def r2_patterns(c: Context) -> list[dict]:
    i, s = c.inputs, c.settings["r2"]
    d = i.main.rate
    years = d.groupby("eye_id").t.transform("max")
    a, b = s["groups_years"]
    rows = []
    label = np.select(
        [years < a, years < b],
        [f"1: under {a:g} years", f"2: {a:g} to {b:g} years"],
        f"3: {b:g} years or more",
    )
    early = np.where(years < s["early_leaver_years"], "early leaver", "late leaver")
    window = d.t <= s["window_years"]
    enough = d[window].groupby("eye_id").t.agg(["size", "max"])
    enough = enough.index[(enough["size"] >= 3) & (enough["max"] >= 1)]
    window &= d.eye_id.isin(enough)
    for what, use, lab in (
        ("whole follow-up", np.ones(len(d), bool), label),
        (f"first {s['window_years']:g} years only", window.to_numpy(), label),
        ("whole follow-up", np.ones(len(d), bool), early),
        (f"first {s['window_years']:g} years only", window.to_numpy(), early),
    ):
        part, groups = d[use].reset_index(drop=True), pd.Series(lab[use])
        names, beta, cov, f = grouped_slopes(part, groups.to_numpy())
        for k, n in enumerate(names):
            own = part[(groups == n).to_numpy()]
            se = np.sqrt(cov[k, k])
            rows.append(
                {
                    "analysis": what,
                    "group": n,
                    "measure": SLOPE,
                    "estimate": beta[k],
                    "se": se,
                    "low": beta[k] - Z * se,
                    "high": beta[k] + Z * se,
                    "exams": len(own),
                }
                | counts(own)
            )
        # Slopes averaged over the patterns, each patient counting once.
        share = pd.DataFrame(
            {"p": part.patient_id, "g": groups.to_numpy(), "e": part.eye_id}
        ).drop_duplicates("e")
        share["w"] = 1 / share.groupby("p").e.transform("size")
        w = share.groupby("g").w.sum().reindex(names).to_numpy()
        w = w / w.sum()
        for kind, v in (
            ("average over groups", w),
            ("last minus first group", np.eye(len(names))[-1] - np.eye(len(names))[0]),
        ):
            e, se = v @ beta, np.sqrt(v @ cov @ v)
            rows.append(
                {
                    "analysis": what,
                    "group": f"{kind} ({len(names)} groups)",
                    "measure": SLOPE,
                    "estimate": e,
                    "se": se,
                    "low": e - Z * se,
                    "high": e + Z * se,
                    "exams": len(part),
                }
                | counts(part)
            )
    rows.append(
        slope_row(nm.fit(d[window].reset_index(drop=True)), analysis="first 3 years only", group="everyone")
        | counts(d[window])
    )
    return rows


def halves(d, minimum_years, exams) -> pd.DataFrame:
    """Slope of the first and of the second half of follow-up, within eyes followed for long."""
    last = d.groupby("eye_id").t.transform("max")
    d = d[last >= minimum_years]
    middle = d.groupby("eye_id").t.transform("max") / 2
    parts = []
    for part in (d[d.t <= middle], d[d.t > middle]):
        s = lines(part)
        parts.append(s[(s.exams >= exams) & (s.years >= 1)].set_index(["patient_id", "eye_id"]))
    return parts[0].join(parts[1], how="inner", lsuffix="_first", rsuffix="_second").reset_index()


def clustered_mean(value, patient) -> dict:
    p = pd.Series(np.asarray(value)).groupby(np.asarray(patient)).mean()
    se = p.std() / np.sqrt(len(p))
    q = stats.t.ppf(0.975, len(p) - 1)
    return {
        "estimate": p.mean(),
        "se": se,
        "low": p.mean() - q * se,
        "high": p.mean() + q * se,
        "patients": len(p),
        "eyes": len(np.asarray(value)),
    }


def r2_within(c: Context) -> list[dict]:
    """Early and late slopes of the same eyes, forecasts by follow-up, and precision by length."""
    i, s = c.inputs, c.settings["r2"]
    d, rows = i.main.rate, []
    h = halves(d, s["long_followup_years"], s["exams_per_half"])
    # Equal weights are at the mercy of short halves, so inverse-variance weights are shown as well.
    precise = 1 / (1 / h.sxx_first + 1 / h.sxx_second)
    name = f"same eyes, {s['long_followup_years']:g} years or more"
    for half in ("first", "second"):
        rows.append(
            {"analysis": name, "group": f"{half} half", "measure": "Least-squares slope (dB/year)"}
            | clustered_mean(h[f"slope_{half}"], h.patient_id)
        )
    change = h.slope_second - h.slope_first
    rows.append(
        {"analysis": name, "group": "second minus first half", "measure": "Least-squares slope (dB/year)"}
        | clustered_mean(change, h.patient_id)
    )
    beta = (precise * change).sum() / precise.sum()
    score = (precise * (change - beta)).groupby(h.patient_id).sum()
    se = np.sqrt((score**2).sum()) / precise.sum()
    rows.append(
        {
            "analysis": name,
            "group": "second minus first half, weighted by precision",
            "measure": "Least-squares slope (dB/year)",
            "estimate": beta,
            "se": se,
            "low": beta - Z * se,
            "high": beta + Z * se,
        }
        | counts(h)
    )
    last = d.groupby("eye_id").t.max()
    a, b = s["groups_years"]
    m = i.main
    f, _ = i.cross_validated(m.rate, m.tasks, m.history)
    losses = i.losses(f, m.tasks, m.history, m.targets)
    total = losses.eye_id.map(last)
    p = nm.fit(d).row()
    spread = np.hypot(p["patient_slope_sd"], p["eye_slope_sd"])
    s2 = lines(d)
    for low, high in ((0, a), (a, b), (b, 99)):
        label = f"{low:g} to {high:g} years" if high < 99 else f"{low:g} years or more"
        part = losses[(total >= low) & (total < high)].reset_index(drop=True)
        rows += [{"analysis": "forecasts by total follow-up", "group": label} | r for r in i.gains(part)]
        rows.append({"analysis": "forecasts by total follow-up", "group": label} | i.h2(part.eye_id))
        own = s2[(s2.years >= low) & (s2.years < high)]
        r = slope_reliability(spread, p["residual_sd"], own.sxx)
        rows.append(
            {
                "analysis": "precision by total follow-up",
                "group": label,
                "measure": "Median reliability of a slope",
                "estimate": r.median(),
                "low": r.quantile(0.25),
                "high": r.quantile(0.75),
            }
            | counts(own)
        )
    return rows


# R3. Informative timing and returners ---------------------------------------------------------------


def cox(z, wait, steps=30) -> tuple:
    """Hazard of the next exam by time since the last one, all waits observed. Breslow ties.

    Returns log hazard ratios and the score of every row, for patient-level variances.
    """
    order = np.argsort(-wait, kind="stable")
    x, w = z[order], wait[order]
    ends = np.r_[np.flatnonzero(w[1:] != w[:-1]), len(w) - 1]  # last row of each tie, longest wait first
    at = ends[np.searchsorted(ends, np.arange(len(w)))]
    beta = np.zeros(x.shape[1])
    for _ in range(steps):
        r = np.exp(x @ beta)
        s0 = np.cumsum(r)[at]
        s1 = np.cumsum(r[:, None] * x, 0)[at]
        s2 = np.cumsum(r[:, None, None] * x[:, :, None] * x[:, None, :], 0)[at]
        mean = s1 / s0[:, None]
        score = (x - mean).sum(0)
        info = (s2 / s0[:, None, None] - mean[:, :, None] * mean[:, None, :]).sum(0)
        step = np.linalg.solve(info, score)
        beta = beta + step
        if np.abs(step).max() < 1e-9:
            break
    r = np.exp(x @ beta)
    mean = (np.cumsum(r[:, None] * x, 0) / np.cumsum(r)[:, None])[at]
    s0 = np.cumsum(r)[at]
    # Lin-Wei residuals: own event minus the expected events while at risk (events with a shorter wait).
    back0 = np.cumsum((1 / s0)[::-1])[::-1]
    back1 = np.cumsum((mean / s0[:, None])[::-1], 0)[::-1]
    first = np.r_[0, ends[:-1] + 1][np.searchsorted(ends, np.arange(len(w)))]
    residual = (x - mean) - r[:, None] * (x * back0[first][:, None] - back1[first])
    out = np.empty_like(residual)
    out[order] = residual
    return beta, np.linalg.inv(info), out


def intensity(exams: pd.DataFrame, predictors) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Model of the wait after each exam from the second on, and the relative intensity of every exam.

    ``exams`` has patient_id, eye_id, t, position, age_years and mtd_db. The final wait of an eye has no
    recorded end, so it is left out: the model describes waits that ended with an exam.
    """
    rows = timing_rows(exams, 5.0)
    used = rows.dropna(subset=["log_wait", *predictors])
    z = used[predictors].to_numpy(float)
    middle = z.mean(0)
    beta, inverse, residual = cox(z - middle, np.exp(used.log_wait.to_numpy()))
    scores = pd.DataFrame(residual).groupby(used.patient_id.to_numpy()).sum().to_numpy()
    n = len(scores)
    v = inverse @ (scores.T @ scores) @ inverse * n / (n - 1)
    se = np.sqrt(np.diag(v))
    model = pd.DataFrame({"term": predictors, "log_hazard_ratio": beta, "se": se})
    for k, sign in (("low", -1), ("high", 1)):
        model[f"hazard_ratio_{k}"] = np.exp(beta + sign * Z * se)
    model.insert(1, "hazard_ratio", np.exp(beta))
    model = model.assign(waits=len(used), patients=n)
    # The intensity that led to an exam depends on the state after the exam before it.
    after = pd.Series(np.exp((rows[predictors].to_numpy(float) - middle) @ beta), rows.index)
    lead = pd.DataFrame({"eye_id": rows.eye_id, "position": rows.position + 1, "intensity": after})
    return model, exams.merge(lead, on=["eye_id", "position"], how="left").fillna({"intensity": 1.0})


def truncate(w, limits):
    w = np.clip(w, *np.quantile(w, limits))
    return w / w.mean()


def effective(w) -> float:
    return float(w.sum() ** 2 / (w**2).sum())


def weighted_slopes(d: pd.DataFrame, w) -> dict[str, tuple]:
    """Population-average line, and slopes within eyes, with patient-level sandwich variances."""
    w, t, y = np.asarray(w, float), d.t.to_numpy(float), d.y.to_numpy(float)
    who, eye = pd.factorize(d.patient_id)[0], pd.factorize(d.eye_id)[0]
    out = {}
    x = np.column_stack([np.ones(len(d)), t])
    bread = np.linalg.inv((x * w[:, None]).T @ x)
    beta = bread @ (x * w[:, None]).T @ y
    scores = np.zeros((who.max() + 1, 2))
    np.add.at(scores, who, x * (w * (y - x @ beta))[:, None])
    v = bread @ (scores.T @ scores) @ bread
    out["population line"] = beta[1], np.sqrt(v[1, 1])
    total = np.bincount(eye, w)
    tc = t - (np.bincount(eye, w * t) / total)[eye]
    yc = y - (np.bincount(eye, w * y) / total)[eye]
    sxx = (w * tc * tc).sum()
    b = (w * tc * yc).sum() / sxx
    scores = np.bincount(who, w * tc * (yc - b * tc))
    out["within eyes"] = b, np.sqrt((scores**2).sum()) / sxx
    return out


def r3_timing(c: Context, which: str) -> dict:
    """Slopes with and without inverse-intensity weights, for one set of predictors of the wait."""
    i, s = c.inputs, c.settings["r3"]
    predictors = s["intensity_predictors"] if which == "plan" else s["wider_predictors"]
    clean = i.clean()[["patient_id", "eye_id", "t", "position", "age_years", "mtd_db"]]
    model, exams = intensity(clean, predictors)
    d = (
        exams[exams.eye_id.isin(set(i.main.rate.eye_id))]
        .rename(columns={"mtd_db": "y"})
        .reset_index(drop=True)
    )
    raw = 1 / d.intensity.to_numpy()
    rows, about = [], []
    plain = weighted_slopes(d, np.ones(len(d)))
    for limits in [s["truncation"], *s["other_truncations"]]:
        w = truncate(raw, limits)
        name = f"{limits[0]:.0%} to {limits[1]:.0%}"
        about.append(
            {
                "weights": "inverse intensity",
                "predictors": which,
                "truncation": name,
                "rows": len(w),
                "effective_rows": effective(w),
                "smallest": w.min(),
                "largest": w.max(),
                "share_above_3": (w > 3).mean(),
                "raw_smallest": (raw / raw.mean()).min(),
                "raw_largest": (raw / raw.mean()).max(),
                "sd": w.std(),
            }
        )
        weighted = weighted_slopes(d, w)
        for k in plain:
            for label, (b, se) in (("unweighted", plain[k]), ("weighted", weighted[k])):
                if label == "unweighted" and limits is not s["truncation"]:
                    continue
                rows.append(
                    {
                        "analysis": k,
                        "predictors": which,
                        "weights": label,
                        "measure": SLOPE,
                        "truncation": name if label == "weighted" else "",
                        "estimate": b,
                        "se": se,
                        "low": b - Z * se,
                        "high": b + Z * se,
                    }
                    | counts(d)
                )
    q = np.quantile(raw / raw.mean(), np.linspace(0, 1, 101))
    curve = pd.DataFrame(
        {"weights": "inverse intensity", "predictors": which, "percentile": range(101), "weight": q}
    )
    return {"slopes": rows, "weights": about, "model": model.assign(predictors=which), "curve": curve}


def _logit(x, seen, w):
    return logistic(x, seen, w, x)


def standard(x):
    return (x - x.mean(0)) / x.std(0)


def r3_returners(c: Context, first: int, count: int) -> dict:
    """H1 and H2 with weights for having a target, and slopes with weights for enough follow-up.

    Resample 0 is the sample itself. The weights are fitted again in every resample of patients.
    """
    i, s = c.inputs, c.settings["r3"]
    m = i.main
    marks, own = without_target(i)
    own = own.sort_values(["eye_id", "t"])
    g = own.groupby("eye_id")
    marks = marks.set_index("eye_id")
    marks["last_mtd"], marks["mean_mtd"] = g.y.last(), g.y.mean()
    marks["last_change"] = g.y.apply(lambda y: y.iloc[-1] - y.iloc[-2])
    marks["age_decades"] = g.age_years.last() / 10
    marks = marks.reset_index()
    f, _ = i.cross_validated(m.rate, m.tasks, m.history)
    losses = i.losses(f, m.tasks, m.history, m.targets).set_index("eye_id")
    marks["m0"], marks["m1"] = (
        marks.eye_id.map(losses.abs_m0 - losses.abs_m3),
        marks.eye_id.map(losses.abs_m1 - losses.abs_m3),
    )
    marks["h2"] = marks.eye_id.map(i.h2_rows().set_index("eye_id").gain)
    # Reaching the rate cohort at all, among eyes that meet the baseline rule.
    clean = i.clean()
    base = (
        clean[clean.position <= 2]
        .groupby(["patient_id", "eye_id"])
        .agg(
            baseline_mtd=("mtd_db", "mean"),
            one=("mtd_db", "first"),
            two=("mtd_db", "last"),
            age=("age_years", "first"),
        )
    )
    base = base.assign(baseline_change=base.two - base.one, age_decades=base.age / 10).reset_index()
    slope = lines(m.rate).set_index("eye_id")
    base["sxy"], base["sxx"] = base.eye_id.map(slope.slope * slope.sxx), base.eye_id.map(slope.sxx)
    base["kept"] = base.sxx.notna()
    people = np.array(sorted(set(marks.patient_id) | set(base.patient_id)))
    where_m, where_b = np.searchsorted(people, marks.patient_id), np.searchsorted(people, base.patient_id)
    xm, xb = (
        standard(marks[s["return_predictors"]].to_numpy(float)),
        standard(base[s["entry_predictors"]].to_numpy(float)),
    )
    eye_m, eye_b = patient_weights(marks.patient_id), patient_weights(base.patient_id)
    seen_m, seen_b = marks.has_target.to_numpy(bool), base.kept.to_numpy(bool)
    out, about, curves = [], [], []
    for b in range(first, first + count):
        k = (
            np.ones(len(people))
            if b == 0
            else np.bincount(
                np.random.default_rng([c.settings["run"]["seed"], 3, b]).integers(
                    0, len(people), len(people)
                ),
                minlength=len(people),
            )
        )
        for part, x, seen, where, eye in (
            ("target", xm, seen_m, where_m, eye_m),
            ("entry", xb, seen_b, where_b, eye_b),
        ):
            use = k[where] > 0
            p = np.full(len(x), np.nan)
            p[use] = _logit(x[use], seen[use], (k[where] * eye)[use])
            keep = use & seen
            raw = 1 / p[keep]
            w = truncate(raw, s["truncation"])
            if b == 0:
                about.append(
                    {
                        "weights": f"inverse probability: {part}",
                        "predictors": "plan" if part == "target" else "extension",
                        "truncation": "1% to 99%",
                        "rows": len(w),
                        "effective_rows": effective(w),
                        "smallest": w.min(),
                        "largest": w.max(),
                        "share_above_3": (w > 3).mean(),
                        "raw_smallest": raw.min() / raw.mean(),
                        "raw_largest": raw.max() / raw.mean(),
                        "sd": w.std(),
                        "share_seen": seen.mean(),
                        "smallest_probability": p.min(),
                    }
                )
                curves.append(
                    pd.DataFrame(
                        {
                            "weights": f"inverse probability: {part}",
                            "predictors": part,
                            "percentile": range(101),
                            "weight": np.quantile(raw / raw.mean(), np.linspace(0, 1, 101)),
                        }
                    )
                )
            count_k = k[where][keep]
            if part == "target":
                d = marks[keep]
                size = 1 / d.groupby("patient_id").eye_id.transform("size").to_numpy()
                for name in ("m0", "m1", "h2"):
                    for label, v in (("unweighted", np.ones(len(w))), ("weighted", w)):
                        total = count_k * size * v
                        out.append((b, name, label, (total * d[name]).sum() / total.sum()))
            else:
                d = base[keep]
                for label, v in (("unweighted", np.ones(len(w))), ("weighted", w)):
                    out.append((b, "slope", label, (count_k * v * d.sxy).sum() / (count_k * v * d.sxx).sum()))
    return {"draws": out, "weights": about, "curves": curves}


# R4. Measurement noise ------------------------------------------------------------------------------


def noise_of(settings, name, serial_years=None) -> nm.Noise:
    r = settings["r4"]
    return nm.Noise(name, tuple(r["level_knots_db"]), serial_years or 1.0, r["t_df"], r["em_steps"])


def short_reliability(f, rate, years) -> dict:
    """Share of slope variance that is true variation, in eyes followed for 2 to 3 years."""
    d = nm.with_levels(rate, f.noise)
    last = d.groupby("eye_id").t.transform("max")
    share, true = [], f.patient[1, 1] + f.eye[1, 1]
    for _, e in d[last < years].groupby("eye_id"):
        t = e.t.to_numpy()
        w = (t - t.mean()) / ((t - t.mean()) ** 2).sum()
        level = np.full(len(t), e.level.iloc[0]) if "level" in e else None
        share.append(true / (true + w @ nm.noise_covariance(f, t, level) @ w))
    return {"estimate": float(np.median(share)), "eyes": len(share)}


def r4_noise(c: Context, name: str) -> dict:
    """The mean slope and M3's forecasts under another model of the noise."""
    i, m = c.inputs, c.inputs.main
    noise = noise_of(c.settings, name)
    f = (
        nm.best_serial(m.rate, noise, c.settings["r4"]["serial_years"])
        if name == "serial"
        else nm.fit(m.rate, noise)
    )
    noise = f.noise
    forecasts, fits = i.cross_validated(m.rate, m.tasks, m.history, noise)
    losses = i.losses(forecasts, m.tasks, m.history, m.targets)
    row = f.row()
    if "level_slopes" in f.extra:
        level = np.array([-24.0, -18.0, -12.0, -6.0, -2.0])
        for v, sd in zip(level, f.sigma * nm.relative_sd(level, noise, f.extra["level_slopes"]), strict=True):
            row[f"noise_sd_at_{-v:g}"] = sd
        row["level_slopes"] = " ".join(f"{v:.4f}" for v in f.extra["level_slopes"])
    rows = [{"noise": name} | slope_row(f) | counts(m.rate)]
    rows += [{"noise": name, "converged": all(x.converged for x in fits)} | r for r in i.gains(losses)]
    inside = (losses.y - losses["mean"]).abs() <= Z * losses.sd
    rows.append(
        {"noise": name, "measure": "Coverage of 95% forecast intervals"}
        | i.mean(inside.astype(float), losses)
    )
    rows.append({"noise": name, "measure": "CRPS (dB)"} | i.mean(losses.crps, losses))
    rows.append(
        {"noise": name, "measure": RELIABILITY}
        | short_reliability(f, m.rate, c.settings["r2"]["window_years"])
    )
    return {
        "rows": rows,
        "parameters": {"noise": name} | row,
        "crps": losses[["patient_id", "eye_id", "crps"]].assign(noise=name),
    }


def shape(d: pd.DataFrame, rule) -> dict:
    """Shape of least-squares slopes in eyes with enough exams."""
    s = lines(d)
    x = s.slope[(s.years >= rule["minimum_years"]) & (s.exams >= rule["minimum_exams"])].to_numpy()
    q = np.quantile(x, [0.05, 0.5, 0.95])
    return {
        "eyes": len(x),
        "sd": x.std(),
        "skewness": stats.skew(x),
        "quantile_skewness": (q[0] + q[2] - 2 * q[1]) / (q[2] - q[0]),
        "share_fast": (x < rule["fast_db_per_year"]).mean(),
    }


def shape_cases(parameters: pd.DataFrame, residuals: pd.DataFrame, settings, m4: dict) -> dict:
    """Worlds in which true slopes are normal and only the noise differs, and one with skewed slopes."""
    p = parameters.set_index("noise")
    r, cases = settings["r4"], {}
    knots = tuple(r["level_knots_db"])
    for name in p.index:
        kind = {"knots": knots}
        if isinstance(p.level_slopes.get(name), str):
            kind["level_slopes"] = [float(v) for v in p.level_slopes[name].split()]
        for k in ("same_day_share", "serial_share", "serial_years"):
            if k in p and np.isfinite(p.at[name, k]):
                kind[k] = p.at[name, k]
        own = p.loc[name].to_dict()
        if name == "heavy_tails":
            kind["df"] = r["t_df"]
            own["residual_sd"] = own["residual_sd"] * np.sqrt(r["t_df"] / (r["t_df"] - 2))
        cases[f"normal slopes, {name.replace('_', ' ')} noise"] = (own, "normal", kind)
    cuts = [-24.0, -18.0, -12.0, -6.0, -3.0]
    band = np.digitize(residuals.fitted, cuts)
    inflate = p.at["constant", "residual_sd"] / residuals.residual.std()  # fitted residuals are too small
    pools = {j: residuals.residual.to_numpy()[band == j] * inflate for j in np.unique(band)}
    base = p.loc["constant"].to_dict()
    cases["normal slopes, residuals of M3 resampled by level"] = (
        base,
        "normal",
        {"residuals": (cuts, pools)},
    )
    cases["skewed slopes as in M4, constant noise"] = (base | m4, "skewed", {})
    return cases


def r4_shapes(c: Context, name, case, first, count) -> list[dict]:
    parameters, slopes, kind = case
    rule, rows = c.settings["r4"]["skewness"], []
    for b in range(first, first + count):
        rng = np.random.default_rng([c.settings["run"]["seed"], 4, b])
        rows.append(
            {"world": name, "replicate": b}
            | shape(nm.synthetic(rng, c.inputs.main.rate, parameters, slopes, kind), rule)
        )
    return rows


# R6. One eye per patient ------------------------------------------------------------------------------


def chosen_eyes(eyes: pd.DataFrame, seed: int, draw: int) -> set:
    """A random eye per patient, from the seed and the patient number alone."""
    pairs = eyes[["patient_id", "eye_id"]].drop_duplicates().sort_values(["patient_id", "eye_id"])
    people = pairs.patient_id.drop_duplicates().to_numpy()
    u = pd.Series(np.random.default_rng([seed, 6, draw]).random(len(people)), people)
    place = pairs.groupby("patient_id").cumcount()
    size = pairs.groupby("patient_id").eye_id.transform("size")
    return set(pairs.eye_id[place == np.floor(pairs.patient_id.map(u) * size)])


def r6_one_eye(c: Context, draw: int) -> list[dict]:
    i, m, seed = c.inputs, c.inputs.main, c.settings["run"]["seed"]
    one = m.rate[m.rate.eye_id.isin(chosen_eyes(m.rate, seed, draw))].reset_index(drop=True)
    rows = [slope_row(nm.fit(one, one_eye=True)) | counts(one)]
    tasks = m.tasks[m.tasks.eye_id.isin(chosen_eyes(m.tasks, seed, draw))]
    history = m.history[m.history.eye_id.isin(tasks.eye_id)]
    f, _ = i.cross_validated(one, tasks, history)
    rows += i.gains(i.losses(f, tasks, history, m.targets))
    rows.append(i.h2(tasks.eye_id))
    rows.append(i.h3(m.risk[m.risk.eye_id.isin(chosen_eyes(m.risk, seed, draw))].reset_index(drop=True)))
    return [{"draw": draw} | r for r in rows]
