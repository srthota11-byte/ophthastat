"""Phase 6A: the trial simulator run from start to finish. Every treatment effect is hypothetical."""

import hashlib
import json
import multiprocessing
import os
import platform
import shlex
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version

import numpy as np
import pandas as pd
from scipy import stats

from . import phase6a_figures
from . import trial_analysis as analysis
from . import trial_data as data
from . import trial_theory as theory
from . import trial_validation as validation
from .access import _git, choose_output, uncommitted_code
from .config import Project
from .phase2 import ModelRunError, r_environment, save_json
from .pipeline import write_csv

STAGES = ("validation", "type_i", "estimation", "power", "designs", "figures")
MAIN = ("two_stage", "mixed")
WRONG = ("pooled_regression", "eyes_as_patients", "either_unadjusted")
Z = stats.norm.ppf(0.975)


def results(project: Project):
    return project.results / "phase6a"


def scratch(project: Project):
    """Replicate-level synthetic output. Never committed."""
    path = project.artifacts / "phase6a"
    path.mkdir(parents=True, exist_ok=True)
    return path


# One block of trials ----------------------------------------------------------------------------


def specification(settings, scenario, null=False):
    find = data.resolve_structure_function if scenario in settings["structure_function"] else data.resolve
    spec = find(settings, scenario)
    return data.without_effect(spec) if null else spec


def _summary(fit: analysis.Fit, truth, better=1) -> dict:
    """Sums that can be added over blocks. ``better`` is the sign of a favourable estimate."""
    ok = ~fit.failed
    low, high = fit.interval()
    rejected = ok & (np.nan_to_num(fit.p, nan=1) < 0.05)
    x = np.where(ok, fit.estimate, 0)
    return {
        "failed": int(fit.failed.sum()),
        "singular": 0 if fit.singular is None else int(fit.singular.sum()),
        "unused_patients": 0 if fit.unused is None else int(fit.unused.sum()),
        "rejected": int(rejected.sum()),
        "wrong_direction": int((rejected & (np.sign(fit.estimate) == -better)).sum()),
        "estimate_sum": x.sum(),
        "estimate_squares": (x**2).sum(),
        "variance_sum": np.where(ok, fit.se**2, 0).sum(),
        "covered": np.nan if truth is None else int((ok & (low <= truth) & (truth <= high)).sum()),
    }


def _claims(rejected, wrong=None) -> dict:
    """A decision without an estimate, such as Hochberg's."""
    blank = dict.fromkeys(("estimate_sum", "estimate_squares", "variance_sum", "covered"), np.nan)
    return {"failed": 0, "singular": 0, "unused_patients": 0, "rejected": int(rejected.sum()),
            "wrong_direction": 0 if wrong is None else int(wrong.sum())} | blank  # fmt: skip


def analyse(spec, trial: data.Trials, truths: dict, wrong_methods=False) -> tuple[dict, dict]:
    """All prespecified analyses of a block. Returns summaries and the failed replicates."""
    if trial.rnfl is not None:
        return _two_endpoints(spec, trial, truths)
    y = trial.y.mean(2)  # the mean of both eyes where there are two
    fits = {"two_stage": analysis.two_stage(trial.t, y, trial.seen),
            "mixed": analysis.mixed_model(trial.t, y, trial.seen)}  # fmt: skip
    out = {name: _summary(f, truths["main"]) for name, f in fits.items()}
    if trial.before_event is not None:
        fits["mixed_events_set_aside"] = analysis.mixed_model(trial.t, y, trial.before_event)
        out["mixed_events_set_aside"] = _summary(fits["mixed_events_set_aside"], truths["no_events"])
    monotone = trial.t.ndim == 1 and not spec["missing"].get("skipped")
    if monotone and trial.y.shape[2] == 1 and len(trial.t) > 3:
        fits["event"] = analysis.event_test(trial.t, y, trial.seen)
        out["event"] = _summary(fits["event"], None, better=-1)
    if wrong_methods:
        if trial.y.shape[2] == 2:
            out["eyes_as_patients"] = _summary(
                analysis.eyes_as_patients(trial.t, trial.y, trial.seen), truths["main"]
            )
        else:
            out["pooled_regression"] = _summary(
                analysis.pooled_regression(trial.t, y, trial.seen), truths["main"]
            )
    return out, {name: np.flatnonzero(f.failed) for name, f in fits.items() if f.failed.any()}


