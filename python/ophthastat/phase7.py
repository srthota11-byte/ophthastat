"""Phase 7: how far do earlier conclusions depend on their assumptions?

Development data, invented outcomes and hypothetical trials only. Protected data are never opened, no
protected test is repeated and no frozen model is changed. docs/PHASE_7_SPECIFICATION.md fixes the rules.
"""

import hashlib
import multiprocessing
import os
import platform
import time
from concurrent.futures import ProcessPoolExecutor
from importlib.metadata import version

import numpy as np
import pandas as pd

from . import conclusions, phase7_figures, phase7_posthoc, risk_synthetic
from . import enrichment_data as enrichment
from . import enrichment_sensitivity as enrich
from . import risk_sensitivity as risk
from . import rnfl_sensitivity as rnfl
from . import sensitivity_checks as checks
from . import sensitivity_validation as validation
from . import trial_missing as trials
from .access import _git, choose_output, uncommitted_code
from .config import Project
from .phase2 import save_json
from .phase6a import peak_memory_mb
from .pipeline import write_csv
from .sensitivity_data import Inputs, load_settings

STAGES = (
    "agreement",
    "validation",
    "r1",
    "r2",
    "r3",
    "r4",
    "r5",
    "r6",
    "rnfl",
    "risk",
    "trials",
    "enrichment",
    "gap",
    "posthoc",
    "conclusions",
    "figures",
)
KIND = {
    "development": "Real development data, not confirmatory",
    "synthetic": "Invented outcomes",
    "trials": "Simulated: hypothetical treatment effect",
}
Z = checks.Z


def results(project: Project):
    return project.results / "phase7"


def scratch(project: Project):
    """Eye-level and replicate-level output. Never committed."""
    path = project.artifacts / "phase7"
    path.mkdir(parents=True, exist_ok=True)
    return path


def save(project, rows, name, kind) -> pd.DataFrame:
    d = rows if isinstance(rows, pd.DataFrame) else pd.DataFrame(rows)
    write_csv(d.assign(label=KIND[kind]), results(project) / f"{name}.csv")
    return d


# Jobs -------------------------------------------------------------------------------------------------

CONTEXT = None


def _begin(root, settings, invented):
    global CONTEXT
    CONTEXT = checks.Context(settings, Inputs(Project.load(root), settings, invented))


def _work(job):
    function, arguments, context = job
    return function(CONTEXT, *arguments) if context else function(*arguments)


class Jobs:
    """Independent jobs on several processes. Results keep the order of the jobs."""

    def __init__(self, project, settings, workers, scale=1.0, invented=False):
        self.settings, self.scale, self.workers = settings, scale, workers
        begin = (project.root, settings, invented)
        _begin(*begin)
        self.context, self.pool = CONTEXT, None
        if workers > 1:
            fresh = multiprocessing.get_context("spawn")
            self.pool = ProcessPoolExecutor(workers, fresh, initializer=_begin, initargs=begin)

    def count(self, n, least=2) -> int:
        return max(least, round(n * self.scale))

    def split(self, n, size) -> list[tuple[int, int]]:
        return [(first, min(size, n - first)) for first in range(0, n, size)]

    def run(self, jobs, context=True) -> list:
        jobs = [(f, a, context) for f, *a in jobs]
        return list(self.pool.map(_work, jobs)) if self.pool else [_work(j) for j in jobs]

    def rows(self, jobs, context=True) -> list:
        return [r for part in self.run(jobs, context) for r in part]

    def close(self):
        if self.pool:
            self.pool.shutdown()


# Agreement and validation --------------------------------------------------------------------------------


