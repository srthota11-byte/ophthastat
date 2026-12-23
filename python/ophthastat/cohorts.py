"""Deterministic cohorts with a flow table for every step (SAP section 3)."""

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

EPS = 1e-9  # recorded years are decimal text, so boundaries need a rounding allowance
KEY = ["patient_id", "eye_id"]


@dataclass
class Flow:
    """Counts after each rule, and a private record of what each rule removed."""

    cohort: str
    current: pd.DataFrame
    rows: list = field(default_factory=list)
    log: list = field(default_factory=list)

    def __post_init__(self):
        self._add("All recorded exams", self.current.iloc[:0])

    def _add(self, step, removed):
        c = self.current
        self.rows.append(
            {
                "cohort": self.cohort,
                "step": len(self.rows),
                "rule": step,
                "patients": c.patient_id.nunique(),
                "eyes": c.eye_id.nunique(),
                "exams": len(c),
                "patients_removed": removed.patient_id.nunique()
                - len(set(removed.patient_id) & set(c.patient_id)),
                "eyes_removed": removed.eye_id.nunique() - len(set(removed.eye_id) & set(c.eye_id)),
                "exams_removed": len(removed),
            }
        )

    def keep(self, step: str, mask) -> None:
        mask = pd.Series(np.asarray(mask, dtype=bool), index=self.current.index)
        removed = self.current[~mask]
        self.current = self.current[mask]
        self._add(step, removed)
        if len(removed):
            self.log.append(removed[[*KEY, "visit"]].assign(cohort=self.cohort, rule=step))

    def keep_eyes(self, step: str, eyes) -> None:
        self.keep(step, self.current.eye_id.isin(set(eyes)))

    def table(self) -> pd.DataFrame:
        return pd.DataFrame(self.rows)

    def exclusions(self) -> pd.DataFrame:
        columns = [*KEY, "visit", "cohort", "rule"]
        return pd.concat(self.log, ignore_index=True) if self.log else pd.DataFrame(columns=columns)


def _renumber(exams):
    """Order, position and time counted from the first retained field of each eye."""
    exams = exams.sort_values(["eye_id", "years", "visit"]).copy()
    grouped = exams.groupby("eye_id", sort=False)
    exams["position"] = grouped.cumcount() + 1
    exams["t"] = exams.years - grouped.years.transform("first")
    return exams


def clean_exams(visits: pd.DataFrame, study: dict, cohort: str, duplicates=frozenset()) -> Flow:
    """Rules shared by all UWHVF cohorts, ending with the baseline damage rule."""
    exams, baseline = study["exams"], study["baseline"]
    flow = Flow(cohort, visits.sort_values(["eye_id", "years", "visit"]).reset_index(drop=True))
    flow.keep(
        "One record number per person (the one with most exams)", ~flow.current.patient_id.isin(duplicates)
    )
    first_age = flow.current.groupby("patient_id").age_years.transform("min")
    age = exams["minimum_age_years"]
    flow.keep(f"Patient aged {age} or over at first recorded exam", first_age >= age - EPS)
    limit = exams["maximum_mtd_db"]
    flow.keep(
        f"Exam MTD not above +{limit:g} dB (exam removed, eye kept)", flow.current.mtd_db <= limit + EPS
    )
    gap = flow.current.groupby("eye_id").years.diff()
    flow.keep("Not a same-day repeat (lowest exam number kept)", ~(gap < exams["same_day_tolerance_years"]))
    flow.current = _renumber(flow.current)
    n = baseline["fields"]
    size = flow.current.groupby("eye_id").eye_id.transform("size")
    flow.keep(f"Eye has {n} or more retained fields", size >= n)
    first = flow.current[flow.current.position <= n].groupby("eye_id").mtd_db.mean()
    cut = baseline["maximum_mean_mtd_db"]
    flow.keep_eyes(f"Mean MTD of first {n} fields at or below {cut:g} dB", first[first <= cut + EPS].index)
    return flow


def rate_cohort(visits, study, duplicates=frozenset()):
    rule, flow = study["rate"], clean_exams(visits, study, "rate", duplicates)
    per_eye = flow.current.groupby("eye_id").t.agg(["size", "max"])
    flow.keep_eyes(
        f"{rule['minimum_fields']} or more fields", per_eye[per_eye["size"] >= rule["minimum_fields"]].index
    )
    flow.keep_eyes(
        f"Follow-up of {rule['minimum_years']:g} year or more",
        per_eye[per_eye["max"] >= rule["minimum_years"] - EPS].index,
    )
    exams = flow.current
    eyes = exams.groupby(KEY, as_index=False).agg(fields=("visit", "size"), years=("t", "max"))
    return flow, {"rate_eyes": eyes, "rate_exams": exams}


