"""Phase 5 inputs: baseline predictors, later slopes and folds, with checks against leakage.

One row per eye. ``age``, ``mtd`` and ``psd`` are the predictors in fixed units; ``y`` is the
least-squares slope of the exams after the landmark (dB/year).
"""

import copy

import numpy as np
import pandas as pd
import yaml

from .access import load
from .cohorts import clean_exams, risk_cohort
from .config import Project
from .linkage import duplicate_records
from .reliability import lines

KEY = ["patient_id", "eye_id"]
SHORT = ["age", "mtd", "psd"]
PREDICTOR_COLUMNS = {*KEY, "landmark_t", "predictor", "value", "measured_at_t"}
OUTCOME_COLUMNS = {*KEY, "visit", "t", "mtd_db"}


class RiskInputError(ValueError):
    """An input breaks a rule that keeps the future out of the predictors."""


def risk_settings(project: Project) -> dict:
    return yaml.safe_load((project.root / "config" / "risk_models.yaml").read_text(encoding="utf-8"))


def baseline_table(predictors: pd.DataFrame, landmarks: pd.DataFrame, settings: dict) -> pd.DataFrame:
    """One row per eye. Refuses unknown predictors, missing values and later measurements."""
    allowed = settings["predictors"]
    if extra := set(predictors.columns) - PREDICTOR_COLUMNS:
        raise RiskInputError(f"unexpected columns with the predictors: {sorted(extra)}")
    if unknown := set(predictors.predictor) - set(allowed):
        raise RiskInputError(f"not a permitted baseline predictor: {sorted(unknown)}")
    if predictors.duplicated(["eye_id", "predictor"]).any():
        raise RiskInputError("an eye has two values of one predictor")
    if set(predictors.eye_id) != set(landmarks.eye_id):
        raise RiskInputError("predictors and landmarks cover different eyes")
    landmark = predictors.eye_id.map(landmarks.set_index("eye_id").landmark_t)
    if predictors.measured_at_t.isna().any() or (predictors.measured_at_t > landmark + 1e-9).any():
        raise RiskInputError("a predictor was measured after the landmark, or has no time")
    wide = predictors.pivot(index=KEY, columns="predictor", values="value")
    if wide.reindex(columns=list(allowed)).isna().any().any():
        raise RiskInputError("a baseline predictor is missing; none is imputed")
    out = wide.reset_index()
    for name, rule in allowed.items():
        out[rule["short"]] = (out[name] - rule["centre"]) / rule["unit"]
    out.columns.name = None
    return out.merge(landmarks[["eye_id", "landmark_t"]], on="eye_id", validate="one_to_one")


def later_slopes(outcomes: pd.DataFrame, landmarks: pd.DataFrame, rule: dict) -> pd.DataFrame:
    """Least-squares slope of each eye over the exams after its landmark, and how precise it is."""
    if extra := set(outcomes.columns) - OUTCOME_COLUMNS:
        raise RiskInputError(
            f"unexpected columns with the outcome exams (no precomputed slope is accepted): {sorted(extra)}"
        )
    if set(outcomes.eye_id) != set(landmarks.eye_id):
        raise RiskInputError("outcome exams and landmarks cover different eyes")
    if (outcomes.t <= outcomes.eye_id.map(landmarks.set_index("eye_id").landmark_t) + 1e-9).any():
        raise RiskInputError("an outcome exam is not later than the landmark")
    if outcomes.mtd_db.isna().any() or outcomes.duplicated(["eye_id", "t"]).any():
        raise RiskInputError("outcome exams are missing or repeated")
    d = outcomes.rename(columns={"mtd_db": "y"})
    s = lines(d)
    short = (s.exams < rule["minimum_later_fields"]) | (s.years < rule["minimum_later_years"] - 1e-9)
    if short.any():
        raise RiskInputError(f"{int(short.sum())} eyes have too few later exams or too short a follow-up")
    means = d.groupby("eye_id")[["t", "y"]].mean()
    at = s.set_index("eye_id")
    fitted = d.eye_id.map(means.y) + d.eye_id.map(at.slope) * (d.t - d.eye_id.map(means.t))
    rss = ((d.y - fitted) ** 2).groupby(d.eye_id).sum()
    s["own_residual_sd"] = np.sqrt(s.eye_id.map(rss) / (s.exams - 2))
    return s.rename(columns={"slope": "y", "exams": "later_exams", "years": "later_years"})


