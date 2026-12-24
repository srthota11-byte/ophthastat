"""Population models of the protected evaluation, fitted beforehand to development patients only.

The files hold population quantities. Which patients informed them is recorded by checksum and
looked up again in the development tables, so no model file names a patient.
"""

import json
import shutil
import subprocess
from pathlib import Path

import pandas as pd

from . import risk_inputs
from .config import Project
from .phase2 import ModelRunError, r_environment
from .pipeline import write_table
from .protected_gate import Namespace, binary_digest, frame_digest, list_digest, r_command
from .split import DEVELOPMENT, SplitError, partition_of

NEEDED = {"H1": ("M3_lme4",), "H2": ("M3_stan", "M4_stan"), "H3": ("H3",)}
EXAMS = ["patient_id", "eye_id", "t", "position", "age_years", "y"]
RISK = ["patient_id", "eye_id", "age", "mtd", "psd", "y"]


def folder(project: Project) -> Path:
    return project.artifacts / "confirm" / "development"


def run_r(project: Project, step: str, work: Path, *extra) -> None:
    command = [*r_command(), str(project.root / "r" / "confirm.R"), step, str(project.root), str(work)]
    try:
        done = subprocess.run([*command, *map(str, extra)], env=r_environment(project))
    except FileNotFoundError:
        raise ModelRunError("Rscript not found. Add R to PATH or set OPHTHASTAT_RSCRIPT.") from None
    if done.returncode:
        raise ModelRunError(f"R step {step!r} failed")


def development(project: Project, space: Namespace, table: str) -> pd.DataFrame:
    """One development table of this namespace, refused if anyone in it is not a development patient."""
    frame = pd.read_parquet(project.root / space.development / f"{table}.parquet")
    split = pd.read_parquet(project.root / space.private / "uwhvf_split.parquet")
    if not frame.patient_id.str.startswith(space.prefix).all():
        raise SplitError(f"{table} holds patients of another namespace")
    if (partition_of(split, frame.patient_id) != DEVELOPMENT).any():
        raise SplitError(f"{table} holds protected patients")
    return frame


def training(project: Project, space: Namespace) -> dict[str, pd.DataFrame]:
    """Every exam for M3 and M4, and one row per eye with predictors and later slope for H3."""
    exams = development(project, space, "rate_exams").rename(columns={"mtd_db": "y"})[EXAMS]
    names = ("risk_landmarks", "risk_predictors", "risk_outcomes")
    settings = risk_inputs.risk_settings(project)
    eyes = risk_inputs.eye_table({n: development(project, space, n) for n in names}, settings, project.study)
    return {"exams": exams, "risk_eyes": eyes[RISK]}


def describe(data: dict[str, pd.DataFrame]) -> dict:
    """Sizes and checksums of the training patients and their data."""
    out = {}
    for cohort, name, columns in (("forecasting", "exams", EXAMS), ("risk", "risk_eyes", RISK)):
        d = data[name]
        out[cohort] = {
            "patients": int(d.patient_id.nunique()),
            "eyes": int(d.eye_id.nunique()),
            "rows": len(d),
            "membership_sha256": list_digest(set(d.patient_id)),
            "data_sha256": frame_digest(d, columns),
        }
    return out


def mean_slope(eyes: pd.DataFrame) -> float:
    """The comparator of H3: the average of the patients' mean slopes."""
    return float(eyes.groupby("patient_id").y.mean().mean())


def prepare(project: Project, space: Namespace, sampling=()) -> dict:
    """Fit everything once and describe the result. ``sampling`` is for rehearsals only."""
    if sampling and space.name == "real":
        raise ModelRunError("the sampling rule of the real models is frozen")
    data, out = training(project, space), folder(project)
    if space.name == "real":
        check_sizes(project, data)
    if out.exists():
        shutil.rmtree(out)
    (out / "models").mkdir(parents=True)
    for name, frame in data.items():
        write_table(frame, out / "inputs" / f"{name}.parquet")
    run_r(project, "prepare", out, *sampling)
    comparator = {"mean_slope_db_per_year": mean_slope(data["risk_eyes"])}
    (out / "models" / "comparator.json").write_text(json.dumps(comparator) + "\n", encoding="utf-8")
    status = pd.read_parquet(out / "status.parquet")
    versions = pd.read_parquet(out / "versions.parquet")
    record = {
        "files": {p.name: binary_digest(p) for p in sorted((out / "models").iterdir())},
        "training": describe(data),
        "status": {
            row["model"]: {k: v for k, v in row.items() if k != "model" and not pd.isna(v) and v != ""}
            for row in json.loads(status.to_json(orient="records"))
            if row["model"]
        },
        "software": dict(zip(versions["item"], versions["value"], strict=True)),
        "seeds": seeds(project),
    }
    (out / "models.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


def seeds(project: Project) -> dict:
    import yaml

    text = (project.root / "config" / "bayesian_models.yaml").read_text(encoding="utf-8")
    fit = yaml.safe_load(text)["seeds"]["fit"]
    return {"M3_stan": fit + 1, "M4_stan": fit + 2, "after_a_failed_attempt": "plus 1"}


def check_sizes(project: Project, data: dict) -> None:
    from .protected_gate import FROZEN_MANIFEST, read_yaml

    risk = read_yaml(project, FROZEN_MANIFEST)["cohorts"]["risk"]
    counts = pd.read_csv(project.production_results / "partition_counts.csv").set_index(
        ["cohort", "partition"]
    )
    found = describe(data)
    wanted = {
        "forecasting": tuple(counts.loc[("rate", DEVELOPMENT), ["patients", "eyes"]]),
        "risk": (risk["training_patients"], risk["training_eyes"]),
    }
    for cohort, size in wanted.items():
        if (found[cohort]["patients"], found[cohort]["eyes"]) != tuple(map(int, size)):
            raise ModelRunError(f"the {cohort} training cohort does not have the frozen size {size}")


def usable(record: dict, hypothesis: str) -> list[str]:
    """Models of this hypothesis that may not be interpreted."""
    return [m for m in NEEDED[hypothesis] if record["status"].get(m, {}).get("usable") is not True]


def problems(project: Project, space: Namespace, recorded: dict) -> str | None:
    """Why the stored models may not be used, or None."""
    out, files = folder(project) / "models", recorded.get("files") or {}
    if not files:
        return "the execution manifest records no development models"
    for name, digest in files.items():
        if not (out / name).is_file():
            return f"model file {name} is not available"
        if binary_digest(out / name) != digest:
            return f"model file {name} does not match its checksum"
    extra = {p.name for p in out.iterdir()} - set(files)
    if extra:
        return f"unrecorded model files: {', '.join(sorted(extra))}"
    for models in NEEDED.values():
        for m in models:
            state = (recorded.get("status") or {}).get(m)
            if state is None:
                return f"the convergence of {m} is not recorded"
            if state.get("usable") is not (f"{m}.rds" in files):
                return f"the stored files disagree with the recorded convergence of {m}"
    if describe(training(project, space)) != recorded.get("training"):
        return "the development data are not those the models were fitted to"
