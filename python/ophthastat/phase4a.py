"""Phase 4A from inputs to aggregate results: baseline RNFL and later mean sensitivity in GRAPE.

The real outcomes are fitted only after the synthetic validation has passed for the estimator in the
settings. docs/PHASE_4A_SPECIFICATION.md defines everything.
"""

import json
import os
import platform
import shlex
import subprocess
import time

import numpy as np
import pandas as pd

from . import phase4a_figures
from .access import _git, choose_output, uncommitted_code
from .biomarker_inputs import biomarker_settings, cohorts
from .biomarker_precision import precision_table
from .config import Project
from .phase2 import ModelRunError, r_environment
from .pipeline import write_csv

VALIDATION = ["validate", "validate_imputation", "validate_coverage"]
STAGES = ["inputs", *VALIDATION, "fit", "validate_post_hoc", "figures"]
NAMES = {
    "beta_star": "At equal true baseline sensitivity (beta-star, primary)",
    "b3": "At equal age and IOP only (b3)",
    "later": "Later exams, at equal observed baseline sensitivity",
}


class ValidationGateError(ModelRunError):
    """The estimator has not recovered its target on synthetic data."""


def folder(project: Project):
    return project.artifacts / "phase4a"


def results(project: Project):
    return project.results / "phase4a"


def read(project: Project, name: str) -> pd.DataFrame:
    return pd.read_parquet(folder(project) / "r" / f"{name}.parquet")


