"""Jobs of Phase 4B: fit the three models, forecast the same later fields, score. Synthetic data only."""

from pathlib import Path

import numpy as np
from scipy import stats

from . import joint_data as data
from . import joint_model as jm
from .config import Project
from .scoring import crps_normal

A, B, C, C0 = "A", "B", "C", "C, noise link ignored"
MODELS = {
    A: "A: a line for each eye, fields only",
    B: "B: pooled, fields only",
    C: "C: pooled, fields and scans",
    C0: "C without a term for shared noise",
}
ALL = "all three"
SCHEDULE_LANDMARK = [7]  # the schedules in the settings describe the first seven visits


class UnequalOutcomesError(ValueError):
    """The models were not scored on the same fields."""


# Fitting and scoring ------------------------------------------------------------


def fit_all(training: jm.Cohort) -> dict:
    b = jm.fit(training, False)
    c = jm.fit(training, True)
    c0 = c
    if c.problem.noise_link:
        c0 = jm.fit(training, True, noise_link=False, start=c.theta[:-1])
    return {A: jm.line_noise(training), B: b, C: c, C0: c0}


def predict(model, fitted, history, landmark, targets) -> jm.Forecast:
    if model == A:
        return jm.forecast_lines(fitted, history, landmark, targets)
    p = fitted.parameters if isinstance(fitted, jm.Fit) else fitted
    return jm.forecast(p, history, landmark, targets)


def score(f: jm.Forecast, measured, state, levels) -> dict:
    """Losses of every eye at every target. ``state`` is the noise-free value, known only here."""
    error = f.mean - measured
    out = {
        "absolute": np.abs(error),
        "squared": error**2,
        "bias": error,
        "crps": crps_normal(measured, f.mean, f.sd),
        "absolute_state": np.abs(f.state - state),
        "pit": stats.norm.cdf(measured, f.mean, f.sd),
    }
    for level in levels:
        half = stats.norm.ppf(0.5 + level / 2) * f.sd
        out[f"cover{level * 100:.0f}"] = (np.abs(error) <= half).astype(float)
        out[f"width{level * 100:.0f}"] = 2 * half
    return out


def score_rates(f: jm.Forecast, true) -> dict:
    error = f.rate - true
    return {
        "rate_squared": error**2,
        "rate_bias": error,
        "rate_cover95": (np.abs(error) <= stats.norm.ppf(0.975) * f.rate_sd).astype(float),
    }


def by_person(values: np.ndarray, patient: np.ndarray) -> np.ndarray:
    """Average over the eyes of a person, so that people count equally."""
    _, index, count = np.unique(patient, return_inverse=True, return_counts=True)
    shape = (count.reshape((-1,) + (1,) * (values.ndim - 1)),)
    total = np.zeros((len(count), *values.shape[1:]))
    np.add.at(total, index, values)
    return total / shape[0]


def found_worst(estimate, true, share: float) -> float:
    """Share of the truly fastest eyes that are also among the fastest estimates."""
    n = max(1, round(share * len(true)))
    return len(set(np.argsort(estimate, kind="stable")[:n]) & set(np.argsort(true, kind="stable")[:n])) / n


def target_times(settings, landmark: float) -> list[tuple[str, float]]:
    s = settings["forecast"]
    out = [("1.5 years ahead", landmark + s["ahead_years"])]
    if out[0][1] < s["last_years"] - jm.EPS:
        out.append(("last visit", s["last_years"]))
    else:
        out.append(("last visit", out[0][1]))
    return out


def evaluate(
    settings, fitted: dict, test: jm.Cohort, truth: data.Truth, keep=None, landmarks=None
) -> list[dict]:
    """Every model on the same eyes, landmarks and targets. One entry per model and landmark.

    ``keep`` thins the history only, so the targets never depend on a schedule.
    """
    s, out = settings["forecast"], []
    for visit in landmarks or s["landmark_visits"]:
        landmark = float(test.field_t[visit - 1])
        times = target_times(settings, landmark)
        columns = [int(np.argmin(np.abs(test.field_t - t))) for _, t in times]
        measured, state = test.field[:, columns], truth.field[:, columns]
        if not np.isfinite(measured).all():
            raise UnequalOutcomesError("an eye has no field at a target visit")
        history = test.until(landmark)
        if keep is not None:
            history = history.keep(keep["fields"], keep["scans"])
        for model, f in fitted.items():
            done = predict(model, f, history, landmark, [t for _, t in times])
            if not np.isfinite(done.mean).all():
                raise UnequalOutcomesError(f"model {model} has no forecast for some eyes")
            out.append(
                {
                    "model": model,
                    "visit": visit,
                    "targets": [k for k, _ in times],
                    "scores": score(done, measured, state, s["coverage"]),
                    "rates": score_rates(done, truth.field_rate),
                    "rate": done.rate,
                }
            )
    return out


