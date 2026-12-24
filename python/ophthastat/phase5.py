"""Phase 5: can baseline age, MTD and PSD predict an eye's later slope? (H3)

Development patients only. The mixed regressions are fitted in R; benchmarks, scores and tables are
made here. Slopes, predictions and risks of single eyes stay in ``artifacts/phase5``, outside Git.
"""

import hashlib
import json
import os
import platform
import shlex
import subprocess
import time

import numpy as np
import pandas as pd
import sklearn

from . import phase5_figures, phase5_tables, risk_benchmarks, risk_inputs, risk_synthetic
from .access import _git, choose_output, uncommitted_code
from .config import Project
from .forecast_inputs import make_folds
from .phase2 import ModelRunError, r_environment
from .pipeline import write_csv, write_table

STAGES = ("inputs", "synthetic", "validate", "develop", "controls", "tables", "figures")
REAL_OUTCOMES = {"develop", "controls"}  # refused until the synthetic checks have passed
MODEL_COLUMNS = ["run", "set", "patient_id", "eye_id", "fold", "y", "age", "mtd", "psd"]


class RiskGateError(ModelRunError):
    """The analysis has not passed its synthetic checks."""


def folder(project: Project):
    return project.artifacts / "phase5"


def results(project: Project):
    return project.results / "phase5"