def run_r(project: Project, step: str, scale: float) -> None:
    command = shlex.split(os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript"), posix=os.name != "nt")
    script = project.root / "r" / "phase4a.R"
    try:
        done = subprocess.run(
            [*command, str(script), step, str(project.root), str(scale)], env=r_environment(project)
        )
    except FileNotFoundError:
        raise ModelRunError("Rscript not found. Add R to PATH or set OPHTHASTAT_RSCRIPT.") from None
    if done.returncode:
        raise ModelRunError(f"R step {step!r} failed")


# ---- Inputs and audit --------------------------------------------------------------------------


def _summary(name, group, x, digits=1) -> dict:
    q = x.quantile([0.25, 0.5, 0.75])
    return {
        "group": group,
        "measure": name,
        "n": int(x.notna().sum()),
        "missing": int(x.isna().sum()),
        "mean": round(x.mean(), digits),
        "sd": round(x.std(), digits),
        "q25": round(q[0.25], digits),
        "median": round(q[0.5], digits),
        "q75": round(q[0.75], digits),
    }


def characteristics(eyes, rows, floor) -> pd.DataFrame:
    """Baseline measures and visits by group. The RNFL groups also show how RNFL goes with first-exam
    sensitivity (see the change log of the specification)."""
    open_angle = eyes[eyes.category == "OAG"]
    groups = {
        "main cohort": eyes[eyes.in_main],
        "main cohort, RNFL above 60 um": eyes[eyes.in_main & (eyes.rnfl_um > floor)],
        "main cohort, RNFL 60 um or less": eyes[eyes.in_main & (eyes.rnfl_um <= floor)],
        "open-angle, RNFL missing": open_angle[open_angle.rnfl_um.isna()],
    }
    exams = pd.concat(rows.values()).drop_duplicates(["eye_id", "visit"]).groupby("eye_id")
    seen = pd.DataFrame({"visits": exams.size(), "years": exams.t.max()})
    out = []
    for name, e in groups.items():
        first = {"group": name, "patients": e.patient_id.nunique(), "eyes": len(e)}
        measures = {
            "RNFL (um)": e.rnfl_um,
            "central corneal thickness (um)": e.cct_um,
            "age (years)": e.age_years,
            "IOP (mmHg)": e.iop_mmhg,
            "mean sensitivity at the first exam (dB)": e.baseline_ms_db,
            "unseen locations at the first exam (%)": 100 * e.unseen_share,
            "exams per eye": e.eye_id.map(seen.visits),
            "follow-up (years)": e.eye_id.map(seen.years),
        }
        out += [first | _summary(k, name, x) for k, x in measures.items() if x.notna().any()]
    return pd.DataFrame(out)


def flow(eyes, rows) -> pd.DataFrame:
    def line(step, d, exams=None):
        return {"step": step, "patients": d.patient_id.nunique(), "eyes": d.eye_id.nunique(), "exams": exams}

    oag = eyes[eyes.category == "OAG"]
    out = [
        line("All eyes with follow-up in GRAPE", eyes),
        line("Open-angle category", oag, len(rows["open_angle_all"])),
        line("of these, no baseline RNFL (left out of E1)", oag[oag.rnfl_um.isna()]),
        line("Main cohort of E1", rows["main"], len(rows["main"])),
    ]
    checks = {
        "above_floor": "Sensitivity: RNFL above 60 um",
        "with_angle_closure": "Sensitivity: angle-closure eyes added",
        "few_unseen": "Sensitivity: 10% or fewer unseen locations at baseline",
    }
    for name, text in checks.items():
        out.append(line(text, rows[name], len(rows[name])))
    return pd.DataFrame(out).astype({"exams": "Int64"})


def availability(eyes) -> pd.DataFrame:
    """Why a value is absent. The three reasons are never merged."""
    e = eyes[eyes.category == "OAG"]
    missing = int(e.rnfl_um.isna().sum())
    absent = int(e[["age_years", "iop_mmhg", "cct_um"]].isna().any(axis=1).sum())
    unseen = 100 * e.unseen_share.mean()
    return pd.DataFrame(
        [
            ("Baseline RNFL", "missing", f"{missing} of {len(e)} open-angle eyes"),
            ("Age, IOP, corneal thickness", "complete", f"{absent} of {len(e)} eyes missing"),
            (
                "Locations recorded as not seen",
                "censored",
                f"{unseen:.1f}% of locations at the first exam; counted as 0 dB in the mean",
            ),
            ("Blind-spot locations", "excluded by design", "2 of 61 locations"),
            ("RNFL after the first visit", "never available", "not in the dataset"),
            ("Treatment during follow-up", "never available", "not in the dataset"),
        ],
        columns=["item", "status", "extent"],
    )


def between_eyes(eyes) -> pd.DataFrame:
    e = eyes[eyes.in_main].sort_values("eye_id")
    pairs = e[e.groupby("patient_id").eye_id.transform("size") == 2]
    rows = []
    for name, c in {
        "RNFL": "rnfl_um",
        "corneal thickness": "cct_um",
        "IOP": "iop_mmhg",
        "mean sensitivity at the first exam": "baseline_ms_db",
    }.items():
        x = pairs[c].to_numpy().reshape(-1, 2)
        both = np.vstack([x, x[:, ::-1]])  # each pair in both orders, so eye order does not matter
        rows.append((name, len(x), np.corrcoef(both.T)[0, 1]))
    return pd.DataFrame(rows, columns=["measure", "patients_with_two_eyes", "correlation"])


def inputs(project: Project, settings) -> None:
    made = cohorts(project, settings)
    out = folder(project) / "inputs"
    out.mkdir(parents=True, exist_ok=True)
    for name, d in made["rows"].items():
        d.to_parquet(out / f"{name}.parquet", index=False)
    main = made["rows"]["main"]
    main[["patient_id", "eye_id", "visit", "t"]].to_parquet(out / "design.parquet", index=False)
    made["eyes"].to_parquet(out / "eyes.parquet", index=False)
    where, eyes = results(project), made["eyes"]
    write_csv(flow(eyes, made["rows"]), where / "cohort_flow.csv")
    floor = project.study["grape"]["rnfl_floor_um"]
    write_csv(characteristics(eyes, made["rows"], floor), where / "characteristics.csv")
    write_csv(availability(eyes), where / "availability.csv")
    write_csv(between_eyes(eyes), where / "between_eye_correlation.csv")
    write_csv(precision_table(main.drop(columns="y"), settings), where / "precision.csv")


# ---- Synthetic validation ------------------------------------------------------------------------


def truths(settings) -> pd.DataFrame:
    rows = []
    for name, change in settings["validation"]["scenarios"].items():
        s = settings["validation"]["base"] | change
        gamma = s["correlation"] * s["slope_sd"] / s["intercept_sd"]
        share = s["intercept_sd"] ** 2 / (s["intercept_sd"] ** 2 + s["residual_sd"] ** 2)
        b3 = s["beta_star"] + gamma * s["b1"]
        rows.append(
            {"scenario": name, "beta_star": s["beta_star"], "b3": b3, "later": b3 - share * gamma * s["b1"]}
        )
    return pd.DataFrame(rows).set_index("scenario")


# estimand, structure, column, standard error, singular column
ESTIMATORS = [
    ("beta_star", "full", "beta_star", None, "star_singular"),
    ("beta_star", "plan", "plan_beta_star", None, "plan_singular"),
    ("b3", "full", "b3", "b3_se", "star_singular"),
    ("b3", "plan", "plan_b3", "plan_b3_se", "plan_singular"),
    ("later", "full", "later", "later_se", "later_singular"),
    ("later", "plan", "plan_later", "plan_later_se", None),
]


def recovery(d, settings) -> pd.DataFrame:
    truth, rows = truths(settings), []
    for name, part in d.groupby("scenario", sort=False):
        for estimand, structure, column, se, singular in ESTIMATORS:
            x = part[column].astype(float)
            ok = x.notna()
            target = truth.loc[name, estimand]
            error = x[ok] - target
            mcse = error.std() / np.sqrt(ok.sum())
            row = {
                "scenario": name,
                "estimand": estimand,
                "structure": structure,
                "replicates": len(part),
                "failed": int((~ok).sum()),
                "truth": target,
                "mean_estimate": x[ok].mean(),
                "bias": error.mean(),
                "bias_mcse": mcse,
                "bias_in_mcse": error.mean() / mcse,
                "median_bias": error.median(),
                "empirical_se": error.std(),
            }
            row["singular"] = part[singular].astype(float).mean() if singular else np.nan
            row["simplified"] = (part.plan_level > 0).mean() if structure == "plan" else 0.0
            if se:
                s = part.loc[ok, se].astype(float)
                hit = (error.abs() <= 1.959964 * s).mean()
                row |= {
                    "mean_model_se": np.sqrt((s**2).mean()),
                    "coverage": hit,
                    "coverage_mcse": np.sqrt(hit * (1 - hit) / ok.sum()),
                }
            rows.append(row)
    return pd.DataFrame(rows)


def gate(table, settings) -> dict:
    """The acceptance rule: bias of beta-star within 2 Monte Carlo standard errors."""
    name = settings["validation"]["acceptance"]
    t = table[(table.scenario == name) & (table.estimand == "beta_star")].set_index("structure")
    out = {
        s: {
            "bias": float(t.bias[s]),
            "mcse": float(t.bias_mcse[s]),
            "ratio": float(t.bias_in_mcse[s]),
            "passed": bool(abs(t.bias_in_mcse[s]) <= 2),
        }
        for s in ("plan", "full")
    }
    return {"scenario": name, "structures": out}


def validation_tables(project: Project, settings) -> None:
    out = results(project)
    d = read(project, "validation")
    table = recovery(d, settings)
    write_csv(table, out / "validation_recovery.csv")
    steps = d.groupby("scenario", sort=False).plan_level.value_counts(normalize=True).rename("share")
    write_csv(steps.reset_index().sort_values(["scenario", "plan_level"]), out / "validation_steps.csv")

    truth, c = truths(settings), read(project, "validation_coverage")
    target = np.array([truth.loc[s, e] for s, e in zip(c.scenario, c.estimand, strict=True)])
    c = c.assign(hit=(c.low <= target) & (target <= c.high), width=c.high - c.low)
    c = (
        c.groupby(["scenario", "estimand"], sort=False)
        .agg(
            replicates=("hit", "size"),
            coverage=("hit", "mean"),
            mean_width=("width", "mean"),
            singular_refits=("singular", "mean"),
            failed_refits=("failed", "mean"),
        )
        .reset_index()
    )
    c["coverage_mcse"] = np.sqrt(c.coverage * (1 - c.coverage) / c.replicates)
    write_csv(c, out / "validation_bootstrap.csv")

    m, rows = read(project, "validation_imputation"), []
    for (scenario, estimand), part in m.groupby(["scenario", "estimand"], sort=False):
        for method in ("complete_cases", "imputed"):
            error = part[method] - truth.loc[scenario, estimand]
            rows.append(
                {
                    "scenario": scenario,
                    "estimand": estimand,
                    "method": method,
                    "replicates": len(part),
                    "bias": error.mean(),
                    "bias_mcse": error.std() / np.sqrt(len(part)),
                    "empirical_se": error.std(),
                    "mean_eyes_missing": part.eyes_missing.mean(),
                }
            )
    write_csv(pd.DataFrame(rows), out / "validation_imputation.csv")
    _save_json(gate(table, settings), out / "validation_gate.json")


def post_hoc_table(project: Project, settings) -> None:
    """Recovery with settings close to the GRAPE fit. Added after the results; it decides nothing."""
    extra = settings["post_hoc_validation"]
    rule = {"base": settings["validation"]["base"] | extra["base"], "scenarios": extra["scenarios"]}
    table = recovery(read(project, "validation_post_hoc"), {"validation": rule})
    write_csv(table, results(project) / "validation_post_hoc.csv")


def require_validation(project: Project, settings) -> None:
    # A few synthetic data sets decide nothing, so a quick run relies on the full-size validation.
    where = project.production_results / "phase4a" if project.output == "smoke" else results(project)
    path, rule = where / "validation_gate.json", settings["structure_rule"]
    if not path.exists():
        raise ValidationGateError("run the synthetic validation before fitting GRAPE outcomes")
    if not json.loads(path.read_text(encoding="utf-8"))["structures"][rule]["passed"]:
        raise ValidationGateError(f'the "{rule}" estimator did not recover beta-star on synthetic data')


# ---- Real data ---------------------------------------------------------------------------------


def _interval(x) -> dict:
    x = x.dropna()
    low, high = np.percentile(x, [2.5, 97.5])
    return {"low": low, "high": high, "bootstrap_se": x.std()}


def estimate_tables(project: Project, settings) -> None:
    out, points = results(project), read(project, "estimates")
    rows, stability, agreement = [], [], []
    limit = settings["bootstrap"]["unstable_above"]
    for name, part in points.groupby("analysis", sort=False):
        draws = read(project, f"bootstrap_{name}")
        cohort = {
            "main": "main",
            "two_exam_baseline": "main",
            "e2_all_open_angle": "open_angle_all",
            "e2_main_cohort": "main",
        }.get(name, name)
        used = pd.read_parquet(folder(project) / "inputs" / f"{cohort}.parquet")
        if name == "two_exam_baseline":
            used = used[used.eye_id.isin(used.eye_id[used.visit >= 3])]
        size = {"patients": used.patient_id.nunique(), "eyes": used.eye_id.nunique(), "exams": len(used)}
        for p in part.itertuples():
            mine = draws[draws.predictor == p.predictor]
            kinds = ["beta_star", "b3", "later"] + (
                ["unadjusted"] if name == "main" and p.predictor == "rnfl" else []
            )
            for k in kinds:
                rows.append(
                    {
                        "analysis": name,
                        "predictor": p.predictor,
                        "estimand": k,
                        **size,
                        "estimate": getattr(p, k),
                        **_interval(mine[k]),
                        "resamples": len(mine),
                        "usable_resamples": int(mine[k].notna().sum()),
                        "model_se": {"b3": p.b3_se, "later": p.later_se}.get(k, np.nan),
                    }
                )
            gap = mine.beta_star - mine.later
            se = mine.beta_star.std()
            agreement.append(
                {
                    "analysis": name,
                    "predictor": p.predictor,
                    "beta_star": p.beta_star,
                    "later": p.later,
                    "difference": p.beta_star - p.later,
                    "difference_low": gap.quantile(0.025),
                    "difference_high": gap.quantile(0.975),
                    "se_of_beta_star": se,
                    "signs_differ": bool(np.sign(p.beta_star) != np.sign(p.later)),
                    "more_than_one_se_apart": bool(abs(p.beta_star - p.later) > se),
                    "dependent_on_adjustment": bool(
                        np.sign(p.beta_star) != np.sign(p.later) or abs(p.beta_star - p.later) > se
                    ),
                }
            )
        one = draws[draws.predictor == part.predictor.iloc[0]]
        first = part.iloc[0]
        for model in ("star", "later"):
            failed, singular = (
                one[f"{model}_failed"].mean(),
                one[f"{model}_singular"].astype(float).fillna(0).mean(),
            )
            stability.append(
                {
                    "analysis": name,
                    "model": {"star": "all exams", "later": "later exams"}[model],
                    "structure_used": first[f"{model}_step"],
                    "estimate_singular": bool(first[f"{model}_singular"]),
                    "resamples": len(one),
                    "failed": failed,
                    "singular": singular,
                    "unstable": bool(failed + singular > limit),
                }
            )
    write_csv(pd.DataFrame(rows), out / "estimates.csv")
    write_csv(pd.DataFrame(agreement), out / "adjustment_agreement.csv")
    write_csv(pd.DataFrame(stability), out / "bootstrap_stability.csv")
    write_csv(read(project, "parameters"), out / "model_parameters.csv")
    write_csv(read(project, "attempts").drop(columns="seconds"), out / "model_attempts.csv")
    steps = read(project, "by_step")[
        [
            "level",
            "step",
            "b1",
            "gamma",
            "beta_star",
            "b3",
            "later",
            "star_singular",
            "later_singular",
            "star_failed",
            "later_failed",
        ]
    ]
    write_csv(steps, out / "estimates_by_step.csv")
    _slope_line(project, settings)


def _slope_line(project: Project, settings) -> None:
    """Model-estimated mean change by RNFL, inside the observed range only."""
    eyes = pd.read_parquet(folder(project) / "inputs" / "eyes.parquet")
    rnfl = eyes.rnfl_um[eyes.in_main]
    p = read(project, "estimates")
    p = p[(p.analysis == "main") & (p.predictor == "rnfl")].iloc[0]
    draws = read(project, "bootstrap_main")
    draws = draws[(draws.predictor == "rnfl") & draws.beta_star.notna()]
    grid, rows = np.linspace(rnfl.min(), rnfl.max(), 41), []
    x = (grid - rnfl.mean()) / settings["units"]["rnfl_um"]
    for k in ("beta_star", "b3"):
        lines = draws.mean_slope.to_numpy()[:, None] + draws[k].to_numpy()[:, None] * x
        low, high = np.percentile(lines, [2.5, 97.5], axis=0)
        rows.append(
            pd.DataFrame(
                {
                    "estimand": k,
                    "rnfl_um": grid,
                    "db_per_year": p.mean_slope + p[k] * x,
                    "low": low,
                    "high": high,
                }
            )
        )
    write_csv(pd.concat(rows), results(project) / "slope_by_rnfl.csv")


def missing_tables(project: Project) -> None:
    out = results(project)
    points = read(project, "imputation_points")
    failures = points.groupby("estimand").failed.sum()
    pooled = read(project, "imputation_pooled")
    write_csv(pooled.assign(failed_refits=pooled.estimand.map(failures)), out / "imputation.csv")
    trace = read(project, "imputation_trace")
    by = trace.groupby("iteration").agg(
        b3_mean=("b3", "mean"),
        b3_sd=("b3", "std"),
        imputed_mean=("mean_imputed", "mean"),
        imputed_sd=("mean_imputed", "std"),
        refits_not_updated=("kept_old", "sum"),
    )
    write_csv(by.reset_index(), out / "imputation_trace.csv")


def diagnostic_tables(project: Project) -> None:
    out = results(project)
    r = read(project, "residuals")
    eyes = pd.read_parquet(folder(project) / "inputs" / "eyes.parquet").set_index("eye_id")
    r["baseline"] = r.eye_id.map(eyes.baseline_ms_db)
    effects = read(project, "random_effects")
    shape = [("residuals", r.residual)] + [
        (f"{g.removesuffix('_id')} {'intercept' if 'Int' in t else 'slope'}", x.value)
        for (g, t), x in effects.groupby(["group", "term"])
    ]
    write_csv(
        pd.DataFrame(
            [
                {"quantity": n, "n": len(x), "sd": x.std(), "skewness": x.skew(), "excess_kurtosis": x.kurt()}
                for n, x in shape
            ]
        ),
        out / "diagnostic_shape.csv",
    )
    cut = pd.qcut(r.eye_id.map(eyes.baseline_ms_db[r.eye_id.unique()]), 4, labels=False)
    rows = []
    for q, part in r.groupby(cut):
        rows.append(
            {
                "baseline_quarter": int(q) + 1,
                "baseline_from_db": part.baseline.min().round(1),
                "baseline_to_db": part.baseline.max().round(1),
                "patients": part.patient_id.nunique(),
                "eyes": part.eye_id.nunique(),
                "exams": len(part),
                "residual_sd": part.residual.std(),
                "mean_residual": part.residual.mean(),
            }
        )
    write_csv(pd.DataFrame(rows), out / "diagnostic_spread.csv")

    loo = read(project, "leave_one_out")
    estimates = pd.read_csv(out / "estimates.csv")
    main = estimates[(estimates.analysis == "main") & (estimates.predictor == "rnfl")].set_index("estimand")
    rows = []
    for k in ("beta_star", "b3", "later"):
        shift = loo[k] - main.estimate[k]
        rows.append(
            {
                "estimand": k,
                "estimate": main.estimate[k],
                "lowest": loo[k].min(),
                "highest": loo[k].max(),
                "largest_shift_in_se": shift.abs().max() / main.bootstrap_se[k],
                "patients_that_change_the_sign": int((np.sign(loo[k]) != np.sign(main.estimate[k])).sum()),
                "failed_refits": int(loo[k].isna().sum()),
            }
        )
    write_csv(pd.DataFrame(rows), out / "diagnostic_influence.csv")

    e = eyes[eyes.in_main]
    rows = [("RNFL, one value per eye", e.rnfl_um), ("age", e.age_years), ("IOP", e.iop_mmhg)]
    pairs = [
        {"with": n, "eyes": len(e), "correlation_with_baseline_mean_sensitivity": x.corr(e.baseline_ms_db)}
        for n, x in rows
    ]
    write_csv(pd.DataFrame(pairs), out / "baseline_structure_function.csv")


# ---- Driver ------------------------------------------------------------------------------------


def _save_json(content, path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def phase4a(project: Project, scale: float = 1.0, stages=None, output: str | None = None) -> None:
    project = choose_output(project, scale != 1, output)
    settings, stages = biomarker_settings(project), stages or STAGES
    path = results(project) / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"stages": {}}
    for stage in [s for s in STAGES if s in stages]:
        start = time.monotonic()
        made_by = {
            "commit": _git(project, "rev-parse", "HEAD"),
            "uncommitted_code": uncommitted_code(project),
        }
        if stage == "inputs":
            inputs(project, settings)
        elif stage in VALIDATION:
            run_r(project, stage, scale)
            if stage == VALIDATION[-1]:
                validation_tables(project, settings)
        elif stage == "validate_post_hoc":
            run_r(project, stage, scale)
            post_hoc_table(project, settings)
        elif stage == "fit":
            require_validation(project, settings)
            run_r(project, "fit", scale)
            estimate_tables(project, settings)
            missing_tables(project)
            diagnostic_tables(project)
        else:
            phase4a_figures.draw(project, settings)
        manifest["stages"][stage] = {
            "seconds": round(time.monotonic() - start),
            "scale": scale,
            **made_by,
            "structure_rule": settings["structure_rule"],
        }
        versions = folder(project) / "r" / "versions.parquet"
        manifest |= {
            "specification": settings["specification"],
            "sap_version": settings["sap_version"],
            "output": project.output,
            "dataset": settings["dataset"],
            "seeds": {k: settings[k]["seed"] for k in ("bootstrap", "imputation", "validation")},
            "python": platform.python_version(),
            "machine": platform.platform(),
            "protected_uwhvf_outcomes": "not opened; this phase reads GRAPE only",
        }
        if versions.exists():
            v = pd.read_parquet(versions)
            manifest["r_versions"] = dict(zip(v["item"], v["value"], strict=True))
        _save_json(manifest, path)
        print(f"phase4a {stage}: {manifest['stages'][stage]['seconds']} s", flush=True)