def eye_table(tables: dict, settings: dict, study: dict) -> pd.DataFrame:
    base = baseline_table(tables["risk_predictors"], tables["risk_landmarks"], settings)
    slopes = later_slopes(tables["risk_outcomes"], tables["risk_landmarks"], study["risk"])
    out = base.merge(slopes, on=KEY, validate="one_to_one")
    if len(out) != len(base):
        raise RiskInputError("patient and eye numbers disagree between predictors and outcomes")
    out["fast"] = out.y < settings["outcome"]["fast_db_per_year"]
    return out.sort_values("eye_id").reset_index(drop=True)


def frozen_tables(project: Project, settings: dict, outcomes: bool = True) -> dict:
    """The cohort fixed in Phase 1, development patients only."""
    names = ["risk_landmarks", "risk_predictors"] + (["risk_outcomes"] if outcomes else [])
    tables = {n: load(project, "uwhvf", n) for n in names}
    found = {
        "patients": tables["risk_landmarks"].patient_id.nunique(),
        "eyes": len(tables["risk_landmarks"]),
    }
    if found != settings["expected"]:
        raise RiskInputError(f"the risk cohort has {found}, not {settings['expected']}")
    return tables


def sensitivity_cohorts(project: Project, settings: dict) -> dict[str, pd.DataFrame]:
    """The same rules with one of them changed (SAP check R5), and linked patients removed."""
    visits = load(project, "uwhvf", "visits")
    links = pd.read_parquet(project.private / "uwhvf_links.parquet")
    duplicates = duplicate_records(visits, dict(zip(links.patient_id, links.person_id, strict=True)))
    rule, main = settings["sensitivity"], project.study

    def changed(section, key, value):
        study = copy.deepcopy(main)
        study[section][key] = value
        return study

    first = visits.sort_values(["eye_id", "years", "visit"]).groupby("eye_id").cumcount() == 0
    kept = visits.sort_values(["eye_id", "years", "visit"])[~first]
    cases = {
        "baseline_cutoff": (
            visits,
            changed("baseline", "maximum_mean_mtd_db", rule["baseline_cutoff_db"]),
            duplicates,
        ),
        "high_exams_kept": (
            visits,
            changed("exams", "maximum_mtd_db", rule["plausible_mtd_db"]),
            duplicates,
        ),
        "first_exam_dropped": (kept, main, duplicates),
        "linked_removed": (visits, main, set(links.patient_id)),
    }
    return {
        name: eye_table(risk_cohort(v, study, d)[1], settings, main) for name, (v, study, d) in cases.items()
    }


def candidates(project: Project, settings: dict) -> pd.DataFrame:
    """Every development eye that meets the baseline rule, with or without enough follow-up."""
    visits, n = load(project, "uwhvf", "visits"), project.study["baseline"]["fields"]
    links = pd.read_parquet(project.private / "uwhvf_links.parquet")
    duplicates = duplicate_records(visits, dict(zip(links.patient_id, links.person_id, strict=True)))
    exams = clean_exams(visits, project.study, "candidates", duplicates).current
    first = exams[exams.position <= n].groupby(KEY)
    out = first.agg(
        baseline_age_years=("age_years", "first"),
        baseline_mtd_db=("mtd_db", "mean"),
        baseline_psd_db=("psd_db", lambda x: x.mean(skipna=False)),
    ).reset_index()
    for name, rule in settings["predictors"].items():
        out[rule["short"]] = (out[name] - rule["centre"]) / rule["unit"]
    return out


def swap_outcomes(table: pd.DataFrame, rng, columns=("y", "fast", "sxx")) -> pd.DataFrame:
    """Give every patient the outcomes of another with as many eyes. The eyes of a pair stay together."""
    d = table.sort_values(["patient_id", "eye_id"]).reset_index(drop=True)
    size = d.groupby("patient_id").eye_id.transform("size").to_numpy()
    out = d.copy()
    for n in np.unique(size):
        rows = np.flatnonzero(size == n).reshape(-1, n)
        source = rng.permuted(rows[rng.permutation(len(rows))], axis=1)
        for c in columns:
            if c in d:
                out.loc[rows.ravel(), c] = d[c].to_numpy()[source.ravel()]
    return out


def study_eye(rows: pd.DataFrame, rule: str) -> pd.DataFrame:
    """One eye per patient, chosen without any outcome. Ties take the right eye."""
    column = {"faster_predicted": "mean", "worse_baseline_mtd": "baseline_mtd_db"}[rule]
    d = rows.assign(_left=rows.eye_id.str.endswith(":L"))
    return d.sort_values(["patient_id", column, "_left"]).groupby("patient_id").head(1).drop(columns="_left")
