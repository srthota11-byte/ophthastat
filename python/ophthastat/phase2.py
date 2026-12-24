"""Phase 2 from inputs to aggregate results. Development patients only."""

import json
import os
import platform
import shlex
import subprocess
import time
from importlib.metadata import version

import numpy as np
import pandas as pd

from . import phase2_figures, reliability, scoring
from .access import _git, assert_development, choose_output, load, uncommitted_code
from .config import Project
from .forecast_inputs import folder, model_settings, prepare
from .forecasting import ForecastTask, PopulationParameters, forecast_new_patients
from .linkage import duplicate_records
from .pipeline import write_csv, write_table
from .reference_model import NestedGaussian, fit_reml
from .visit_timing import visit_timing

OWN = "own_eye"
MAIN = "min3"


class ModelRunError(RuntimeError):
    """An R step stopped."""


def results(project: Project):
    return project.results / "phase2"


def r_environment(project: Project) -> dict:
    """Tells the R scripts where this run keeps its files."""
    return {**os.environ, "OPHTHASTAT_ARTIFACTS": str(project.artifacts)}


def run_r(project: Project, *arguments) -> None:
    command = shlex.split(os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript"), posix=os.name != "nt")
    script = project.root / "r" / "phase2.R"
    step, *rest = map(str, arguments)
    try:
        done = subprocess.run(
            [*command, str(script), step, str(project.root), *rest], env=r_environment(project)
        )
    except FileNotFoundError:
        raise ModelRunError("Rscript not found. Add R to PATH or set OPHTHASTAT_RSCRIPT.") from None
    if done.returncode:
        raise ModelRunError(f"R step {step!r} failed")


def read(project: Project, name: str) -> pd.DataFrame:
    return pd.read_parquet(folder(project) / f"{name}.parquet")


# ---- Synthetic validation --------------------------------------------------------------------


def simulation_tables(project: Project) -> None:
    out = results(project)
    d = read(project, "r/simulation")
    truth = {
        "base": -0.25, "high_noise": -0.25, "strong_progression": -1.0, "zero_progression": 0.0,
        "small_variances": -0.25, "few_patients_and_visits": -0.25, "noise_grows_with_damage": -0.25,
        "skewed_slopes": -0.25,
    }  # fmt: skip
    spread = {"patient_intercept_sd": 3.0, "patient_slope_sd": 0.25, "eye_intercept_sd": 2.5,
              "eye_slope_sd": 0.2, "residual_sd": 1.3}  # fmt: skip
    special = {
        "small_variances": {"patient_slope_sd": 0.05, "eye_slope_sd": 0.03},
        "high_noise": {"residual_sd": 2.5},
    }
    rows, variances = [], []
    for name, part in d.groupby("scenario", sort=False):
        ok = part[~part.failed]
        n, error = len(ok), ok.slope_db_per_year - truth[name]
        hit = (error.abs() <= 1.959964 * ok.slope_se).mean()
        intercept = ok.intercept_db + 6
        row = {
            "scenario": name, "replicates": len(part), "failed_fits": int(part.failed.sum()),
            "any_singular_attempt": part.any_singular.mean(), "any_warning": (part.warnings > 0).mean(),
            "final_singular": ok.final_singular.mean(), "simplified": (ok.level > 0).mean(),
            "true_slope": truth[name], "slope_bias": error.mean(), "slope_bias_mcse": error.std() / np.sqrt(n),
            "slope_empirical_se": error.std(), "slope_mean_model_se": np.sqrt((ok.slope_se**2).mean()),
            "slope_coverage": hit, "slope_coverage_mcse": np.sqrt(hit * (1 - hit) / n),
            "intercept_bias": intercept.mean(), "intercept_bias_mcse": intercept.std() / np.sqrt(n),
            "intercept_coverage": (intercept.abs() <= 1.959964 * ok.intercept_se).mean(),
        }  # fmt: skip
        row["bias_within_2_mcse"] = abs(row["slope_bias"]) <= 2 * row["slope_bias_mcse"]
        row["coverage_93_to_97"] = 0.93 <= hit <= 0.97
        for c in ("mae_m0", "mae_m1", "mae_m3", "mae_oracle", "forecast_bias", "prediction_coverage",
                  "prediction_coverage_with_beta", "conditional_slope_coverage", "conditioning_error"):  # fmt: skip
            row[c], row[f"{c}_mcse"] = ok[c].mean(), ok[c].std() / np.sqrt(n)
        rows.append(row)
        for quantity, value in (spread | special.get(name, {})).items():
            x = ok[quantity]
            variances.append({"scenario": name, "quantity": quantity, "true": value, "mean": x.mean(),
                              "median": x.median(), "bias": x.mean() - value, "mcse": x.std() / np.sqrt(n),
                              "estimated_as_zero": (x == 0).mean()})  # fmt: skip
    write_csv(pd.DataFrame(rows), out / "simulation_recovery.csv")
    write_csv(pd.DataFrame(variances), out / "simulation_variances.csv")
    write_csv(
        reliability.simulated_slope_recovery(read(project, "r/simulated_slopes")),
        out / "simulation_slope_shrinkage.csv",
    )
    compare_fits(project, "r/shared_exams", "r/shared_fits", "implementations_synthetic.csv")


def compare_fits(project, exams, fits, name) -> None:
    table = read(project, fits)
    table["python"] = table.quantity.map(fit_reml(read(project, exams)))
    table = table.dropna(subset=["lme4"])
    table["largest_difference"] = table[["lme4", "nlme", "python"]].max(axis=1) - table[
        ["lme4", "nlme", "python"]
    ].min(axis=1)
    write_csv(table, results(project) / name)


# ---- Cross-validation ------------------------------------------------------------------------


def check_forecasts(project, predictions, parameters) -> pd.DataFrame:
    """Repeat the M2 and M3 forecasts of repeat 1 in Python, through the Phase 1 leakage guard."""
    tasks, histories = read(project, "inputs/tasks"), read(project, "inputs/histories")
    folds = read(project, "inputs/folds")
    folds = folds[folds.repeat_id == 1]
    own = histories[histories.same_eye].rename(columns={"y": "mtd_db"}).assign(psd_db=np.nan)
    rows = []
    for p in parameters[parameters.model.isin(["M2", "M3"])].itertuples():
        held = set(folds.patient_id[folds.fold == p.fold])
        population = PopulationParameters(p._asdict(), frozenset(set(folds.patient_id) - held), "development")
        for task, marks in tasks[tasks.patient_id.isin(held)].groupby("task"):
            history = own[(own.task == task) & own.eye_id.isin(marks.eye_id)]
            marks = marks[["patient_id", "eye_id", "landmark_t", "target_t"]]
            mine = forecast_new_patients(NestedGaussian(), population, ForecastTask.build(history, marks))
            theirs = predictions[
                (predictions.task == task) & (predictions.model == p.model)
                & (predictions.use == OWN) & (predictions.fold == p.fold)
            ]  # fmt: skip
            both = mine.merge(theirs, on="eye_id", validate="one_to_one")
            rows.append((p.model, task, len(both), (both.mean_db - both["mean"]).abs().max(),
                         (both.sd_db - both.sd).abs().max()))  # fmt: skip
    d = pd.DataFrame(
        rows, columns=["model", "task", "eyes", "largest_mean_difference", "largest_sd_difference"]
    )
    return d.groupby(["model", "task"], as_index=False).agg(
        {"eyes": "sum", "largest_mean_difference": "max", "largest_sd_difference": "max"}
    )


def table_of(rows, boot, levels, keys=("task", "model", "use")) -> pd.DataFrame:
    return pd.DataFrame(
        [
            dict(zip(keys, k, strict=True)) | scoring.summarise(part, boot, levels)
            for k, part in rows.groupby(list(keys), sort=False)
        ]
    )


def differences(rows, boot, task) -> pd.DataFrame:
    """Gains of M3 over each comparator, paired by patient."""
    m3 = ("M3", OWN)
    others = [(("M0", OWN), m3), (("M1", OWN), m3), (("M2", OWN), m3), (("M7", OWN), m3),
              (("M3", "population"), m3), (m3, ("M3", "both_eyes"))]  # fmt: skip
    have = set(zip(rows.model, rows.use, strict=True))
    out = []
    for comparator, model in others:
        if comparator in have and model in have:
            for metric in ("absolute", "crps"):
                d = scoring.paired(rows, model, comparator, metric)
                out.append({"task": task, "model": " ".join(model), "comparator": " ".join(comparator),
                            "loss": {"absolute": "MAE", "crps": "CRPS"}[metric], **scoring.difference(d, boot)})  # fmt: skip
    return pd.DataFrame(out)


def calibration(rows, boot) -> pd.DataFrame:
    """Observed regressed on predicted: 0 and 1 are ideal. Patients weigh equally."""
    out = []
    for (task, model, use), d in rows.groupby(["task", "model", "use"], sort=False):
        w = 1 / d.groupby("patient_id").eye_id.transform("size")
        m = pd.DataFrame({"w": w, "x": w * d["mean"], "y": w * d.y, "xx": w * d["mean"] ** 2,
                          "xy": w * d["mean"] * d.y}).groupby(d.patient_id).sum()  # fmt: skip

        def line(s):
            n, x, y, xx, xy = np.moveaxis(np.atleast_2d(s), 1, 0)
            slope = (xy / n - x * y / n**2) / (xx / n - (x / n) ** 2)
            return np.column_stack([y / n - slope * x / n, slope])

        draws = np.percentile(line(boot.means(m.to_numpy())), [2.5, 97.5], axis=0)
        a, b = line(m.mean().to_numpy())[0]
        out.append({"task": task, "model": model, "use": use, "intercept": a, "intercept_low": draws[0, 0],
                    "intercept_high": draws[1, 0], "slope": b, "slope_low": draws[0, 1],
                    "slope_high": draws[1, 1]})  # fmt: skip
    return pd.DataFrame(out)


def subgroup_tables(rows, tasks, histories, boot, settings) -> pd.DataFrame:
    rule, levels = settings["subgroups"], settings["intervals"]
    own = histories[(histories.task == MAIN) & histories.same_eye].sort_values(["eye_id", "t"])
    first = own[own.groupby("eye_id").cumcount() < 2].groupby("eye_id").y.mean()
    marks = tasks[tasks.task == MAIN].set_index("eye_id")
    features = pd.DataFrame(
        {
            "horizon (years)": marks.target_t - marks.landmark_t,
            "baseline MTD (dB)": first,
            "exams in history": marks.history_fields,
            "years of history": marks.landmark_t,
        }
    )
    cuts = {
        "horizon (years)": rule["horizon_years"],
        "baseline MTD (dB)": rule["baseline_mtd_db"],
        "exams in history": [2, 3, 40],
        "years of history": rule["followup_years"],
    }
    out = []
    for name, edges in cuts.items():
        right = name in ("baseline MTD (dB)", "exams in history")
        edges = [edges[0] - 1e-6, *edges[1:-1], edges[-1] + 1e-6]
        group = pd.cut(features[name], edges, right=right).reindex(rows.eye_id).to_numpy()
        for (label, model, use), part in rows.groupby([group, rows.model, rows.use], observed=True):
            shown = f"{label.left:.3g} to {label.right:.3g}" if name != "exams in history" else (
                "3" if label.right == 3 else "4 or more")  # fmt: skip
            row = {"by": name, "group": shown, "model": model, "use": use}
            if part.patient_id.nunique() < rule["minimum_patients"]:
                row |= {"patients": part.patient_id.nunique(), "eyes": len(part), "note": "too few patients"}
            else:
                row |= scoring.summarise(part, boot, levels) | {"note": ""}
            out.append(row)
    return pd.DataFrame(out)


def history_lengths(rows, tasks, boot) -> pd.DataFrame:
    """What each history-length comparison holds fixed, with the scores."""
    marks = tasks.assign(horizon=tasks.target_t - tasks.landmark_t)
    sets = {t: set(marks.eye_id[marks.task == t]) for t in marks.task.unique()}
    common = set.intersection(*(sets[t] for t in ("min3", "min4", "min5")))
    designs = [("each rule's own eyes", t, sets[t], "nothing") for t in ("min3", "min4", "min5")]
    designs += [("eyes present under all three rules", t, common, "eyes") for t in ("min3", "min4", "min5")]
    designs += [("last 3, 4 or 5 exams only", f"min5_last{k}", sets["min5"], "eyes, landmark, target, horizon")
                for k in (3, 4, 5)]  # fmt: skip
    out = []
    for design, task, eyes, fixed in designs:
        d = rows[(rows.task == task) & rows.eye_id.isin(eyes) & (rows.use == OWN)]
        m = marks[(marks.task == task) & marks.eye_id.isin(eyes)]
        for model, part in d.groupby("model"):
            p = scoring.by_patient(part, ["absolute"]).absolute
            low, high = boot.interval(p)
            out.append({"design": design, "held_fixed": fixed, "task": task, "model": model,
                        "patients": len(p), "eyes": len(part), "median_exams": m.history_fields.median(),
                        "median_landmark_years": m.landmark_t.median(), "median_horizon_years": m.horizon.median(),
                        "mae": p.mean(), "mae_low": low, "mae_high": high})  # fmt: skip
    return pd.DataFrame(out)


def value_of_older_exams(rows, boot) -> pd.DataFrame:
    """Same eyes, landmark and target: error with the last 3 exams minus error with more."""
    out = []
    for model in ("M0", "M1", "M2", "M3"):
        d = rows[(rows.model == model) & (rows.use == OWN)]
        loss = {k: scoring.by_patient(d[d.task == f"min5_last{k}"], ["absolute"]).absolute for k in (3, 4, 5)}
        for k in (4, 5):
            gain = scoring.difference(loss[3] - loss[k], boot)
            out.append({"model": model, "comparison": f"last {k} exams instead of last 3", **gain})
    return pd.DataFrame(out)


def crossval_tables(project: Project) -> None:
    out, settings = results(project), model_settings(project)
    levels = settings["intervals"]
    boot = scoring.Bootstrap(**settings["bootstrap"])
    predictions, targets = read(project, "r/predictions"), read(project, "targets/targets")
    parameters, attempts = read(project, "r/parameters"), read(project, "r/attempts")
    assert_development(project, predictions)
    assert_development(project, targets)
    tasks, histories = read(project, "inputs/tasks"), read(project, "inputs/histories")

    first = predictions[(predictions.repeat_id == 1) & (predictions.variant == "main")]
    # Truncated histories hold no exams of the other eye, so "both eyes" would only repeat "own eye".
    with_other = set(histories.task[~histories.same_eye])
    first = first[(first.use != "both_eyes") | first.task.isin(with_other)]
    write_csv(
        check_forecasts(
            project, first, parameters[(parameters.repeat_id == 1) & (parameters.variant == "main")]
        ),
        out / "implementations_forecasts.csv",
    )
    rows = scoring.losses(first, targets, levels)
    write_table(rows, folder(project) / "scored.parquet")
    write_csv(table_of(rows, boot, levels), out / "cv_performance.csv")
    gains = [differences(part, boot, task) for task, part in rows.groupby("task", sort=False)]
    write_csv(pd.concat(gains), out / "cv_differences.csv")
    write_csv(calibration(rows, boot), out / "cv_calibration.csv")
    main = rows[rows.task == MAIN]
    write_csv(subgroup_tables(main, tasks, histories, boot, settings), out / "cv_subgroups.csv")
    write_csv(history_lengths(rows, tasks, boot), out / "cv_history_length.csv")

    write_csv(value_of_older_exams(rows, boot), out / "cv_older_exams.csv")

    m3 = ("M3", OWN)
    spread, power = scoring.h1_power(
        scoring.paired(main, m3, ("M0", OWN)), scoring.paired(main, m3, ("M1", OWN)),
        settings["h1_power"], settings["bootstrap"]["resamples"],
    )  # fmt: skip
    write_csv(spread, out / "h1_loss_differences.csv")
    write_csv(power, out / "h1_power.csv")

    # Other fold assignments, and the run without any suspected repeated person.
    linked = set(read(project, "inputs/linked").patient_id)
    goal = targets[targets.task == MAIN]
    repeats = []
    for (variant, repeat), part in predictions[predictions.task == MAIN].groupby(["variant", "repeat_id"]):
        wanted = goal[~goal.patient_id.isin(linked)] if variant == "linked_removed" else goal
        scored = scoring.losses(part, wanted, levels)
        for model in ("M0", "M1", "M2", "M3"):
            d = scored[(scored.model == model) & (scored.use == OWN)]
            row = {"variant": variant, "repeat": repeat, "model": model, "patients": d.patient_id.nunique(),
                   "eyes": len(d), "mae": scoring.by_patient(d, ["absolute"]).absolute.mean()}  # fmt: skip
            if model != "M3":
                gain = scoring.difference(scoring.paired(scored, m3, (model, OWN)), boot)
                row |= {f"m3_{k}": gain[k] for k in ("gain", "gain_low", "gain_high")}
            repeats.append(row)
    write_csv(pd.DataFrame(repeats), out / "cv_repeats_and_linked.csv")

    # Every attempt, including failures.
    keys = ["variant", "model", "level", "step", "optimiser", "converged", "singular", "messages"]
    write_csv(
        attempts.groupby(keys, dropna=False).size().rename("fits").reset_index(), out / "cv_convergence.csv"
    )
    shown = parameters.drop(columns=["training_patients", "training_exams"])
    numbers = [c for c in shown.select_dtypes("number") if c not in ("repeat_id", "fold", "level")]
    write_csv(
        shown[shown.variant == "main"].groupby(["model", "step"])[numbers].agg(["min", "median", "max"])
        .stack(0, future_stack=True).rename_axis(["model", "step", "quantity"]).dropna().reset_index(),
        out / "cv_parameters.csv",
    )  # fmt: skip


# ---- All development patients ----------------------------------------------------------------


def full_tables(project: Project) -> None:
    out, settings = results(project), model_settings(project)
    exams, parameters = read(project, "inputs/exams"), read(project, "r/full_parameters")
    write_csv(parameters, out / "population_parameters.csv")
    write_csv(read(project, "r/full_attempts").drop(columns="seconds"), out / "population_convergence.csv")
    compare_fits(project, "inputs/exams", "r/full_fits", "implementations_development.csv")
    fit = parameters[parameters.model == "M3"].iloc[0]
    effects, residuals = read(project, "r/effects"), read(project, "r/residuals")
    write_csv(reliability.design_reliability(fit), out / "slope_reliability_design.csv")
    write_csv(reliability.observed_reliability(exams, effects, fit), out / "slope_reliability_observed.csv")
    write_csv(reliability.split_half(exams, settings["bootstrap"]["seed"]), out / "slope_half_agreement.csv")
    write_csv(reliability.residual_checks(residuals), out / "residual_checks.csv")
    write_csv(
        reliability.residual_links(exams, fit, settings["bootstrap"]["seed"]), out / "residual_links.csv"
    )
    write_csv(reliability.shapes(residuals, effects, exams), out / "distribution_shapes.csv")
    model, plain = visit_timing(read(project, "timing"), settings["visit_timing"]["mtd_unit_db"])
    write_csv(model, out / "visit_timing_model.csv")
    write_csv(plain, out / "visit_timing_medians.csv")
    export = reliability.trial_parameters(fit, read(project, "r/parameter_bootstrap"), exams)
    save_json(export, out / "trial_simulation_parameters.json")


def save_json(data, path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    def tidy(x):
        if isinstance(x, dict):
            return {k: tidy(v) for k, v in x.items()}
        if isinstance(x, list):
            return [tidy(v) for v in x]
        return float(f"{x:.6g}") if isinstance(x, float) else x

    path.write_text(json.dumps(tidy(data), indent=1) + "\n", encoding="utf-8", newline="\n")


def cohort_table(project: Project) -> None:
    """Sizes of every task, and of the training data."""
    tasks, exams, linked = (read(project, f"inputs/{n}") for n in ("tasks", "exams", "linked"))
    rows = [{"data": "training exams (rate cohort)", "patients": exams.patient_id.nunique(),
             "eyes": exams.eye_id.nunique(), "exams": len(exams)}]  # fmt: skip
    histories = read(project, "inputs/histories")
    for task, part in tasks.groupby("task", sort=False):
        h = histories[histories.task == task]
        rows.append({"data": task, "patients": part.patient_id.nunique(), "eyes": len(part),
                     "exams": int(h.same_eye.sum()), "eyes_with_other_eye_history": h[~h.same_eye].eye_id.nunique()})  # fmt: skip
    visits = load(project, "uwhvf", "visits")
    links = pd.read_parquet(project.private / "uwhvf_links.parquet")
    dropped = duplicate_records(visits, dict(zip(links.patient_id, links.person_id, strict=True)))
    seen = set(visits.patient_id)
    rows.append({"data": "suspected repeated record numbers, development side",
                 "patients": len(set(linked.patient_id) & seen)})  # fmt: skip
    rows.append({"data": "of those, already set aside in the main analysis", "patients": len(dropped & seen)})
    write_csv(pd.DataFrame(rows).astype({"eyes": "Int64", "exams": "Int64", "eyes_with_other_eye_history": "Int64"}),
              results(project) / "cohorts.csv")  # fmt: skip


def manifest(project: Project, seconds: dict, status: str) -> None:
    import hashlib

    settings = model_settings(project)
    r = read(project, "r/versions")
    # The settings file is hashed with uniform line endings, so Windows and Linux agree.
    text = (project.root / "config" / "models.yaml").read_text(encoding="utf-8")
    record = {
        "status": status,
        "git_commit": _git(project, "rev-parse", "HEAD"),
        "uncommitted_code": uncommitted_code(project),
        "sap_version": project.study["sap_version"],
        "specification": settings["specification"],
        "split_membership_sha256": project.study["split"]["membership_sha256"],
        "model_settings_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "dataset_files": {f["path"]: f["sha256"] for f in project.datasets["uwhvf"]["files"]},
        "seeds": {
            k: settings[k]["seed"]
            for k in ("cross_validation", "bootstrap", "parameter_bootstrap", "simulation", "h1_power")
        },  # fmt: skip
        "protected_access_log_exists": project.access_log.exists(),
        "software": dict(zip(r.item, r.value, strict=True))
        | {"Python": platform.python_version(), "system": platform.system()}
        | {p: version(p) for p in ("numpy", "pandas", "scipy", "pyarrow", "matplotlib")},
        "seconds": {k: round(v) for k, v in seconds.items()},
        "processors": os.cpu_count(),
    }
    save_json(record, results(project) / "manifest.json")


def phase2(project: Project, replicates: int | None = None, output: str | None = None) -> None:
    full = model_settings(project)["simulation"]["replicates"]
    project = choose_output(project, replicates is not None and replicates != full, output)
    clock, seconds = time.perf_counter(), {}

    def did(name):
        nonlocal clock
        seconds[name], clock = time.perf_counter() - clock, time.perf_counter()
        print(f"  {name}: {seconds[name]:.0f} s", flush=True)

    run_r(project, "simulate", *([replicates] if replicates else []))
    simulation_tables(project)
    did("synthetic validation")
    prepare(project)
    cohort_table(project)
    did("inputs")
    run_r(project, "crossval")
    crossval_tables(project)
    did("cross-validation")
    run_r(project, "full")
    full_tables(project)
    did("fit on all development patients")
    phase2_figures.draw(project)
    did("figures")
    manifest(project, seconds, "complete" if project.output == "production" else f"{project.output} run")