def flatten(done: list[dict], patient, true_rate, share: float) -> list[dict]:
    """Person-weighted means of one replicate."""
    rows = []
    worst = np.argsort(true_rate, kind="stable")[: max(1, round(share * len(true_rate)))]
    for d in done:
        rates = {k: float(by_person(v, patient).mean()) for k, v in d["rates"].items()}
        rates["worst_rate_bias"] = float(d["rates"]["rate_bias"][worst].mean())
        rates["worst_found"] = found_worst(d["rate"], true_rate, share)
        means = {k: by_person(v, patient).mean(axis=0) for k, v in d["scores"].items() if k != "pit"}
        for j, target in enumerate(d["targets"]):
            rows.append(
                {"model": d["model"], "visit": d["visit"], "target": target}
                | {k: float(v[j]) for k, v in means.items()}
                | rates
            )
    return rows


# Invented cohorts ------------------------------------------------------------


def best_possible(settings, case: dict) -> list[dict]:
    """Expected absolute error of B and C if every parameter were known. None if the truth is not Gaussian."""
    if {"severity", "scan_floor_um", "skewed_rates"} & set(case):
        return []
    people = settings["simulation"]["test"]
    sample, _ = data.generate(settings, case, {"one_eye": 1, "two_eyes": 1}, np.random.default_rng(0))
    weight = np.array([people["one_eye"], people["two_eyes"]]) / sum(people.values())
    p, rows = data.truth_parameters(case), []
    if not sample.same_visits:
        p = jm.Parameters(p.beta, p.patient, p.eye, p.noise)
    for visit in settings["forecast"]["landmark_visits"]:
        landmark = float(sample.field_t[visit - 1])
        history = sample.until(landmark).keep(case.get("field_visits"), case.get("scan_visits"))
        for model, q in ((B, p.fields_only()), (C, p)):
            f = jm.forecast(q, history, landmark, [t for _, t in target_times(settings, landmark)])
            for j, (target, _) in enumerate(target_times(settings, landmark)):
                value = np.sqrt(2 / np.pi) * (f.sd[:2, j] @ weight)
                rows.append({"model": model, "visit": visit, "target": target, "expected_mae": value})
    return rows


def known_quantities(case: dict) -> dict:
    return jm.quantities(data.truth_parameters(case))


def replicate(settings, name: str, r: int) -> dict:
    """One training cohort and one separate test cohort. The same random numbers serve every scenario."""
    case = data.scenario(settings, name)
    rng = np.random.default_rng([settings["run"]["seed"], 1, r])
    test, truth = data.generate(settings, case, settings["simulation"]["test"], rng, first=10_000)
    training, _ = data.generate(settings, case, case["training"], rng)
    if "training_visits" in case:
        training = data.shorten(training, case["training_visits"], rng)
    keep = {"fields": case.get("field_visits"), "scans": case.get("scan_visits")}
    fitted = fit_all(training.keep(keep["fields"], keep["scans"]))
    share = settings["forecast"]["worst_share"]
    done = evaluate(settings, fitted, test, truth, keep)
    at = {"scenario": name, "replicate": r}
    recovery = []
    for model in (B, C, C0):
        f = fitted[model]
        for k, (value, low, high) in jm.intervals(f, settings["run"]["interval"]).items():
            recovery.append(
                at
                | {"model": model, "quantity": k, "estimate": value, "low": low, "high": high}
                | {"converged": f.converged, "singular": f.singular, "iterations": f.iterations}
            )
    pit = [
        np.histogram(d["scores"]["pit"][:, 0], np.linspace(0, 1, 11))[0] for d in done if d["model"] in (B, C)
    ]
    forecasts = [at | row for row in flatten(done, test.patient, truth.field_rate, share)]
    schedules = []
    if name in settings["simulation"]["schedule_scenarios"]:
        for label, keep in settings["schedules"].items():
            part = evaluate(settings, {m: fitted[m] for m in (A, B, C)}, test, truth, keep, SCHEDULE_LANDMARK)
            for row in flatten(part, test.patient, truth.field_rate, share):
                schedules.append(at | {"schedule": label} | row)
    return {
        "recovery": recovery,
        "forecasts": forecasts,
        "schedules": schedules,
        "pit": {"scenario": name, B: sum(pit[0::2]), C: sum(pit[1::2])},
    }


# LEI-SFD ------------------------------------------------------------

LEI = None


