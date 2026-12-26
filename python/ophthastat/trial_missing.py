"""Phase 7: simulated trials under dropout, with methods that make their missing-data assumption explicit.

two_stage, mixed         as in Phase 6A and 6B
leaving_adjusted         slopes regressed on the time of leaving (Phase 6B, conditional linear model)
inverse_probability      weights from a model of leaving on the exams seen so far, per arm
delta                    the mixed estimate if true decline after leaving were faster by a stated amount

No method can find out from the data why unseen exams are unseen. Every effect is hypothetical.
"""

import numpy as np
import pandas as pd
from scipy import stats

from . import enrichment_data as data
from . import enrichment_endpoints as endpoints
from . import enrichment_theory as theory
from . import trial_analysis as analysis
from . import trial_data as base
from .phase6a import _summary

METHODS = ("two_stage", "mixed", "leaving_adjusted", "inverse_probability")


# Leaving --------------------------------------------------------------------------------------------


def observed_intercept(spec, share, log_odds) -> float:
    """Phase 6A's calibration: this share of controls would leave."""
    missing = {"dropout": share, "mechanism": "observed", "log_odds": log_odds}
    return data._observed_log_intercept(spec | {"missing": missing})


def leave(rng, spec, pattern, y, realised, treated) -> np.ndarray:
    """Exams attended, with a share, mechanism and strength for each arm."""
    times = np.asarray(spec["times"])
    last, seen = times.max(), np.ones(y.shape, bool)
    u = rng.random((len(y), len(times)))
    for arm, rows in (("control", ~treated), ("treated", treated)):
        a = pattern[arm]
        if not a["share"]:
            continue
        if pattern.get("mechanism") == "observed":
            start = observed_intercept(spec, a["share"], a["log_odds"])
            seen[rows] = base._observed_dropout(y[rows], seen[rows], u[rows], start, a["log_odds"])
            continue
        chance = a["share"]
        if pattern.get("mechanism") == "latent":
            chance = base.latent_chance(realised[rows], spec, a["share"], a["log_odds"])
        leaves = np.where(u[rows, 0] < chance, u[rows, 1] * last, np.inf)
        seen[rows] = (times <= leaves[:, None]) | (times == 0)
    return seen


# Inverse probability of still attending ----------------------------------------------------------------


def _batch_logistic(x, event, risk, steps=25) -> tuple[np.ndarray, np.ndarray]:
    """One logistic regression per replicate. Axes (replicate, row, column); a tiny ridge keeps it finite."""
    replicates, _, k = x.shape
    beta, ridge = np.zeros((replicates, k)), 1e-6 * np.eye(k)
    size = np.inf
    for _ in range(steps):
        eta = np.clip(np.einsum("rik,rk->ri", x, beta), -30, 30)
        p = 1 / (1 + np.exp(-eta))
        score = np.einsum("rik,ri->rk", x, risk * (event - p)) - beta @ ridge
        info = np.einsum("rik,ri,ril->rkl", x, risk * p * (1 - p), x, optimize=True) + ridge
        step = np.linalg.solve(info, score[..., None])[..., 0]
        largest = np.abs(step).max(1)
        beta = beta + step * np.minimum(1, 5 / np.maximum(largest, 1e-12))[:, None]
        size = largest
        if (size < 1e-7).all():
            break
    return beta, size < 1e-4


def attendance_weights(t, y, seen, limits) -> tuple[np.ndarray, np.ndarray]:
    """Weights for each attended exam from the exams before it, stabilised by the arm's attendance.

    The chance of attending the next exam may depend on time, on MD lost since baseline and on the last
    change. Weights are cut at fixed percentiles within each trial. Returns weights and a failure flag.
    """
    replicates, patients, exams = y.shape
    half = patients // 2
    w, failed = np.zeros(y.shape), np.zeros(replicates, bool)
    lost = np.where(seen, y[..., :1] - y, 0.0)
    step = np.zeros(y.shape)
    step[..., 1:] = np.where(seen[..., 1:], y[..., :-1] - y[..., 1:], 0.0)
    scale = t / t.max()
    for arm in (slice(0, half), slice(half, None)):
        s = seen[:, arm]
        n = s.shape[1]
        if s.all():
            w[:, arm] = 1.0
            continue
        x = np.stack(
            [
                np.ones((replicates, n, exams)),
                np.broadcast_to(scale, (replicates, n, exams)),
                lost[:, arm],
                step[:, arm],
            ],
            -1,
        )
        flat = x[:, :, :-1].reshape(replicates, -1, 4)
        risk = s[..., :-1].reshape(replicates, -1).astype(float)
        beta, ok = _batch_logistic(flat, s[..., 1:].reshape(replicates, -1).astype(float), risk)
        stay = 1 / (1 + np.exp(-np.clip(np.einsum("rik,rk->ri", flat, beta), -30, 30)))
        chance = np.ones((replicates, n, exams))
        chance[..., 1:] = np.cumprod(stay.reshape(replicates, n, exams - 1), -1)
        w[:, arm] = np.where(s, s.mean(1, keepdims=True) / np.maximum(chance, 1e-6), 0.0)
        failed |= ~ok
    cut = np.where(seen, w, np.nan).reshape(replicates, -1)
    low, high = np.nanquantile(cut, limits, axis=1)
    return np.where(seen, np.clip(w, low[:, None, None], high[:, None, None]), 0.0), failed


