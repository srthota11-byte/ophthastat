"""Inputs of the Phase 2 models: folds, tasks, permitted histories and, apart, the targets.

Only development data are read. Target values go to a separate file that the R
code never opens.
"""

import copy
import hashlib

import pandas as pd
import yaml

from .access import load
from .cohorts import EPS, clean_exams, forecast_cohort
from .config import Project
from .forecasting import ForecastTask
from .linkage import duplicate_records
from .pipeline import write_table

TASK_COLUMNS = ["task", "patient_id", "eye_id", "landmark_t", "target_t", "landmark_age", "history_fields"]
HISTORY_COLUMNS = ["task", "patient_id", "eye_id", "source_eye_id", "t", "y", "age_years", "same_eye"]


def model_settings(project: Project) -> dict:
    return yaml.safe_load((project.root / "config" / "models.yaml").read_text(encoding="utf-8"))


def folder(project: Project):
    return project.artifacts / "phase2"


def make_folds(patients, folds: int, repeats: int, seed: int) -> pd.DataFrame:
    """Patients ranked by hash and dealt into folds, so both eyes always travel together."""
    patients = sorted(set(patients))
    rows = []
    for repeat in range(1, repeats + 1):
        ranked = sorted(patients, key=lambda p: hashlib.sha256(f"{seed}:{repeat}:{p}".encode()).hexdigest())
        rows += [(repeat, p, rank % folds + 1) for rank, p in enumerate(ranked)]
    return pd.DataFrame(rows, columns=["repeat_id", "patient_id", "fold"])


def with_history(study: dict, fields: int) -> dict:
    changed = copy.deepcopy(study)
    changed["forecast"]["minimum_history_fields"] = fields
    return changed


def other_eye_exams(visits, study, duplicates, landmarks) -> pd.DataFrame:
    """Exams of the other eye dated on or before the landmark, if that eye already looked abnormal."""
    rule = study["baseline"]
    open_study = copy.deepcopy(study)
    open_study["baseline"]["maximum_mean_mtd_db"] = float("inf")
    exams = clean_exams(visits, open_study, "other eye", duplicates).current
    pairs = landmarks[["patient_id", "eye_id", "landmark_age"]].merge(
        exams[["patient_id", "eye_id", "t", "mtd_db", "age_years", "position"]].rename(
            columns={"eye_id": "source_eye_id"}
        ),
        on="patient_id",
    )
    pairs = pairs[(pairs.source_eye_id != pairs.eye_id) & (pairs.age_years <= pairs.landmark_age + EPS)]
    first = pairs[pairs.position <= rule["fields"]].groupby("eye_id").mtd_db.agg(["size", "mean"])
    known = first[(first["size"] == rule["fields"]) & (first["mean"] <= rule["maximum_mean_mtd_db"] + EPS)]
    return pairs[pairs.eye_id.isin(known.index)]


def build_task(name, visits, study, duplicates):
    _, tables = forecast_cohort(visits, study, duplicates)
    history, landmarks = tables["forecast_history"], tables["forecast_landmarks"]
    ForecastTask.build(history, landmarks)  # refuses anything after the landmark
    landmarks = landmarks.assign(landmark_age=landmarks.eye_id.map(history.groupby("eye_id").age_years.max()))
    own = history.assign(source_eye_id=history.eye_id, same_eye=True)
    other = other_eye_exams(visits, study, duplicates, landmarks).assign(same_eye=False)
    both = pd.concat([own, other], ignore_index=True).rename(columns={"mtd_db": "y"}).assign(task=name)
    targets = tables["forecast_targets"].rename(columns={"target_mtd_db": "y"}).assign(task=name)
    return landmarks.assign(task=name)[TASK_COLUMNS], both[HISTORY_COLUMNS], targets


def truncated(name, fields, tasks, histories, targets):
    """Same eyes, landmark and target, with only the last ``fields`` exams supplied."""
    own = histories[histories.same_eye].sort_values(["eye_id", "t"])
    kept = own[own.groupby("eye_id").cumcount(ascending=False) < fields]
    return (
        tasks.assign(task=name, history_fields=fields),
        kept.assign(task=name),
        targets.assign(task=name),
    )


def prepare(project: Project, out=None) -> None:
    settings, study = model_settings(project), project.study
    visits = load(project, "uwhvf", "visits")
    links = pd.read_parquet(project.private / "uwhvf_links.parquet")
    duplicates = duplicate_records(visits, dict(zip(links.patient_id, links.person_id, strict=True)))
    parts = {}
    for n in settings["tasks"]["minimum_history_fields"]:
        parts[f"min{n}"] = build_task(f"min{n}", visits, with_history(study, n), duplicates)
    longest = f"min{max(settings['tasks']['minimum_history_fields'])}"
    for n in settings["tasks"]["truncated_history_fields"]:
        name = f"{longest}_last{n}"
        parts[name] = truncated(name, n, *parts[longest])
    main = load(project, "uwhvf", "forecast_landmarks")
    if set(main.eye_id) != set(parts["min3"][0].eye_id):
        raise ValueError("the main task does not match the cohort fixed in Phase 1")
    exams = load(project, "uwhvf", "rate_exams").rename(columns={"mtd_db": "y"})
    rule = settings["cross_validation"]
    out = out or folder(project)
    tasks, histories, targets = (pd.concat(p, ignore_index=True) for p in zip(*parts.values(), strict=True))
    write_table(
        exams[["patient_id", "eye_id", "t", "position", "age_years", "y"]], out / "inputs/exams.parquet"
    )
    write_table(tasks, out / "inputs/tasks.parquet")
    write_table(histories, out / "inputs/histories.parquet")
    write_table(
        make_folds(exams.patient_id, rule["folds"], rule["repeats"], rule["seed"]),
        out / "inputs/folds.parquet",
    )
    write_table(links[["patient_id"]].astype("str"), out / "inputs/linked.parquet")
    write_table(targets[["task", "patient_id", "eye_id", "t", "y"]], out / "targets/targets.parquet")
    # Exams from the second onwards of eyes that already meet the baseline rule, for visit timing.
    timing = clean_exams(visits, study, "visit timing", duplicates).current
    write_table(
        timing[["patient_id", "eye_id", "t", "position", "age_years", "mtd_db"]], out / "timing.parquet"
    )
