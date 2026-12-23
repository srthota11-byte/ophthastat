"""Cohorts and model inputs for E1 and E2. GRAPE only; mean sensitivity is the only outcome."""

import numpy as np
import pandas as pd
import yaml

from .access import load
from .config import Project

COVARIATES = {"rnfl": "rnfl_um", "cct": "cct_um", "age": "age_years", "iop": "iop_mmhg"}


class CohortError(RuntimeError):
    """The cohort is not the one that was specified."""


def biomarker_settings(project: Project) -> dict:
    path = project.root / "config" / "biomarker_models.yaml"
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def eye_table(visits, baseline) -> pd.DataFrame:
    """One row per eye with values measured at the first visit only."""
    if (baseline.measured_at_years != 0).any() or baseline.eye_id.duplicated().any():
        raise CohortError("structure must be one baseline measurement per eye")
    first = visits[visits.visit == 1]
    if first.eye_id.duplicated().any() or (first.years != 0).any() or set(first.eye_id) != set(visits.eye_id):
        raise CohortError("every eye needs exactly one first visit at time 0")
    eyes = first[["patient_id", "eye_id", "age_years", "iop_mmhg", "ms_db"]].rename(
        columns={"ms_db": "baseline_ms_db"}
    )
    structure = baseline[["eye_id", "category", "rnfl_mean_um", "cct_um"]]
    return eyes.merge(structure, on="eye_id", validate="one_to_one").rename(
        columns={"rnfl_mean_um": "rnfl_um"}
    )


def model_rows(visits, eyes, settings, outcome="ms_db") -> pd.DataFrame:
    """Exams with centred, scaled baseline covariates. Centres come from the eyes given here."""
    if outcome not in ("ms_db", "ms_low_db"):
        raise CohortError(f"{outcome} is not a GRAPE mean sensitivity")
    e = eyes[["patient_id", "eye_id"]].copy()
    for short, column in COVARIATES.items():
        e[short] = (eyes[column] - eyes[column].mean()) / settings["units"][column]
    d = visits.loc[visits.eye_id.isin(e.eye_id), ["eye_id", "visit", "years", outcome]]
    d = d.rename(columns={"years": "t", outcome: "y"}).merge(e, on="eye_id", validate="many_to_one")
    return d.sort_values(["patient_id", "eye_id", "t"], ignore_index=True)


def check_size(name, rows, expected) -> None:
    found = {"patients": rows.patient_id.nunique(), "eyes": rows.eye_id.nunique(), "exams": len(rows)}
    wrong = {k: (found[k], v) for k, v in expected.items() if found[k] != v}
    if wrong:
        raise CohortError(f"cohort {name}: found and expected sizes differ: {wrong}")


def unseen_share(points) -> pd.DataFrame:
    """Share of locations recorded as "not seen", for each exam."""
    used = points[points.status.isin(["observed", "left_censored"])]
    share = used.assign(unseen=used.status.eq("left_censored")).groupby(["eye_id", "visit"]).unseen.mean()
    return share.rename("unseen_share").reset_index()


def low_assigned_mean(points, value) -> pd.DataFrame:
    """Mean sensitivity when "not seen" counts as ``value`` dB and not as 0 dB."""
    used = points[points.status.isin(["observed", "left_censored"])]
    y = np.where(used.status.eq("left_censored"), value, used.sensitivity_db)
    return used.assign(ms_low_db=y).groupby(["eye_id", "visit"], as_index=False).ms_low_db.mean()


def cohorts(project: Project, settings) -> dict:
    """Model rows of every cohort, checked against the sizes in the settings."""
    visits, baseline, points = (load(project, "grape", n) for n in ("visits", "baseline", "points"))
    low = low_assigned_mean(points, settings["censoring"]["assigned_db"])
    visits = visits.merge(low, on=["eye_id", "visit"], validate="one_to_one")
    eyes = eye_table(visits, baseline)
    wanted = set(load(project, "grape", "association_eyes").eye_id)
    main = eyes[eyes.eye_id.isin(wanted)]
    if (main.category != "OAG").any() or main.rnfl_um.isna().any():
        raise CohortError("the main cohort must be open-angle eyes with baseline RNFL")
    floor = project.study["grape"]["rnfl_floor_um"]
    unseen = unseen_share(points)
    unseen = unseen[unseen.visit == 1].set_index("eye_id").unseen_share
    clear = main[main.eye_id.map(unseen) <= settings["censoring"]["maximum_unseen_share"]]
    sets = {
        "main": main,
        "above_floor": main[main.rnfl_um > floor],
        "with_angle_closure": eyes[eyes.rnfl_um.notna()],
        "open_angle_all": eyes[eyes.category == "OAG"],
        "few_unseen": clear,
    }
    rows = {k: model_rows(visits, e, settings) for k, e in sets.items()}
    rows["unseen_as_low"] = model_rows(visits, main, settings, "ms_low_db")
    for name, expected in settings["expected"].items():
        check_size(name, rows[name], expected)
    return {
        "eyes": eyes.assign(in_main=eyes.eye_id.isin(wanted), unseen_share=eyes.eye_id.map(unseen)),
        "rows": rows,
    }
