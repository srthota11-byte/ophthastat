"""Phase 3: Bayesian longitudinal models, from inputs to aggregate results.

Development patients only. R and Stan write draws and forecasts to ``artifacts/phase3``, outside
Git. This module prepares their inputs, joins forecasts with the target values that R never
sees, and writes aggregate tables.
"""

import hashlib
import json
import os
import platform
import shlex
import subprocess
import time

import pandas as pd
import yaml

from . import phase3_figures, phase3_tables
from .access import _git, choose_output, load, uncommitted_code
from .biomarker_inputs import biomarker_settings, cohorts
from .config import Project
from .forecast_inputs import prepare
from .phase2 import ModelRunError

# Steps of r/phase3.R, in order, between the inputs and the tables.
R_STAGES = ("versions", "prior", "sbc", "recovery", "slopes", "benchmark", "fit", "crossval", "sensitivity",
            "fit_m5", "crossval_m5", "sensitivity_m5", "fit_extensions", "crossval_extensions", "pointwise", "grape")  # fmt: skip
STAGES = ("inputs", *R_STAGES, "tables", "figures")
# Nothing is fitted to a real outcome before these are on file.
BEFORE_REAL_DATA = ("prior_predictive", "sbc_M3", "sbc_M4", "recovery")
REAL_DATA = {"benchmark", "fit", "crossval", "sensitivity", "fit_m5", "crossval_m5", "sensitivity_m5",
             "fit_extensions", "crossval_extensions", "pointwise", "grape"}  # fmt: skip


def settings_of(project: Project) -> dict:
    path = project.root / "config" / "bayesian_models.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def folder(project: Project):
    return project.artifacts / "phase3"


def results(project: Project):
    return project.results / "phase3"


def run_r(project: Project, step: str, scale: float) -> None:
    command = shlex.split(os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript"), posix=os.name != "nt")
    script = project.root / "r" / "phase3.R"
    environment = {**os.environ, "OPHTHASTAT_ARTIFACTS": str(project.artifacts)}
    try:
        done = subprocess.run([*command, str(script), step, str(project.root), str(scale)], env=environment)
    except FileNotFoundError:
        raise ModelRunError("Rscript not found. Add R to PATH or set OPHTHASTAT_RSCRIPT.") from None
    if done.returncode:
        raise ModelRunError(f"R step {step!r} failed")


def by_hash(patients, seed: int, size: int) -> list[str]:
    """A reproducible subset that depends on nothing but patient numbers."""
    return sorted(set(patients), key=lambda p: hashlib.sha256(f"{seed}:{p}".encode()).hexdigest())[:size]


def pointwise_exams(project: Project, rule: dict, seed: int) -> pd.DataFrame:
    """Every tested location of a few patients with many exams. Floor values are flagged as such."""
    exams = load(project, "uwhvf", "rate_exams")
    many = exams.groupby("eye_id").visit.transform("size") >= rule["minimum_exams"]
    exams = exams[many]
    exams = exams[exams.patient_id.isin(by_hash(exams.patient_id, seed, rule["patients"]))]
    points = load(project, "uwhvf", "points")
    points = points[points.status != "blind_spot"]
    out = exams[["patient_id", "eye_id", "visit", "t"]].merge(
        points, on=["eye_id", "visit"], validate="one_to_many"
    )
    out["y"], out["floor"] = out.sensitivity_db, out.status == "left_censored"
    return out[["patient_id", "eye_id", "visit", "t", "location", "y", "floor"]].reset_index(drop=True)


def inputs(project: Project, settings: dict) -> None:
    """The same exams, folds, tasks and histories as Phase 2, plus two subsets and the GRAPE cohort."""
    out = folder(project)
    prepare(project, out)
    exams = pd.read_parquet(out / "inputs/exams.parquet")
    subset = by_hash(exams.patient_id, settings["seeds"]["benchmark"], 300)
    pd.DataFrame({"patient_id": subset}).to_parquet(out / "inputs/subset.parquet", index=False)
    rule = settings["pointwise"]
    pointwise_exams(project, rule, settings["seeds"]["pointwise"]).to_parquet(
        out / "inputs/points.parquet", index=False
    )
    try:
        grape = cohorts(project, biomarker_settings(project))["rows"]["main"]
        grape.to_parquet(out / "inputs/grape.parquet", index=False)
    except FileNotFoundError:
        print("  GRAPE is not available; its step cannot run", flush=True)


def require_synthetic_checks(project: Project, stage: str) -> None:
    if stage not in REAL_DATA:
        return
    missing = [n for n in BEFORE_REAL_DATA if not (folder(project) / "r" / f"{n}.parquet").exists()]
    if missing:
        raise ModelRunError(
            f"{stage} uses real outcomes; first run the synthetic checks: {', '.join(missing)}"
        )


def phase3(project: Project, scale: float = 1.0, stages=None, output: str | None = None) -> None:
    project = choose_output(project, scale != 1, output)
    settings, stages = settings_of(project), stages or STAGES
    path = results(project) / "manifest.json"
    record = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"stages": {}}
    for stage in [s for s in STAGES if s in stages]:
        start = time.monotonic()
        made_by = {
            "commit": _git(project, "rev-parse", "HEAD"),
            "uncommitted_code": uncommitted_code(project),
        }
        require_synthetic_checks(project, stage)
        if stage == "inputs":
            inputs(project, settings)
        elif stage in R_STAGES:
            run_r(project, stage, scale)
        elif stage == "tables":
            phase3_tables.write_all(project, settings)
        else:
            phase3_figures.draw(project, settings)
        record["stages"][stage] = {"seconds": round(time.monotonic() - start), "scale": scale, **made_by}
        text = (project.root / "config" / "bayesian_models.yaml").read_text(encoding="utf-8")
        record |= {
            "specification": settings["specification"],
            "sap_version": settings["sap_version"],
            "settings_sha256": hashlib.sha256(text.encode()).hexdigest(),
            "split_membership_sha256": project.study["split"]["membership_sha256"],
            "output": project.output,
            "seeds": settings["seeds"],
            "protected_access_log_exists": project.access_log.exists(),
            "python": platform.python_version(),
            "machine": platform.platform(),
            "processors": os.cpu_count(),
        }
        versions = folder(project) / "r" / "versions.parquet"
        if versions.exists():
            v = pd.read_parquet(versions)
            record["software"] = dict(zip(v["item"], v["value"], strict=True))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
        print(f"phase3 {stage}: {record['stages'][stage]['seconds']} s", flush=True)