def run_agreement(project, settings, jobs):
    """This phase's engine against accepted results that came from R. Nothing here is a new finding."""
    c, home = jobs.context, project.production_results
    m = c.inputs.main
    rows = []

    def add(what, value, table, column, **where):
        d = pd.read_csv(home / table)
        for k, v in where.items():
            d = d[d[k] == v]
        rows.append(
            {
                "quantity": what,
                "source": f"results/{table}",
                "accepted": float(d[column].iloc[0]),
                "here": value,
            }
        )

    f = checks.nm.fit(m.rate)
    for k, value in f.row().items():
        if k.endswith(("_sd", "_se")) or k == "slope_db_per_year":
            add(f"M3, {k}", value, "phase2/population_parameters.csv", k, model="M3")
    h3 = checks.fit_h3(m.risk)
    for k, term in enumerate(risk.TERMS):
        add(
            f"H3 coefficient, {term}",
            h3["beta"][k],
            "phase5/coefficients.csv",
            "estimate",
            analysis="main",
            model="H3",
            term=term,
        )
        add(
            f"H3 standard error, {term}",
            h3["se"][k],
            "phase5/coefficients.csv",
            "se",
            analysis="main",
            model="H3",
            term=term,
        )
    e = rnfl.estimands(rnfl.grape(c))
    for k in rnfl.ESTIMANDS:
        add(
            f"RNFL, {k}",
            e[k],
            "phase4a/estimates.csv",
            "estimate",
            analysis="main",
            predictor="rnfl",
            estimand=k,
        )
    d = pd.DataFrame(rows)
    d["difference"] = d.here - d.accepted
    save(project, d, "agreement", "development")


def run_validation(project, settings, jobs):
    n = jobs.count(settings["validation"]["replicates"])
    todo = [(validation.noise_job, k, r) for k in validation.NOISES for r in range(n)]
    todo += [(validation.shifted_job, r) for r in range(n)]
    todo += [(validation.visits_job, k, r) for k in validation.VISITS for r in range(n)]
    todo += [(validation.returners_job, r) for r in range(n)]
    rows = jobs.rows(todo)
    pd.DataFrame(rows).to_parquet(scratch(project) / "validation_replicates.parquet")
    save(project, validation.summary(rows, settings), "validation", "synthetic")


# R1 to R6 -------------------------------------------------------------------------------------------------


def tipping(table: pd.DataFrame) -> pd.DataFrame:
    """The shift at which the mean slope would be zero, and at which its interval would first include zero."""
    rows = []
    for (horizon, kind), d in table.groupby(["horizon_years", "kind"], sort=False):
        d = d.sort_values("value")
        for what, column in (("mean slope is zero", "estimate"), ("interval includes zero", "high")):
            line = np.polyfit(d.value, d[column], 1)
            inside = d[column].min() < 0 < d[column].max()
            rows.append(
                {
                    "horizon_years": horizon,
                    "kind": kind,
                    "measure": what,
                    "value": -line[1] / line[0],
                    "extrapolated": not inside,
                }
            )
    return pd.DataFrame(rows)


def run_r1(project, settings, jobs):
    r = settings["r1"]
    m = jobs.count(r["imputations"], 2)
    done = jobs.rows([(checks.r1_rate, h, k) for h in r["horizons_years"] for k in range(m)])
    names = ["horizon_years", "kind", "value", "imputation", "slope", "variance", "share_imputed"]
    d, rows = pd.DataFrame(done, columns=names), []
    for (horizon, kind, value), p in d.groupby(["horizon_years", "kind", "value"], sort=False):
        planned = kind == "shift" and value in r["shifts_db"]
        rows.append(
            {
                "horizon_years": horizon,
                "kind": kind,
                "value": value,
                "status": "sap" if planned else "extension",
                "imputations": len(p),
                "share_imputed": p.share_imputed.mean(),
            }
            | checks.rubin(p.slope, p.variance)
        )
    table = save(project, rows, "r1_slopes", "development")
    save(project, tipping(table), "r1_tipping", "development")
    forecasts, h3 = jobs.run([(checks.r1_forecasts,), (checks.r1_risk,)])
    save(project, forecasts, "r1_forecasts", "development")
    save(project, h3, "r1_risk", "development")


def run_r2(project, settings, jobs):
    a, b = jobs.run([(checks.r2_patterns,), (checks.r2_within,)])
    save(project, a, "r2_patterns", "development")
    save(project, b, "r2_within", "development")