def weighted_lines(t, y, w, failed) -> analysis.Fit:
    """One weighted line per arm over all exams, with a patient-level sandwich variance."""
    half, parts = y.shape[1] // 2, []
    y = np.where(w > 0, y, 0.0)
    for arm in (slice(0, half), slice(half, None)):
        a, b = w[:, arm], y[:, arm]
        s0, s1, s2 = a.sum((1, 2)), (a @ t).sum(1), (a @ t**2).sum(1)
        det = s0 * s2 - s1**2
        sy, sty = (a * b).sum((1, 2)), ((a * b) @ t).sum(1)
        slope, level = (s0 * sty - s1 * sy) / det, (s2 * sy - s1 * sty) / det
        e = a * (b - level[:, None, None] - slope[:, None, None] * t)
        influence = (s0[:, None] * (e @ t) - s1[:, None] * e.sum(2)) / det[:, None]
        parts.append((slope, (influence**2).sum(1) * half / (half - 1)))
    (b0, v0), (b1, v1) = parts
    return analysis.t_test(b1 - b0, np.sqrt(v0 + v1), np.full(len(b0), 2 * half - 2.0), failed)


# Assumed change after leaving -----------------------------------------------------------------------------


def after_leaving(t, seen, points=201) -> np.ndarray:
    """Change of a patient's average rate per unit of extra decline after the last attended exam."""
    grid = np.linspace(0, t.max(), points)
    weight = (grid - grid.mean()) / ((grid - grid.mean()) ** 2).sum()
    last = (t * seen).max(-1)
    values = np.array([weight @ np.maximum(grid - x, 0) for x in t])
    return values[np.abs(last[..., None] - t).argmin(-1)]


def shifted(fit: analysis.Fit, k, control, treated) -> analysis.Fit:
    """The mixed estimate if decline after leaving were faster by the stated dB/year in each arm."""
    half = k.shape[1] // 2
    a, b = k[:, :half], k[:, half:]
    estimate = fit.estimate + treated * b.mean(1) - control * a.mean(1)
    extra = (treated**2 * b.var(1, ddof=1) + control**2 * a.var(1, ddof=1)) / half
    return analysis.t_test(estimate, np.sqrt(fit.se**2 + extra), fit.df, fit.failed)


# Blocks of trials ---------------------------------------------------------------------------------


def trial_spec(settings6b, name, effect) -> dict:
    """The literature population without enrichment and without any dropout of its own."""
    d = data.DEFAULTS | {"missing": "none"}
    spec = data.prepared(data.resolve(settings6b, d))
    spec["effect"] = spec["effect"] | {"size": effect}
    return spec | {"name": name}


def simulate(settings7, spec, pattern, name, purpose, per_arm, first, count) -> dict:
    treated = np.arange(2 * per_arm) >= per_arm
    done = []
    for r in range(first, first + count):
        rng = base.stream(settings7["run"]["seed"], purpose, name, per_arm, r)
        d = data.simulate_one(rng, per_arm, spec)
        gain = np.where(treated, base.benefit(d["slope"], spec), 0.0)
        done.append((d["y"], leave(rng, spec, pattern, d["y"], d["slope"] + gain, treated)))
    y, seen = (np.stack(x) for x in zip(*done, strict=True))
    return {"t": np.asarray(spec["times"]), "y": y, "seen": seen}


def analyse(t, y, seen, limits) -> dict:
    slope, usable = analysis.patient_slopes(analysis.sums(t, y, seen))
    w, failed = attendance_weights(t, y, seen, limits)
    fits = {
        "two_stage": analysis.welch(slope, usable),
        "mixed": analysis.mixed_model(t, y, seen),
        "leaving_adjusted": theory.leaving_adjusted(slope, usable, (t * seen).max(-1) / t.max()),
        "inverse_probability": weighted_lines(t, y, w, failed),
    }
    attended = seen.sum((1, 2))
    share = (w.sum((1, 2)) ** 2 / (w**2).sum((1, 2))) / attended
    return fits, share, w.max((1, 2))