def _lei(root, settings) -> data.Lei:
    global LEI
    if LEI is None:
        LEI = data.Lei(Project.load(Path(root)), settings["lei"]["expected"])
    return LEI


def lei_job(root, settings, variant: str, change: str, size: str, r: int) -> dict:
    """One division of the people into folds. ``change`` is none, broken_link or a kind of added noise.

    Population parameters come from four fifths of the people, forecasts are for the others.
    """
    lei, s = _lei(root, settings), settings["lei"]
    code = [variant != "true", ["none", "broken_link", *s["added_noise"]["kinds"]].index(change) > 1]
    rng = np.random.default_rng([settings["run"]["seed"], 2, *map(int, code), r])
    cohort, truth = lei.measured(variant), lei.truth(variant)
    if change == "broken_link":
        cohort = data.break_link(cohort, rng)
    elif change != "none":
        noise = s["added_noise"]
        cohort = data.add_noise(cohort, change, noise["sizes"][size], noise["persistence"], rng)
    fold = data.folds(cohort.patient, s["folds"], np.random.default_rng([settings["run"]["seed"], 3, r]))
    parts, schedules, state = [], {k: [] for k in settings["schedules"]}, []
    for k in range(s["folds"]):
        out = np.flatnonzero(fold == k)
        test, answer = cohort.take(out), truth.take(out)
        fitted = fit_all(cohort.take(np.flatnonzero(fold != k)))
        state.append((fitted[B].converged, fitted[C].converged, fitted[C0].converged, fitted[C].singular))
        parts.append((out, evaluate(settings, fitted, test, answer)))
        if variant == "reliable" and change == "none":
            few = {m: fitted[m] for m in (A, B, C)}
            for label, keep in settings["schedules"].items():
                schedules[label].append((out, evaluate(settings, few, test, answer, keep, SCHEDULE_LANDMARK)))
    at = {"variant": variant, "change": change, "size": size, "replicate": r}
    share = settings["forecast"]["worst_share"]
    people = np.unique(cohort.patient)
    whole = _join(parts, len(fold))
    result = {
        "at": at,
        "fits": np.array(state).sum(axis=0),
        "rows": [at | x for x in flatten(whole, cohort.patient, truth.field_rate, share)],
        "people": people,
        "by_person": {
            (d["model"], d["visit"]): {
                m: by_person(v, cohort.patient) for m, v in (d["scores"] | d["rates"]).items() if m != "pit"
            }
            for d in whole
        },
        "schedules": {},
        "rate": {(d["model"], d["visit"]): d["rate"] for d in whole},
    }
    for label, p in schedules.items():
        if p:
            result["schedules"][label] = {
                d["model"]: {
                    m: by_person(v, cohort.patient)
                    for m, v in (d["scores"] | d["rates"]).items()
                    if m != "pit"
                }
                for d in _join(p, len(fold))
            }
    return result


def _join(parts, eyes: int) -> list[dict]:
    """Put the folds back together in the order of the cohort."""
    out = []
    for i, d in enumerate(parts[0][1]):
        whole = {"model": d["model"], "visit": d["visit"], "targets": d["targets"]}
        for kind in ("scores", "rates"):
            whole[kind] = {}
            for m, v in d[kind].items():
                table = np.full((eyes, *v.shape[1:]), np.nan)
                for rows, done in parts:
                    table[rows] = done[i][kind][m]
                whole[kind][m] = table
        rate = np.full(eyes, np.nan)
        for rows, done in parts:
            rate[rows] = done[i]["rate"]
        whole["rate"] = rate
        out.append(whole)
    return out


def whole_fit(root, settings, variant: str) -> list[dict]:
    """Models B and C fitted to every synthetic person of one file, against the known truth."""
    lei = _lei(root, settings)
    cohort, truth = lei.measured(variant), lei.truth(variant)
    rows = []
    known = {
        "field_rate_mean": truth.field_rate.mean(),
        "field_rate_sd": truth.field_rate.std(ddof=1),
        "scan_rate_mean": truth.scan_rate.mean(),
        "scan_rate_sd": truth.scan_rate.std(ddof=1),
        "noise_link": 0.0,
    }
    if truth.field_rate.std() > 1e-9:
        known["rate_link"] = np.corrcoef(truth.field_rate, truth.scan_rate)[0, 1]
    for model, joint in ((B, False), (C, True)):
        f = jm.fit(cohort, joint)
        for k, (value, low, high) in jm.intervals(f, settings["run"]["interval"]).items():
            rows.append(
                {"variant": variant, "model": model, "quantity": k, "known": known.get(k, np.nan)}
                | {"estimate": value, "low": low, "high": high}
                | {"converged": f.converged, "singular": f.singular}
            )
    return rows