def run_r3(project, settings, jobs):
    n = jobs.count(settings["run"]["weight_bootstrap"], 8)
    parts = jobs.split(n + 1, max(4, (n + 1) // (4 * jobs.workers) + 1))
    done = jobs.run(
        [(checks.r3_timing, "plan"), (checks.r3_timing, "wider")] + [(checks.r3_returners, *p) for p in parts]
    )
    timing, back = done[:2], done[2:]
    save(project, pd.concat([x["model"] for x in timing]), "r3_visit_model", "development")
    save(project, [r for x in timing for r in x["slopes"]], "r3_slopes", "development")
    save(project, [r for x in timing + back for r in x["weights"]], "r3_weights", "development")
    save(
        project,
        pd.concat([x["curve"] for x in timing] + [k for x in back for k in x["curves"]]),
        "r3_weight_curves",
        "development",
    )
    d = pd.DataFrame(
        [r for x in back for r in x["draws"]], columns=["resample", "measure", "weights", "value"]
    )
    wide = d.pivot_table(index="resample", columns=["measure", "weights"], values="value")
    rows = []
    names = {
        "m0": "MAE gain over M0 (dB)",
        "m1": "MAE gain over M1 (dB)",
        "h2": "CRPS gain of M4 over M3 (dB)",
        "slope": "Mean slope within eyes (dB/year)",
    }
    for k, name in names.items():
        series = {w: wide[k, w] for w in ("unweighted", "weighted")}
        series["weighted minus unweighted"] = series["weighted"] - series["unweighted"]
        for w, x in series.items():
            low, high = np.quantile(x[1:], [0.025, 0.975])
            rows.append(
                {
                    "measure": name,
                    "weights": w,
                    "estimate": x[0],
                    "low": low,
                    "high": high,
                    "resamples": len(x) - 1,
                }
            )
    save(project, rows, "r3_returners", "development")


def run_r4(project, settings, jobs):
    r = settings["r4"]
    names = [*r["noises"], *r["extra_noises"]]
    done = jobs.run([(checks.r4_noise, k) for k in names])
    rows = pd.DataFrame([x for d in done for x in d["rows"]])
    rows.insert(1, "status", np.where(rows.noise.isin(r["noises"]), "sap", "extension"))
    save(project, rows, "r4_noise", "development")
    parameters = save(project, [d["parameters"] for d in done], "r4_parameters", "development")
    home = project.root / "artifacts/phase2/r/residuals.parquet"
    i = jobs.context.inputs
    residuals = pd.read_parquet(home)
    if i.invented:
        rng = np.random.default_rng(2)
        residuals = pd.DataFrame({"fitted": rng.normal(-7, 5, 5000), "residual": rng.normal(0, 1.6, 5000)})
    cases = checks.shape_cases(parameters, residuals, settings, settings["r4"]["m4_slopes"])
    n = jobs.count(r["skewness"]["replicates"], 4)
    d = pd.DataFrame(
        jobs.rows([(checks.r4_shapes, k, case, *p) for k, case in cases.items() for p in jobs.split(n, 25)])
    )
    seen, out = checks.shape(i.main.rate, r["skewness"]), []
    for world, p in d.groupby("world", sort=False):
        for k in ("sd", "skewness", "quantile_skewness", "share_fast"):
            low, high = p[k].quantile([0.025, 0.975])
            out.append(
                {
                    "world": world,
                    "measure": k,
                    "observed": seen[k],
                    "simulated": p[k].mean(),
                    "low": low,
                    "high": high,
                    "share_as_extreme": (p[k] <= seen[k]).mean() if "skew" in k else (p[k] >= seen[k]).mean(),
                    "eyes": seen["eyes"],
                    "replicates": len(p),
                }
            )
    save(project, out, "r4_slope_shapes", "synthetic")


def run_r5(project, settings, jobs):
    rows = pd.DataFrame(jobs.rows([(checks.score_variant, k, v) for k, v in settings["r5"].items()]))
    about = pd.DataFrame(
        [{"variant": k, "name": v["name"], "status": v["status"]} for k, v in settings["r5"].items()]
    )
    save(project, about.merge(rows, on="variant"), "r5_cohorts", "development")


def run_r6(project, settings, jobs):
    d = pd.DataFrame(jobs.rows([(checks.r6_one_eye, k) for k in range(jobs.count(settings["r6"]["draws"]))]))
    save(project, d, "r6_draws", "development")
    g = d.groupby("measure", sort=False)
    out = g[["estimate", "low", "high", "patients", "eyes"]].mean()
    out["lowest"], out["highest"], out["between_draw_sd"] = (
        g.estimate.min(),
        g.estimate.max(),
        g.estimate.std(),
    )
    out["draws"] = g.size()
    save(project, out.reset_index(), "r6_one_eye", "development")


# RNFL ----------------------------------------------------------------------------------------------------


def _interval(x) -> dict:
    low, high = np.quantile(x, [0.025, 0.975])
    return {"low": low, "high": high, "resamples": len(x)}


def run_rnfl(project, settings, jobs):
    s, c = settings["rnfl"], jobs.context
    d = rnfl.grape(c)
    design = d[["patient_id", "eye_id", "visit", "t"]]
    n = jobs.count(s["replicates"])
    done = pd.DataFrame(
        jobs.rows([(rnfl.scenario_block, k, design, *p) for k in s["scenarios"] for p in jobs.split(n, 20)])
    )
    rows = []
    for (name, estimand), p in done.groupby(["scenario", "estimand"], sort=False):
        error, truth = p.estimate - p.truth, p.truth.iloc[0]
        rows.append(
            {
                "scenario": name,
                "estimand": estimand,
                "replicates": len(p),
                "truth": truth,
                "mean": p.estimate.mean(),
                "bias": error.mean(),
                "bias_mcse": error.std(ddof=1) / np.sqrt(len(p)),
                "empirical_sd": p.estimate.std(ddof=1),
                "model_se": p.se.mean(),
                "coverage_model": (error.abs() <= Z * p.se).mean() if p.se.notna().all() else np.nan,
                "share_wrong_sign": (np.sign(p.estimate) == -np.sign(truth)).mean() if truth else np.nan,
                "not_converged": int((~p.converged.astype(bool)).sum()),
            }
        )
    save(project, rows, "rnfl_scenarios", "synthetic")

    k = jobs.count(s["calibration"]["datasets"])
    done = pd.DataFrame(jobs.rows([(rnfl.calibration_job, design, r) for r in range(k)]))
    coverage = done.groupby(["estimand", "nominal"]).covered.agg(["mean", "size"]).reset_index()
    coverage = coverage.rename(columns={"mean": "coverage", "size": "datasets"})
    coverage["mcse"] = np.sqrt(coverage.coverage * (1 - coverage.coverage) / coverage.datasets)
    save(project, coverage, "rnfl_coverage", "synthetic")
    stored, rows = rnfl.grape_bootstrap(c), []
    fitted = rnfl.estimands(d)
    for name, column in (("beta_star", "beta_star"), ("b3", "b3"), ("later", "later")):
        own = coverage[coverage.estimand == name].sort_values("nominal")
        good = own[(own.nominal >= 0.95) & (own.coverage >= 0.95)]
        level = float(good.nominal.iloc[0]) if len(good) else float(own.nominal.max())
        for label, nominal in (("as reported", 0.95), ("widened to 95% coverage in synthetic data", level)):
            low, high = np.quantile(stored[column], [(1 - nominal) / 2, (1 + nominal) / 2])
            rows.append(
                {
                    "estimand": name,
                    "interval": label,
                    "nominal": nominal,
                    "estimate": fitted[name],
                    "low": low,
                    "high": high,
                    "reached": bool(len(good)),
                }
            )
    save(project, rows, "rnfl_intervals", "development")

    b = jobs.count(s["simex"]["resamples"])
    done = pd.DataFrame(
        jobs.rows([(rnfl.simex_job, d, e, r) for e in s["error_sd_um"] for r in range(b + 1)])
    )
    rows = []
    for (error, name), p in done.groupby(["error_sd_um", "estimand"], sort=False):
        first = p[p["resample"] == 0].iloc[0]
        rows.append(
            {"error_sd_um": error, "estimand": name, "naive": first.naive, "corrected": first.corrected}
            | _interval(p.corrected[p["resample"] > 0])
        )
    save(project, rows, "rnfl_simex", "development")
    v = s["simex_validation"]
    k = jobs.count(v["datasets"])
    done = pd.DataFrame(
        jobs.rows(
            [(rnfl.simex_validation, design, e, *p) for e in v["error_sd_um"] for p in jobs.split(k, 5)]
        )
    )
    g = done.groupby(["error_sd_um", "estimand"], sort=False)
    out = g[["truth", "naive", "corrected"]].mean()
    for x in ("naive", "corrected"):
        out[f"{x}_bias"], out[f"{x}_bias_mcse"] = out[x] - out.truth, g[x].std() / np.sqrt(g.size())
    save(project, out.assign(datasets=g.size()).reset_index(), "rnfl_simex_validation", "synthetic")
    save(project, rnfl.gamma_table(c, d), "rnfl_link", "development")

    n = jobs.count(s["noise_resamples"])
    noises = [k for k in (*settings["r4"]["noises"], "serial") if k != "constant"]
    m = jobs.count(settings["r1"]["imputations"], 2)
    draws = jobs.count(settings["r6"]["draws"])
    todo = [(rnfl.grape_noise, d, k, r) for k in noises for r in range(n + 1)]
    todo += [(rnfl.grape_one_eye, d, k) for k in range(draws)] + [
        (rnfl.grape_imputed, d, k) for k in range(m)
    ]
    done, rows = pd.DataFrame(jobs.rows(todo)), []
    for (case, name), p in done[done.check == "R4"].groupby(["case", "estimand"], sort=False):
        rows.append(
            {
                "check": "R4",
                "status": "extension" if case == "serial" else "sap",
                "case": case,
                "estimand": name,
                "estimate": p.estimate[p["resample"] == 0].iloc[0],
            }
            | _interval(p.estimate[p["resample"] > 0])
        )
    spread = stored[list(rnfl.ESTIMANDS)].std()
    for name, p in done[done.check == "R6"].groupby("estimand", sort=False):
        # Patients are resampled in the main analysis; here one draw's spread is widened.
        se = (
            p.se.mean()
            if p.se.notna().all()
            else spread[name] * np.sqrt(len(design.eye_id.unique()) / design.patient_id.nunique())
        )
        rows.append(
            {
                "check": "R6",
                "status": "sap",
                "case": "one random eye",
                "estimand": name,
                "estimate": p.estimate.mean(),
                "low": p.estimate.mean() - Z * se,
                "high": p.estimate.mean() + Z * se,
                "resamples": len(p),
                "lowest": p.estimate.min(),
                "highest": p.estimate.max(),
            }
        )
    for (kind, value, name), p in done[done.check == "R1"].groupby(["kind", "value", "estimand"], sort=False):
        variance = p.variance if name != "beta_star" else p.variance * 0 + spread[name] ** 2
        q = checks.rubin(p.estimate, variance)
        rows.append(
            {
                "check": "R1",
                "status": "sap" if kind == "shift" else "extension",
                "case": f"{kind} {value:g} dB",
                "estimand": name,
                "resamples": len(p),
                "share_imputed": p.share_imputed.mean(),
            }
            | {k: q[k] for k in ("estimate", "low", "high")}
        )
    save(project, rows, "rnfl_checks", "development")


# Risk ---------------------------------------------------------------------------------------------------


def run_risk(project, settings, jobs):
    s, n = settings["risk"], jobs.count(settings["risk"]["replicates"])
    made, todo = risk.synthetic_settings(jobs.context), []
    for name in s["scenarios"]:
        true = risk_synthetic.truth(made, f"phase 7 {name}")
        todo += [(risk.coverage_block, name, true, *p) for p in jobs.split(n, 20)]
    d = pd.DataFrame(jobs.rows(todo))
    pd.DataFrame(d).to_parquet(scratch(project) / "risk_replicates.parquet")
    rows = []
    for (name, term, kind), p in d.groupby(["scenario", "term", "interval"], sort=False, dropna=False):
        row = {
            "scenario": name,
            "term": term,
            "interval": kind,
            "replicates": len(p),
            "truth": p.truth.mean(),
            "mean": p.estimate.mean(),
            "empirical_sd": p.estimate.std(ddof=1),
            "mean_se": p.se.mean(),
        }
        if p.covered.notna().all():
            row["coverage"] = p.covered.astype(float).mean()
            row["coverage_mcse"] = np.sqrt(row["coverage"] * (1 - row["coverage"]) / len(p))
        rows.append(row)
    save(project, rows, "risk_intervals_synthetic", "synthetic")
    a, b, c = jobs.run([(risk.coefficients,), (risk.error_shares,), (risk.ceiling,)])
    save(project, a, "risk_coefficients", "development")
    save(project, b, "risk_errors", "development")
    save(project, c, "risk_ceiling", "synthetic")


# Trials ----------------------------------------------------------------------------------------------------


def run_trials(project, settings, jobs):
    s, s6 = settings["trials"], enrichment.load_settings(project.root)
    low, high = s["type_i_band"]
    keys = ["purpose", "pattern", "effect", "method", "truth", "delta_control", "delta_treated"]

    def simulate(patterns, effects, purpose, n):
        jobs_ = [
            (trials.trial_block, settings, s6, p, e, purpose(e), *b)
            for p in patterns
            for e in effects
            for b in jobs.split(jobs.count(n, 50), 50)
        ]
        return trials.tidy(jobs.rows(jobs_, context=False), keys)

    first = simulate(s["patterns"], s["effects"], lambda e: "estimation" if e else "type_i", s["replicates"])
    null = first[(first.effect == 0) & ~first.method.str.startswith("delta")]
    outside = null[~null.rejected_share.between(low, high)].pattern.unique()
    again = (
        simulate(outside, [0.0], lambda e: "recheck", s["recheck_replicates"]) if len(outside) else first[:0]
    )
    save(project, pd.concat([first, again]), "trial_dropout", "trials")
    todo = [
        (trials.endpoint_block, settings, s6, m, *b)
        for m in s["endpoint"]["patterns"]
        for b in jobs.split(jobs.count(s["replicates"], 50), 50)
    ]
    save(
        project,
        trials.tidy(jobs.rows(todo, context=False), ["missing", "endpoint", "method", "truth"]),
        "trial_endpoints",
        "trials",
    )


# Enrichment -------------------------------------------------------------------------------------------------


def run_enrichment(project, settings, jobs):
    s6, e = enrichment.load_settings(project.root), settings["enrichment"]
    if jobs.scale < 1:
        settings = settings | {"enrichment": e | {"people": 50000}}
        e = settings["enrichment"]
    rows = jobs.rows([(enrich.calibration_block, s6, settings, k) for k in e["slopes"]], context=False)
    save(project, rows, "enrichment_calibration", "trials")
    save(project, enrich.auroc_table(s6, settings), "enrichment_auroc", "synthetic")
    n = jobs.count(e["checks"]["replicates"], 20)
    todo = [
        (enrich.check_block, settings, case, *b)
        for case in enrich.check_specs(s6, settings)
        for b in jobs.split(n, 50)
    ]
    keys = ["accuracy", "reliability", "latent_r2", "fraction", "per_arm", "effect", "truth", "method"]
    save(project, trials.tidy(jobs.rows(todo, context=False), keys), "enrichment_checks", "trials")


def run_gap(project, settings, jobs):
    s6, g = enrichment.load_settings(project.root), settings["gap"]
    if jobs.scale < 1:
        settings = settings | {"enrichment": settings["enrichment"] | {"people": 50000}}
    cases = [(case, null) for case in enrich.gap_cases(settings) for null in (True, False)]
    found = jobs.run([(enrich.gap_truth, s6, settings, *x) for x in cases], context=False)
    n, todo = jobs.count(g["replicates"], 20), []
    for (case, null), (spec, about) in zip(cases, found, strict=True):
        todo += [(enrich.gap_block, settings, case, spec, null, about, *b) for b in jobs.split(n, 50)]
    d = pd.DataFrame(jobs.rows(todo, context=False))
    keys = [
        "strategy",
        "serial_share",
        "serial_years",
        "sd",
        "months",
        "null",
        "analysis",
        "truth",
        "true_control_rate",
        "added_months",
        "screening_months",
        "screening_exams",
    ]
    if "sd" not in d:
        d["sd"] = np.nan
    d = d.groupby(keys, sort=False, dropna=False).sum().reset_index()
    k = d.replicates
    d["control_rate"] = d.control_rate_sum / k
    d["control_rate_mcse"] = np.sqrt((d.control_rate_squares / k - d.control_rate**2) / k)
    d["control_rate_bias_percent"] = 100 * (d.control_rate / d.true_control_rate - 1)
    d["bias_percent_mcse"] = 100 * d.control_rate_mcse / d.true_control_rate.abs()
    d["estimate"] = d.estimate_sum / k
    d["estimate_mcse"] = np.sqrt((d.estimate_squares / k - d.estimate**2) / k)
    d["effect_bias"] = d.estimate - d.truth
    d["rejected_share"] = d.rejected / k
    d["rejected_mcse"] = np.sqrt(d.rejected_share * (1 - d.rejected_share) / k)
    keep = [
        *keys,
        "replicates",
        "control_rate",
        "control_rate_mcse",
        "control_rate_bias_percent",
        "bias_percent_mcse",
        "estimate",
        "estimate_mcse",
        "effect_bias",
        "rejected_share",
        "rejected_mcse",
        "failed",
    ]
    save(project, d[keep].rename(columns={"sd": "noise_sd"}), "gap", "trials")


def run_posthoc(project, settings, jobs):
    rows = jobs.rows([(phase7_posthoc.visit_timing,), (phase7_posthoc.first_exams,)])
    save(project, rows, "posthoc", "development")


def run_conclusions(project, settings, jobs):
    rows, table = conclusions.register(results(project), project.production_results, settings)
    write_csv(rows, results(project) / "conclusion_evidence.csv")
    write_csv(table, results(project) / "conclusions.csv")


def run_figures(project, settings, jobs):
    phase7_figures.draw(project, settings)


# Record -----------------------------------------------------------------------------------------------------


def manifest(project, settings, workers, scale, seconds, invented) -> None:
    text = (project.root / "config/sensitivity_scenarios.yaml").read_text(encoding="utf-8")
    record = {
        "status": "complete" if scale == 1 else f"trial run at {scale:g} of the replicates",
        "outcomes": "invented" if invented else "development data",
        "protected_data_opened": False,
        "protected_tests_repeated": False,
        "git_commit": _git(project, "rev-parse", "HEAD"),
        "uncommitted_code": uncommitted_code(project),
        "settings_version": settings["version"],
        "settings_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "sap_version": settings["sap_version"],
        "seed": settings["run"]["seed"],
        "seconds": {k: round(v) for k, v in seconds.items()},
        "workers": workers,
        "processors": os.cpu_count(),
        "peak_memory_mb_per_process": peak_memory_mb(),
        "software": {"Python": platform.python_version(), "system": platform.system()}
        | {p: version(p) for p in ("numpy", "pandas", "scipy", "matplotlib")},
    }
    path = results(project) / "manifest.json"
    if set(seconds) != set(STAGES):
        path = results(project) / f"manifest_{'_'.join(seconds)}.json"
    save_json(record, path)


def phase7(project: Project, workers=None, scale=1.0, stages=STAGES, output=None) -> None:
    project = choose_output(project, scale != 1, output)
    settings = load_settings(project.root)
    workers = workers or os.cpu_count() or 1
    invented = scale != 1  # a trial run must not show results of real outcomes
    jobs, seconds = Jobs(project, settings, workers, scale, invented), {}
    try:
        for stage in STAGES:
            if stage in stages:
                start = time.perf_counter()
                globals()[f"run_{stage}"](project, settings, jobs)
                seconds[stage] = time.perf_counter() - start
                print(f"  {stage}: {seconds[stage]:.0f} s", flush=True)
    finally:
        jobs.close()
    manifest(project, settings, workers, scale, seconds, invented)