def _two_endpoints(spec, trial, truths):
    slopes = []
    for y in (trial.y[:, :, 0], trial.rnfl):
        slope, usable = analysis.patient_slopes(analysis.sums(trial.t, y, trial.seen))
        slopes.append(slope)
    md, rnfl = (analysis.welch(s, usable) for s in slopes)
    claim_md, claim_rnfl = analysis.hochberg(md.p, rnfl.p)
    joint = analysis.joint_test(*slopes, usable)
    out = {
        "md": _summary(md, truths["main"]),
        "rnfl": _summary(rnfl, truths["rnfl"]),
        "hochberg": _claims(claim_md | claim_rnfl),
        "hochberg_md": _claims(claim_md),
        "hochberg_rnfl": _claims(claim_rnfl),
        "both": _claims((md.p <= 0.05) & (rnfl.p <= 0.05)),
        "joint": _claims(joint < 0.05),
        "either_unadjusted": _claims((md.p < 0.05) | (rnfl.p < 0.05)),
    }
    return out, {n: np.flatnonzero(f.failed) for n, f in (("md", md), ("rnfl", rnfl)) if f.failed.any()}


def run_block(settings, purpose, scenario, null, per_arm, first, count, truths, wrong_methods) -> dict:
    spec = specification(settings, scenario, null)
    seed = settings["run"]["seed"]
    streams = [data.stream(seed, purpose, scenario, per_arm, r) for r in range(first, first + count)]
    trial = data.simulate(spec, per_arm, streams)
    summaries, failures = analyse(spec, trial, truths, wrong_methods)
    key = {"purpose": purpose, "scenario": scenario, "null": null, "per_arm": per_arm}
    completed = int(trial.seen.sum())
    rows = [key | {"method": m, "first": first, "replicates": count, "completed_exams": completed} | s
            for m, s in summaries.items()]  # fmt: skip
    lost = [key | {"method": m, "replicate": first + int(i)} for m, ids in failures.items() for i in ids]
    return {"rows": rows, "failures": lost}


# Running many blocks ----------------------------------------------------------------------------

_SETTINGS = None


def _begin(settings):
    global _SETTINGS
    _SETTINGS = settings


def _work(job):
    function, arguments = job
    return function(_SETTINGS, *arguments)