def trial_block(settings7, settings6b, pattern_name, effect, purpose, first, count) -> list[dict]:
    s = settings7["trials"]
    pattern, n = s["patterns"][pattern_name], s["per_arm"]
    name = f"phase 7/{pattern_name}/{effect:g}"
    spec = trial_spec(settings6b, name, effect)
    d = simulate(settings7, spec, pattern, name, purpose, n, first, count)
    t, y, seen = d["t"], d["y"], d["seen"]
    fits, share, top = analyse(t, y, seen, s["weight_limit"])
    truth = data.estimands(spec)["enrolled"] if effect else 0.0
    gone = ~seen[..., -1]
    key = {
        "purpose": purpose,
        "pattern": pattern_name,
        "effect": effect,
        "truth": truth,
        "replicates": count,
        "left_control": int(gone[:, :n].sum()),
        "left_treated": int(gone[:, n:].sum()),
        "weight_efficiency": float(share.sum()),
        "largest_weight": float(top.sum()),
    }
    rows = [
        key | {"method": m, "delta_control": np.nan, "delta_treated": np.nan} | _summary(f, truth)
        for m, f in fits.items()
    ]
    k = after_leaving(t, seen)
    for delta in s["delta_db_per_year"]:
        for where, pair in (("both arms", (delta, delta)), ("treated only", (0.0, delta))):
            f = shifted(fits["mixed"], k, *pair)
            rows.append(
                key
                | {"method": f"delta, {where}", "delta_control": pair[0], "delta_treated": pair[1]}
                | _summary(f, truth)
            )
    return rows


def endpoint_block(settings7, settings6b, missing, first, count) -> list[dict]:
    """One endpoint responds, the other does not. Is the silent endpoint's own test still valid?"""
    s, n = settings7["trials"], settings7["trials"]["per_arm"]
    case = (s["endpoint"]["truth"], s["endpoint"]["correlation"], missing, n)
    spec = endpoints.resolve(settings6b, case)
    name = f"phase 7/{endpoints.case_name(case)}"
    streams = [
        base.stream(settings7["run"]["seed"], "type_i", name, n, r) for r in range(first, first + count)
    ]
    trial, rows = base.simulate(spec, n, streams), []
    effect = settings6b["multiplicity"]["truths"][case[0]]
    for endpoint, y, truth in (
        ("MD", trial.y[:, :, 0], effect["md"] * abs(spec["slopes"]["mean"])),
        ("RNFL", trial.rnfl, effect["rnfl"] * abs(spec["rnfl"]["slopes"]["mean"])),
    ):
        fits, *_ = analyse(trial.t, y, trial.seen, s["weight_limit"])
        rows += [
            {"missing": missing, "endpoint": endpoint, "truth": truth, "method": m, "replicates": count}
            | _summary(f, truth)
            for m, f in fits.items()
        ]
    return rows


def tidy(rows, keys) -> pd.DataFrame:
    """Add up blocks and turn sums into bias, coverage and rejection rates."""
    d = pd.DataFrame(rows).groupby(keys, sort=False, dropna=False).sum().reset_index()
    n = d.replicates
    d["estimate"] = d.estimate_sum / n
    for column in {"weight_efficiency", "largest_weight"} & set(d):
        d[column] = d[column] / n
    d["empirical_sd"] = np.sqrt(np.maximum(d.estimate_squares / n - d.estimate**2, 0) * n / (n - 1))
    d["estimate_mcse"] = d.empirical_sd / np.sqrt(n)
    d["bias"] = d.estimate - d.truth
    d["bias_percent"] = np.where(d.truth != 0, 100 * d.bias / d.truth.where(d.truth != 0, 1), np.nan)
    d["mean_se"] = np.sqrt(d.variance_sum / n)
    d["coverage"], d["rejected_share"] = d.covered / n, d.rejected / n
    d["mcse"] = np.sqrt(d.rejected_share * (1 - d.rejected_share) / n)
    d["wrong_direction_share"] = d.wrong_direction / n
    z = stats.norm.ppf(0.975)
    d["low"], d["high"] = d.rejected_share - z * d.mcse, d.rejected_share + z * d.mcse
    drop = ["estimate_sum", "estimate_squares", "variance_sum", "covered", "rejected", "wrong_direction"]
    return d.drop(columns=drop)