def forecast_cohort(visits, study, duplicates=frozenset()):
    """One landmark per eye: the earliest field that completes enough history.

    The target is the first field inside the window. Later landmarks are ignored,
    so an eye contributes one forecast.
    """
    rule, flow = study["forecast"], clean_exams(visits, study, "forecast", duplicates)
    n, span, (low, high) = (
        rule["minimum_history_fields"],
        rule["minimum_history_years"],
        rule["target_window_years"],
    )
    c = flow.current
    enough = c[(c.position >= n) & (c.t >= span - EPS)]
    landmarks = (
        enough.groupby("eye_id", as_index=False)
        .first()
        .rename(columns={"position": "history_fields", "t": "landmark_t", "visit": "landmark_visit"})
    )
    landmarks = landmarks[[*KEY, "landmark_visit", "history_fields", "landmark_t"]]
    flow.keep_eyes(f"Landmark exists: {n} or more fields spanning {span:g} year or more", landmarks.eye_id)
    c = flow.current.merge(landmarks[["eye_id", "landmark_t"]], on="eye_id")
    ahead = c.t - c.landmark_t
    window = c[(ahead >= low - EPS) & (ahead <= high + EPS)]
    target = window.groupby("eye_id", as_index=False).first()
    flow.keep_eyes(f"A field {low:g} to {high:g} years after the landmark", target.eye_id)
    landmarks = landmarks[landmarks.eye_id.isin(target.eye_id)].reset_index(drop=True)
    # The date of the target exam is an input to the forecast. Its value is not.
    landmarks["target_t"] = landmarks.eye_id.map(target.set_index("eye_id").t)
    c = c[c.eye_id.isin(target.eye_id)]
    history = c[c.t <= c.landmark_t + EPS].drop(columns="landmark_t").reset_index(drop=True)
    targets = target[[*KEY, "visit", "t", "mtd_db"]].rename(columns={"mtd_db": "target_mtd_db"})
    used = pd.concat([history[["eye_id", "visit"]], targets[["eye_id", "visit"]]])
    used = pd.MultiIndex.from_frame(used)
    flow.keep(
        "Exam is history or target (others unused)",
        pd.MultiIndex.from_frame(flow.current[["eye_id", "visit"]]).isin(used),
    )
    return flow, {"forecast_landmarks": landmarks, "forecast_history": history, "forecast_targets": targets}


def risk_cohort(visits, study, duplicates=frozenset()):
    """Predictors from the first fields; outcome fields strictly later."""
    rule, n = study["risk"], study["baseline"]["fields"]
    flow = clean_exams(visits, study, "risk", duplicates)
    later = flow.current[flow.current.position > n].groupby("eye_id").t.agg(["size", "min", "max"])
    keep = later[later["size"] >= rule["minimum_later_fields"]]
    flow.keep_eyes(f"{rule['minimum_later_fields']} or more fields after the {n} baseline fields", keep.index)
    keep = keep[keep["max"] - keep["min"] >= rule["minimum_later_years"] - EPS]
    flow.keep_eyes(f"Those later fields span {rule['minimum_later_years']:g} years or more", keep.index)
    c = flow.current
    first, after = c[c.position <= n], c[c.position > n]
    grouped = first.groupby(KEY)
    wide = grouped.agg(
        baseline_age_years=("age_years", "first"),
        baseline_mtd_db=("mtd_db", "mean"),
        baseline_psd_db=("psd_db", "mean"),
        landmark_t=("t", "max"),
    ).reset_index()
    # Each predictor carries the time of the last measurement it uses.
    predictors = wide.melt([*KEY, "landmark_t"], var_name="predictor", value_name="value")
    predictors["measured_at_t"] = np.where(
        predictors.predictor == "baseline_age_years", 0.0, predictors.landmark_t
    )
    landmarks = wide[[*KEY, "landmark_t"]]
    outcomes = after[[*KEY, "visit", "t", "mtd_db"]].reset_index(drop=True)
    return flow, {"risk_landmarks": landmarks, "risk_predictors": predictors, "risk_outcomes": outcomes}


UWHVF_COHORTS = {"rate": rate_cohort, "forecast": forecast_cohort, "risk": risk_cohort}


def grape_cohort(visits, baseline, study):
    """Eyes for the baseline RNFL association (E1). GRAPE has no hold-out."""
    rule = study["grape"]
    flow = Flow("grape_association", visits.sort_values(["eye_id", "years"]).reset_index(drop=True))
    eyes = baseline.set_index("eye_id")
    flow.keep_eyes("Open-angle glaucoma", eyes.index[eyes.category.isin(rule["categories"])])
    flow.keep_eyes("Baseline mean RNFL recorded", eyes.index[eyes.rnfl_mean_um.notna()])
    main = flow.current.groupby(KEY, as_index=False).agg(visits=("visit", "size"), years=("years", "max"))
    main["above_rnfl_floor"] = main.eye_id.map(eyes.rnfl_mean_um) > rule["rnfl_floor_um"]
    flow.keep_eyes(
        f"Sensitivity cohort: mean RNFL above {rule['rnfl_floor_um']} um", main.eye_id[main.above_rnfl_floor]
    )
    return flow, main