class Runner:
    """Blocks are fixed in advance and results keep their order, so workers cannot change a result."""

    def __init__(self, settings, workers, scale=1.0):
        self.settings, self.scale, self.workers = settings, scale, workers
        self.pool = None
        if workers > 1:
            fresh = multiprocessing.get_context("spawn")  # the same on every system
            self.pool = ProcessPoolExecutor(workers, fresh, initializer=_begin, initargs=(settings,))

    def close(self):
        if self.pool:
            self.pool.shutdown()

    def count(self, replicates) -> int:
        return max(4, round(replicates * self.scale))

    def map(self, jobs):
        jobs = list(jobs)
        if self.pool:
            return list(self.pool.map(_work, jobs))
        _begin(self.settings)
        return [_work(j) for j in jobs]

    def split(self, replicates, per_arm):
        """Large trials go in smaller blocks, to keep memory low."""
        size = max(10, min(self.settings["run"]["block"], 200000 // per_arm))
        return [(first, min(size, replicates - first)) for first in range(0, replicates, size)]

    def truths(self, scenario, null):
        spec = specification(self.settings, scenario, null)
        seed = self.settings["run"]["seed"]
        out = {"main": data.true_difference(spec, seed)}
        out["no_events"] = data.true_difference(spec, seed, ignore_events=True)
        if "rnfl" in spec:
            # With a floor, part of the slowing cannot be seen, so there is no single stated truth.
            r = spec["rnfl"]
            out["rnfl"] = None if r["floor"] and r["effect"] else r["effect"] * abs(r["slopes"]["mean"])
        return out

    def trials(self, requests) -> tuple[pd.DataFrame, pd.DataFrame]:
        """``requests``: (purpose, scenario, null, per_arm, replicates, wrong_methods)."""
        jobs = []
        for purpose, scenario, null, per_arm, replicates, wrong in requests:
            truths = self.truths(scenario, null)
            for first, count in self.split(self.count(replicates), per_arm):
                jobs.append((run_block, (purpose, scenario, null, per_arm, first, count, truths, wrong)))
        done = self.map(jobs)
        rows = pd.DataFrame([r for d in done for r in d["rows"]])
        keys = ["purpose", "scenario", "null", "per_arm", "method"]
        added = [c for c in rows if c not in (*keys, "first")]
        table = rows.groupby(keys, sort=False)[added].agg(lambda x: x.sum(skipna=False)).reset_index()
        return table, pd.DataFrame([f for d in done for f in d["failures"]])


# Tables -----------------------------------------------------------------------------------------


def wilson(k, n):
    p, z2 = k / n, Z**2
    middle = (p + z2 / (2 * n)) / (1 + z2 / n)
    half = Z / (1 + z2 / n) * np.sqrt(p * (1 - p) / n + z2 / (4 * n * n))
    return middle - half, middle + half


def names(settings) -> pd.DataFrame:
    rows = [{"scenario": k, "name": v["name"], "status": v["status"],
             "family": v.get("family", "structure and function"), "group": v.get("group", "two endpoints"),
             "size": v["size"]}
            for part in ("scenarios", "structure_function") for k, v in settings[part].items()]  # fmt: skip
    return pd.DataFrame(rows)


def labelled(settings, table) -> pd.DataFrame:
    about = names(settings).drop(columns="size")
    out = about.merge(table, on="scenario", how="right")
    out["label"] = settings["label"]
    return out


def add_rate(d: pd.DataFrame, column) -> pd.DataFrame:
    d = d.assign(**{column: d.rejected / d.replicates})
    d["mcse"] = np.sqrt(d[column] * (1 - d[column]) / d.replicates)
    d["low"], d["high"] = wilson(d.rejected, d.replicates)
    return d


def type_i_tables(settings, runner):
    run = settings["run"]
    low, high = run["type_i_band"]
    every = [*settings["scenarios"], *settings["structure_function"]]
    shown = {"base", "two_eyes_085", "two_eyes_visit", "noise_197"} | set(settings["structure_function"])
    requests = [("type_i", s, True, run["per_arm"], run["type_i_replicates"], s in shown) for s in every]
    requests.append(("type_i", "base", True, 100, run["type_i_replicates"], False))
    first, lost = runner.trials(requests)
    first = add_rate(first, "type_i_error")
    first["inside"] = first.type_i_error.between(low, high)
    single = first.method.isin(
        ["hochberg_md", "hochberg_rnfl", "both"]
    )  # conservative by design under the null
    first["target"] = np.where(first.method.isin(WRONG), "wrong on purpose",
                               np.where(single, "at most 5%", "5%"))  # fmt: skip
    first["inside"] |= single & (first.type_i_error <= high)

    again = first[~first.inside & (first.target != "wrong on purpose")]
    pairs = {("base", run["per_arm"])} | set(zip(again.scenario, again.per_arm, strict=True))
    order = [(s, n) for s, n in zip(first.scenario, first.per_arm, strict=True) if (s, n) in pairs]
    second, lost2 = runner.trials([("recheck", s, True, n, run["type_i_recheck_replicates"], False)
                                   for s, n in dict.fromkeys(order)])  # fmt: skip
    second = add_rate(second, "recheck_error")[
        ["scenario", "per_arm", "method", "replicates", "recheck_error", "mcse", "low", "high"]
    ].rename(columns={"replicates": "recheck_replicates", "mcse": "recheck_mcse", "low": "recheck_low",
                      "high": "recheck_high"})  # fmt: skip
    d = first.merge(second, on=["scenario", "per_arm", "method"], how="left")
    ok2 = d.recheck_error.between(low, high) | ((d.target == "at most 5%") & (d.recheck_error <= high))
    d["verdict"] = np.select(
        [d.target == "wrong on purpose", d.inside & (d.recheck_error.isna() | ok2), d.inside, ok2],
        ["wrong on purpose", "passes", "passes first, outside on recheck", "outside once, not confirmed"],
        "FLAGGED: outside the band twice",
    )
    return d, pd.concat([lost, lost2], ignore_index=True)


TYPE_I_COLUMNS = ["scenario", "per_arm", "method", "target", "replicates", "type_i_error", "mcse", "low", "high",
                  "recheck_replicates", "recheck_error", "recheck_mcse", "recheck_low", "recheck_high", "verdict",
                  "failed", "singular", "unused_patients"]  # fmt: skip


def flagged_methods(type_i: pd.DataFrame, per_arm) -> set:
    d = type_i[(type_i.per_arm == per_arm) & type_i.verdict.str.startswith(("FLAGGED", "passes first"))]
    return set(zip(d.scenario, d.method, strict=True))


def estimation_table(settings, runner):
    run = settings["run"]
    every = [*settings["scenarios"], *settings["structure_function"]]
    d, lost = runner.trials(
        [("estimation", s, False, run["per_arm"], run["estimation_replicates"], False) for s in every]
    )
    d = add_rate(d, "power")
    good = d.replicates - d.failed
    d["estimate"] = d.estimate_sum / good
    d["empirical_se"] = np.sqrt((d.estimate_squares - good * d.estimate**2) / (good - 1))
    d["average_reported_se"] = np.sqrt(d.variance_sum / good)
    d["se_ratio"] = d.average_reported_se / d.empirical_se
    truths = {s: runner.truths(s, False) for s in every}
    which = {"mixed_events_set_aside": "no_events", "rnfl": "rnfl"}
    d["truth"] = [np.nan if m not in (*MAIN, "md", *which) else truths[s][which.get(m, "main")]
                  for s, m in zip(d.scenario, d.method, strict=True)]  # fmt: skip
    d["truth"] = d.truth.astype(float)
    d["bias"] = d.estimate - d.truth
    d["bias_mcse"] = d.empirical_se / np.sqrt(good)
    d["bias_percent"] = 100 * d.bias / d.truth.where(d.truth != 0)
    d["coverage"] = d.covered / d.replicates
    d["coverage_mcse"] = np.sqrt(d.coverage * (1 - d.coverage) / d.replicates)
    d["completed_share"] = d.completed_exams / (
        d.replicates * 2 * d.per_arm * d.scenario.map(lambda s: len(specification(settings, s)["times"]))
    )
    return d, lost


ESTIMATION_COLUMNS = ["scenario", "per_arm", "method", "replicates", "truth", "estimate", "bias", "bias_mcse",
                      "bias_percent", "empirical_se", "average_reported_se", "se_ratio", "coverage",
                      "coverage_mcse", "power", "mcse", "wrong_direction", "failed", "singular",
                      "unused_patients", "completed_share"]  # fmt: skip


# Sample size ------------------------------------------------------------------------------------


def probit_line(n, rejected, trials, iterations=30):
    """Maximum likelihood fit of probit(power) = a + b sqrt(n). ``rejected`` may have many rows."""
    k = np.atleast_2d(rejected).astype(float)
    x = np.stack([np.ones(len(n)), np.sqrt(n)], -1)
    start = stats.norm.ppf(np.clip((k + 0.5) / (trials + 1), 1e-6, 1 - 1e-6))
    beta = np.linalg.lstsq(x, start.T, rcond=None)[0].T
    for _ in range(iterations):
        eta = np.clip(beta @ x.T, -8, 8)
        p, slope = stats.norm.cdf(eta), stats.norm.pdf(eta)
        w = trials * slope**2 / (p * (1 - p))
        z = eta + (k / trials - p) / slope
        a = np.einsum("rn,ni,nj->rij", w, x, x)
        beta = np.linalg.solve(a, np.einsum("rn,ni,rn->ri", w, x, z)[..., None])[..., 0]
    return beta


def solve_size(n, rejected, trials, targets, bootstrap, rng, window=(0.30, 0.985)) -> dict | None:
    """Arm size for each target, with a bootstrap interval, or None where it was not bracketed."""
    n, rejected = np.asarray(n, float), np.asarray(rejected)
    share = rejected / trials
    use = (share >= window[0]) & (share <= window[1])
    if use.sum() < 3:
        return None
    x, k = n[use], rejected[use]
    beta = probit_line(x, k, trials)[0]
    fitted = stats.norm.cdf(beta[0] + beta[1] * np.sqrt(x))
    draws = probit_line(x, rng.binomial(trials, fitted, (bootstrap, len(x))), trials, 12)
    out = {"misfit_p": float(stats.chi2.sf(
        (2 * (k * np.log(k / (trials * fitted)) + (trials - k) * np.log((trials - k) / (trials * (1 - fitted)))))
        .sum(), len(x) - 2))}  # fmt: skip
    for target in targets:
        z = stats.norm.ppf(target)
        size = ((z - beta[0]) / beta[1]) ** 2
        inside = share.min() <= target <= share.max() and x.min() * 0.98 <= size <= x.max() * 1.02
        rising = draws[:, 1] > 0  # a flat or falling curve gives no upper limit
        spread = np.where(rising, (z - draws[:, 0]) / np.where(rising, draws[:, 1], 1), np.inf) ** 2
        limits = np.quantile(spread, [0.025, 0.975], method="nearest")
        out[target] = (size, *limits) if inside and beta[1] > 0 and np.isfinite(limits).all() else None
    return out


def round_up(n, step=5):
    return int(np.ceil(n / step - 1e-9) * step)


def planning_sizes(settings) -> dict:
    """Arm size that a closed form suggests for 80% power, per scenario."""
    out = {}
    for name in [k for k, v in settings["scenarios"].items() if v["size"]]:
        spec = data.resolve(settings, name)
        out[name] = theory.planning_size(spec, data.true_difference(spec, settings["run"]["seed"]), 0.8)
    for name in settings["structure_function"]:
        out[name] = out["base"]
    return out


def power_tables(settings, runner, flagged, completed: dict):
    run, search = settings["run"], settings["sample_size"]
    plan = planning_sizes(settings)
    requests = [("power", s, False, round_up(n * m), run["power_replicates"], False)
                for s, n in plan.items() for m in search["grid"]]  # fmt: skip
    grid, lost = runner.trials(requests)
    grid = add_rate(grid[~grid.method.isin(WRONG)], "power")
    rng = np.random.default_rng(np.random.SeedSequence(run["seed"], spawn_key=(9,)))
    rows, checks = [], {}
    for (scenario, method), part in grid.groupby(["scenario", "method"], sort=False):
        spec = specification(settings, scenario)
        found = solve_size(part.per_arm, part.rejected, part.replicates.iloc[0], search["targets"],
                           search["bootstrap"], rng)  # fmt: skip
        for target in search["targets"]:
            size = found[target] if found else None
            row = {"scenario": scenario, "method": method, "target_power": target,
                   "type_i_flag": (scenario, method) in flagged,
                   "largest_simulated_per_arm": int(part.per_arm.max()),
                   "power_at_largest": part.power.iloc[-1], "in_simulated_range": size is not None}  # fmt: skip
            if size is None:
                side = (
                    "below"
                    if part.power.min() > target
                    else "above"
                    if part.power.max() < target
                    else "not fixed by"
                )
                row["note"] = (
                    f"{side} the simulated sizes, {part.per_arm.min()} to {part.per_arm.max()} per arm"
                )
            if size:
                n, low, high = size
                per_arm = round_up(n)
                exams, eyes = len(spec["times"]), spec.get("eyes", {}).get("number", 1)
                row |= {"per_arm": per_arm, "per_arm_low": round_up(low), "per_arm_high": round_up(high),
                        "total_randomised": 2 * per_arm, "exams_per_patient": exams * eyes,
                        "planned_exams": 2 * per_arm * exams * eyes,
                        "expected_completed_exams": round(2 * per_arm * exams * eyes * completed[scenario]),
                        "months": round(12 * max(spec["times"])), "misfit_p": found["misfit_p"]}  # fmt: skip
                if target == 0.8 and method in ("mixed", "md"):
                    checks[scenario] = (method, per_arm)
            rows.append(row)
    sizes = pd.DataFrame(rows)
    sizes["patients_screened"] = "not modelled in Phase 6A"
    checked, lost2 = runner.trials([("verify", s, False, n, search["verify_replicates"], False)
                                    for s, (_, n) in checks.items()])  # fmt: skip
    checked = add_rate(checked, "power")
    checked = checked[[checks[s][0] == m for s, m in zip(checked.scenario, checked.method, strict=True)]]
    expected = np.sqrt(0.8 * 0.2 / checked.replicates)
    checked = checked.assign(target_power=0.8, within_3_mcse=(checked.power - 0.8).abs() <= 3 * expected)
    return grid, sizes, checked, pd.concat([lost, lost2], ignore_index=True)


def design_curves(settings) -> pd.DataFrame:
    """Closed-form arm sizes over follow-up, number and timing of exams. Complete exams, 30% slowing."""
    spec = data.resolve(settings, "base")
    slope, gap = theory.average_arm_variance(spec), data.true_difference(spec)
    rows = []
    for noise in (0.94, 1.5, 1.97):
        for months in (12, 18, 24, 30, 36):
            for exams in (3, 5, 7, 9, 13, 17):
                for timing in ("even", "clustered") if exams > 3 else ("even",):
                    t = np.linspace(0, months / 12, exams)
                    if (
                        timing == "clustered"
                    ):  # about a third of the exams at each end, the rest evenly between
                        end = round(exams / 3)
                        inner = np.linspace(0, months / 12, exams - 2 * end + 2)[1:-1]
                        t = np.r_[np.zeros(end), inner, np.full(end, months / 12)]
                    sd = np.sqrt(slope + noise**2 / theory.sxx(t))
                    for power in (0.8, 0.9):
                        n = int(np.ceil(theory.per_arm_for_power(gap, sd, power)))
                        rows.append({"noise_sd": noise, "months": months, "exams": exams, "timing": timing,
                                     "power": power, "per_arm": n, "total_randomised": 2 * n,
                                     "planned_exams": 2 * n * exams})  # fmt: skip
    out = pd.DataFrame(rows)
    out["patients_screened"], out["label"] = "not modelled in Phase 6A", settings["label"]
    return out


# Stages -----------------------------------------------------------------------------------------


def run_r(project: Project) -> None:
    command = shlex.split(os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript"), posix=os.name != "nt")
    try:
        done = subprocess.run(
            [*command, str(project.root / "r" / "phase6a.R"), str(project.root)], env=r_environment(project)
        )
    except FileNotFoundError:
        raise ModelRunError("Rscript not found. Add R to PATH or set OPHTHASTAT_RSCRIPT.") from None
    if done.returncode:
        raise ModelRunError("the lme4 reference fits failed")


def reference_check(project, settings, runner) -> pd.DataFrame:
    datasets = max(8, runner.count(settings["validation"]["reference_datasets"]))
    trials = validation.reference_data(settings, settings["run"]["seed"], datasets)
    trials.to_parquet(scratch(project) / "reference_trials.parquet")
    run_r(project)
    lme4 = pd.read_parquet(scratch(project) / "reference_fits.parquet").set_index("dataset")
    rows = []
    for i, d in trials.groupby("dataset"):
        fit, r = validation.fit_frame(d), lme4.loc[i]
        rows.append({"dataset": i, "scenario": r.scenario, "estimate_python": fit.estimate[0],
                     "estimate_lme4": r.estimate, "se_python": fit.se[0], "se_lme4": r.se,
                     "slope_variance_python": fit.theta[0, 3], "slope_variance_lme4": r.g22,
                     "residual_variance_python": fit.theta[0, 0], "residual_variance_lme4": r.residual_variance,
                     "df_python": fit.df[0], "singular_python": bool(fit.singular[0]),
                     "singular_lme4": bool(r.singular), "failed_python": bool(fit.failed[0])})  # fmt: skip
    d = pd.DataFrame(rows)
    d["agrees"] = ((d.estimate_python - d.estimate_lme4).abs() < 1e-4) & (
        (d.se_python - d.se_lme4).abs() < 1e-4
    )
    return d


def run_validation(project, settings, runner):
    out, seed = results(project), settings["run"]["seed"]
    count = runner.count(settings["validation"]["replicates"])
    write_csv(validation.recovery(settings, seed, 2000, max(10, runner.count(60))), out / "recovery.csv")
    write_csv(validation.slope_checks(seed), out / "slope_formulas.csv")
    write_csv(validation.known_sizes(), out / "known_sample_sizes.csv")
    jobs = [(validation.closed_form_block, (seed, case, *part))
            for case in range(len(validation.CLOSED_FORM)) for part in runner.split(count, 400)]  # fmt: skip
    blocks = [row for rows in runner.map(jobs) for row in rows]
    write_csv(validation.closed_form_table(settings, blocks), out / "closed_form_power.csv")
    jobs = [(validation.proudfoot_block, (seed, case, *part))
            for case in range(len(validation.proudfoot_cases(settings))) for part in runner.split(count, 400)]  # fmt: skip
    write_csv(validation.proudfoot_table(settings, runner.map(jobs)), out / "published_proudfoot.csv")
    write_csv(validation.registry_table(settings), out / "published_registry_design.csv")
    write_csv(validation.combined_table(settings), out / "published_combined_endpoint.csv")
    write_csv(validation.matched_table(settings, seed, runner.count(4000)), out / "matched_arms.csv")
    write_csv(reference_check(project, settings, runner), out / "mixed_model_reference.csv")


def run_type_i(project, settings, runner):
    d, lost = type_i_tables(settings, runner)
    write_csv(labelled(settings, d[TYPE_I_COLUMNS]), results(project) / "type_i_error.csv")
    lost.to_csv(scratch(project) / "failed_type_i.csv", index=False)


def run_estimation(project, settings, runner):
    d, lost = estimation_table(settings, runner)
    write_csv(labelled(settings, d[ESTIMATION_COLUMNS]), results(project) / "estimation.csv")
    lost.to_csv(scratch(project) / "failed_estimation.csv", index=False)


def run_power(project, settings, runner):
    out = results(project)
    flagged = flagged_methods(pd.read_csv(out / "type_i_error.csv"), settings["run"]["per_arm"])
    completed = pd.read_csv(out / "estimation.csv").groupby("scenario").completed_share.first().to_dict()
    grid, sizes, checked, lost = power_tables(settings, runner, flagged, completed)
    keep = [
        "scenario",
        "per_arm",
        "method",
        "replicates",
        "power",
        "mcse",
        "low",
        "high",
        "failed",
        "singular",
    ]
    grid["type_i_flag"] = [pair in flagged for pair in zip(grid.scenario, grid.method, strict=True)]
    write_csv(labelled(settings, grid[[*keep, "type_i_flag"]]), out / "power.csv")
    write_csv(labelled(settings, sizes.astype({"per_arm": "Int64", "per_arm_low": "Int64", "per_arm_high": "Int64",
                                               "total_randomised": "Int64", "exams_per_patient": "Int64",
                                               "planned_exams": "Int64", "expected_completed_exams": "Int64",
                                               "months": "Int64"})), out / "sample_size.csv")  # fmt: skip
    write_csv(
        labelled(settings, checked[[*keep, "target_power", "within_3_mcse"]]), out / "sample_size_checks.csv"
    )
    lost.to_csv(scratch(project) / "failed_power.csv", index=False)


def run_designs(project, settings, runner):
    write_csv(design_curves(settings), results(project) / "design_curves.csv")
    every = names(settings)
    specs = {s: specification(settings, s) for s in every.scenario}
    every["true_difference_per_year"] = [
        data.true_difference(s, settings["run"]["seed"]) for s in specs.values()
    ]
    every["exams"] = [len(s["times"]) for s in specs.values()]
    every["months"] = [round(12 * max(s["times"])) for s in specs.values()]
    every["noise_sd"] = [s["noise"]["sd"] for s in specs.values()]
    every["mean_slope"] = [s["slopes"]["mean"] for s in specs.values()]
    every["dropout"] = [s["missing"]["dropout"] for s in specs.values()]
    every["label"] = settings["label"]
    write_csv(every, results(project) / "scenarios.csv")


def run_figures(project, settings, runner):
    phase6a_figures.draw(project, settings)


def peak_memory_mb() -> float | None:
    try:
        import resource
    except ImportError:  # Windows
        return None
    unit = 1e6 if sys.platform == "darwin" else 1e3
    return round(max(resource.getrusage(k).ru_maxrss for k in
                     (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)) / unit)  # fmt: skip


def manifest(project, settings, workers, scale, seconds) -> None:
    text = (project.root / "config" / "trial_scenarios.yaml").read_text(encoding="utf-8")
    fits = {}
    for table in ("type_i_error", "estimation", "power"):
        path = results(project) / f"{table}.csv"
        if path.is_file():
            d = pd.read_csv(path)
            d = d[d.method.isin((*MAIN, "mixed_events_set_aside", "event", "md", "rnfl"))]
            fits[table] = {k: int(d[k].sum()) for k in ("replicates", "failed", "singular")}
    record = {
        "status": "complete" if scale == 1 else f"trial run at {scale:g} of the replicates",
        "label": settings["label"],
        "git_commit": _git(project, "rev-parse", "HEAD"),
        "uncommitted_code": uncommitted_code(project),
        "scenario_version": settings["version"],
        "sap_version": project.study["sap_version"],
        "scenario_settings_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "seed": settings["run"]["seed"],
        "protected_access_log_exists": project.access_log.exists(),
        "fits": fits,
        "seconds": {k: round(v) for k, v in seconds.items()},
        "workers": workers,
        "processors": os.cpu_count(),
        "peak_memory_mb_per_process": peak_memory_mb(),
        "software": {"Python": platform.python_version(), "system": platform.system()}
        | {p: version(p) for p in ("numpy", "pandas", "scipy", "matplotlib")},
    }
    versions = scratch(project) / "reference_versions.parquet"
    if versions.is_file():
        r = pd.read_parquet(versions)
        record["software"] |= dict(zip(r.item, r.value, strict=True))
    path = results(project) / "manifest.json"
    if set(seconds) != set(STAGES) and path.is_file():
        # A run of some stages is added to the record of the full run and does not replace it.
        kept = json.loads(path.read_text(encoding="utf-8"))
        part = {k: record[k] for k in ("git_commit", "uncommitted_code", "seconds", "software")}
        record = kept | {"later_partial_runs": [*kept.get("later_partial_runs", []), part]}
    save_json(record, path)


def phase6a(project: Project, workers=None, scale=1.0, stages=STAGES, output=None) -> None:
    project = choose_output(project, scale != 1, output)
    settings = data.load_settings(project.root)
    workers = workers or os.cpu_count() or 1
    runner, seconds = Runner(settings, workers, scale), {}
    try:
        for stage in STAGES:
            if stage in stages:
                start = time.perf_counter()
                globals()[f"run_{stage}"](project, settings, runner)
                seconds[stage] = time.perf_counter() - start
                print(f"  {stage}: {seconds[stage]:.0f} s", flush=True)
    finally:
        runner.close()
    manifest(project, settings, workers, scale, seconds)