def run_r(project: Project, name: str) -> None:
    command = shlex.split(os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript"), posix=os.name != "nt")
    script = project.root / "r" / "phase5.R"
    try:
        done = subprocess.run([*command, str(script), name, str(project.root)], env=r_environment(project))
    except FileNotFoundError:
        raise ModelRunError("Rscript not found. Add R to PATH or set OPHTHASTAT_RSCRIPT.") from None
    if done.returncode:
        raise ModelRunError(f"R failed on {name!r}")


def cross_validate_in_r(project: Project, name: str, data: pd.DataFrame) -> None:
    columns = MODEL_COLUMNS + (["precision"] if "precision" in data else [])
    write_table(data[columns].astype({"run": str}), folder(project) / "inputs" / f"{name}.parquet")
    run_r(project, name)


def size(n: int, scale: float, least: int = 2) -> int:
    return max(least, round(n * scale))


def folds_of(patients, settings, repeats=1) -> pd.DataFrame:
    rule = settings["cross_validation"]
    return make_folds(patients, rule["folds"], repeats, rule["seed"])


def inputs(project: Project, settings: dict) -> None:
    """Predictors and folds. No outcome is read."""
    tables = risk_inputs.frozen_tables(project, settings, outcomes=False)
    base = risk_inputs.baseline_table(tables["risk_predictors"], tables["risk_landmarks"], settings)
    write_table(base, folder(project) / "inputs" / "baseline.parquet")
    folds = folds_of(base.patient_id, settings, settings["cross_validation"]["repeats"])
    write_table(folds, folder(project) / "inputs" / "folds.parquet")
    candidates = risk_inputs.candidates(project, settings)
    write_table(candidates, folder(project) / "inputs" / "candidates.parquet")
    write_csv(phase5_tables.availability(base, candidates, settings), results(project) / "availability.csv")


def synthetic(project: Project, settings: dict, scale: float) -> None:
    rule = settings["synthetic"]
    for name in rule["scenarios"]:
        true = risk_synthetic.truth(settings, name)
        sets = [
            risk_synthetic.simulate(settings, name, r, true)
            for r in range(size(rule["replicates"], scale, 4))
        ]
        data = pd.concat(sets, ignore_index=True)
        write_table(data.astype({"run": str}), folder(project) / "truth" / f"{name}.parquet")
        cross_validate_in_r(project, f"synthetic_{name}", data)
        if name in rule["benchmark_scenarios"]:
            some = [
                d[d.set == "train"].reset_index(drop=True)
                for d in sets[: size(rule["benchmark_replicates"], scale)]
            ]
            predictions, _ = risk_benchmarks.many(some, settings)
            write_table(predictions, folder(project) / "benchmarks" / f"synthetic_{name}.parquet")


def require_gate(project: Project) -> None:
    # A few data sets decide nothing, so a quick run relies on the full-size validation.
    where = project.production_results / "phase5" if project.output == "smoke" else results(project)
    path = where / "validation_gate.json"
    if not path.exists():
        raise RiskGateError("run the synthetic validation before using any later slope")
    if not json.loads(path.read_text(encoding="utf-8"))["passed"]:
        raise RiskGateError("the synthetic validation did not pass; real outcomes stay unused")


def develop(project: Project, settings: dict) -> None:
    """The main analysis, its repeats and the sensitivity cohorts."""
    main = risk_inputs.eye_table(risk_inputs.frozen_tables(project, settings), settings, project.study)
    folds = pd.read_parquet(folder(project) / "inputs" / "folds.parquet")
    repeats = [
        main.merge(f[["patient_id", "fold"]], on="patient_id", validate="many_to_one").assign(
            run=f"repeat_{r}"
        )
        for r, f in folds.groupby("repeat_id")
    ]
    first, rule = repeats[0], settings["reliability"]
    noise = settings["reliability"]["residual_sd_db"][2]
    eye_variance = rule["slope_sd"] ** 2 * (1 - settings["synthetic"]["base"]["patient_share"])
    precision = 1 / (eye_variance + noise**2 / first.sxx)
    rng = np.random.default_rng(settings["sensitivity"]["one_eye_seed"])
    one_eye = first.iloc[rng.permutation(len(first))].drop_duplicates("patient_id").sort_values("eye_id")
    runs = [
        *repeats,
        one_eye.assign(run="one_eye"),
        first.assign(run="precision_weighted", precision=precision / precision.mean()),
    ]
    for name, d in risk_inputs.sensitivity_cohorts(project, settings).items():
        f = folds_of(d.patient_id, settings)[["patient_id", "fold"]]
        if name == "linked_removed":  # a subset of the main cohort keeps its folds
            f = first[["patient_id", "fold"]].drop_duplicates()
        runs.append(d.merge(f, on="patient_id", validate="many_to_one").assign(run=name))
    data = pd.concat(runs, ignore_index=True).assign(set="train")
    if "precision" not in data:
        raise ValueError("no weights for the precision-weighted analysis")
    write_table(data, folder(project) / "inputs" / "eyes.parquet")
    cross_validate_in_r(project, "development", data)
    predictions, choices = risk_benchmarks.many(repeats, settings)
    write_table(predictions, folder(project) / "benchmarks" / "development.parquet")
    write_table(choices, folder(project) / "benchmarks" / "development_choices.parquet")


def controls(project: Project, settings: dict, scale: float) -> None:
    """The whole analysis again on outcomes swapped between patients."""
    d = pd.read_parquet(folder(project) / "inputs" / "eyes.parquet")
    d = d[d.run == "repeat_1"].drop(columns="precision")
    rule = settings["negative_controls"]
    shuffled = [
        risk_inputs.swap_outcomes(d, np.random.default_rng([rule["seed"], i])).assign(run=str(i))
        for i in range(size(rule["mixed"], scale, 4))
    ]
    data = pd.concat(shuffled, ignore_index=True)
    write_table(data, folder(project) / "inputs" / "shuffled.parquet")
    cross_validate_in_r(project, "shuffled_outcomes", data)
    predictions, _ = risk_benchmarks.many(shuffled[: size(rule["benchmarks"], scale)], settings)
    write_table(predictions, folder(project) / "benchmarks" / "shuffled.parquet")


def record_run(project, settings, record, stage, seconds, scale, made_by) -> None:
    text = (project.root / "config" / "risk_models.yaml").read_text(encoding="utf-8")
    record["stages"][stage] = {"seconds": round(seconds), "scale": scale, **made_by}
    record |= {
        "specification": settings["specification"],
        "sap_version": settings["sap_version"],
        "settings_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "split_membership_sha256": project.study["split"]["membership_sha256"],
        "output": project.output,
        "protected_access_log_exists": project.access_log.exists(),
        "python": platform.python_version(),
        "scikit_learn": sklearn.__version__,
        "machine": platform.platform(),
        "processors": os.cpu_count(),
    }
    versions = folder(project) / "r" / "versions.parquet"
    if versions.exists():
        v = pd.read_parquet(versions)
        record["software"] = dict(zip(v["item"], v["value"], strict=True))
    path = results(project) / "manifest.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def phase5(project: Project, scale: float = 1.0, stages=None, output: str | None = None) -> None:
    project = choose_output(project, scale != 1, output)
    settings, stages = risk_inputs.risk_settings(project), stages or STAGES
    path = results(project) / "manifest.json"
    record = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"stages": {}}
    for stage in [s for s in STAGES if s in stages]:
        start = time.monotonic()
        made_by = {
            "commit": _git(project, "rev-parse", "HEAD"),
            "uncommitted_code": uncommitted_code(project),
        }
        if stage in REAL_OUTCOMES:
            require_gate(project)
        if stage == "inputs":
            inputs(project, settings)
        elif stage == "synthetic":
            synthetic(project, settings, scale)
        elif stage == "validate":
            phase5_tables.validation(project, settings)
        elif stage == "develop":
            develop(project, settings)
        elif stage == "controls":
            controls(project, settings, scale)
        elif stage == "tables":
            phase5_tables.write_all(project, settings)
        else:
            phase5_figures.draw(project, settings)
        seconds = time.monotonic() - start
        record_run(project, settings, record, stage, seconds, scale, made_by)
        print(f"phase5 {stage}: {seconds:.0f} s", flush=True)
