"""Canonical tables and the rules every table must satisfy.

Three kinds of "no value" are kept apart:

* ``missing``        the dataset collects this variable, but not for this record;
* ``not_collected``  the dataset never has it, so no method may impute it;
* ``left_censored``  a sensitivity too low to measure (pointwise table only).
"""

import numpy as np
import pandas as pd


class SchemaError(ValueError):
    """Data do not satisfy the canonical schema."""


class IncompatibleMeasurementError(ValueError):
    """Measurements from different datasets, devices or metrics would be mixed."""


VISIT_COLUMNS = {
    "dataset": "str",
    "is_synthetic": "bool",
    "variant": "str",
    "patient_id": "str",
    "eye_id": "str",
    "laterality": "str",
    "visit": "int64",
    "years": "float64",
    "age_years": "float64",
    "sex": "str",
    "perimeter": "str",
    "pattern": "str",
    "strategy": "str",
    "mtd_db": "float64",
    "md_db": "float64",
    "ms_db": "float64",
    "psd_db": "float64",
    "iop_mmhg": "float64",
}
POINT_COLUMNS = {
    "eye_id": "str",
    "variant": "str",
    "visit": "int64",
    "location": "int64",
    "sensitivity_db": "float64",
    "total_deviation_db": "float64",
    "status": "str",
}
# Structure is never a visit column: it has its own table with its own time.
BASELINE_COLUMNS = {
    "eye_id": "str",
    "measured_at_years": "float64",
    "category": "str",
    "cct_um": "float64",
    "rnfl_mean_um": "float64",
    "rnfl_superior_um": "float64",
    "rnfl_nasal_um": "float64",
    "rnfl_inferior_um": "float64",
    "rnfl_temporal_um": "float64",
}
SYNTHETIC_STRUCTURE_COLUMNS = {
    "eye_id": "str",
    "variant": "str",
    "visit": "int64",
    "years": "float64",
    "sector": "str",
    "rnfl_um": "float64",
    "is_synthetic": "bool",
}
VISIT_KEY = ["eye_id", "variant", "visit"]
METRICS = ("mtd_db", "md_db", "ms_db")
POINT_STATUS = {"observed", "left_censored", "blind_spot", "missing"}

# Variables each dataset collects. Anything else is structurally unavailable.
COLLECTED = {
    "uwhvf": {"age_years", "sex", "mtd_db", "ms_db", "psd_db"},
    "grape": {
        "age_years",
        "sex",
        "ms_db",
        "iop_mmhg",
        "category",
        "cct_um",
        "rnfl_mean_um",
        "rnfl_superior_um",
        "rnfl_nasal_um",
        "rnfl_inferior_um",
        "rnfl_temporal_um",
    },
    "lei_sfd": {"sex", "mtd_db", "ms_db"},
}
RANGES = {
    "years": (0, 60),
    "age_years": (0, 110),
    "mtd_db": (-40, 25),
    "md_db": (-40, 25),
    "ms_db": (-1, 50),
    "psd_db": (0, 25),
    "iop_mmhg": (1, 80),
    "cct_um": (350, 750),
    "rnfl_mean_um": (20, 200),
    "rnfl_superior_um": (10, 300),
    "rnfl_nasal_um": (10, 300),
    "rnfl_inferior_um": (10, 300),
    "rnfl_temporal_um": (10, 300),
    "rnfl_um": (0, 400),
    "sensitivity_db": (-1, 50),
    "total_deviation_db": (-50, 40),
}


def value_status(frame: pd.DataFrame, dataset: str, column: str) -> pd.Series:
    """observed, missing or not_collected for one clinical variable."""
    if column not in COLLECTED[dataset]:
        if column in frame and frame[column].notna().any():
            raise SchemaError(f"{dataset}: {column} is declared not collected but holds values")
        return pd.Series("not_collected", index=frame.index)
    return pd.Series(np.where(frame[column].notna(), "observed", "missing"), index=frame.index)


def _check(frame, columns, key, name):
    if list(frame.columns) != list(columns):
        raise SchemaError(f"{name}: columns are {list(frame.columns)}, expected {list(columns)}")
    for column, kind in columns.items():
        actual = frame[column].dtype
        ok = pd.api.types.is_string_dtype(actual) if kind == "str" else actual == np.dtype(kind)
        if not ok:
            raise SchemaError(f"{name}: {column} has type {actual}, expected {kind}")
    if frame[key].isna().any().any():
        raise SchemaError(f"{name}: the key {key} has empty values")
    if frame.duplicated(key).any():
        raise SchemaError(f"{name}: {int(frame.duplicated(key).sum())} rows repeat the key {key}")
    for column in frame.columns.intersection(list(RANGES)):
        low, high = RANGES[column]
        bad = ~(frame[column].isna() | frame[column].between(low, high))
        if bad.any():
            raise SchemaError(f"{name}: {int(bad.sum())} values of {column} fall outside {low} to {high}")


def validate_visits(visits: pd.DataFrame, dataset: str) -> pd.DataFrame:
    """Return the table unchanged, or raise. Nothing is repaired or dropped here."""
    _check(visits, VISIT_COLUMNS, VISIT_KEY, f"{dataset} visits")
    if (visits.dataset != dataset).any():
        raise SchemaError(f"{dataset} visits: rows from another dataset")
    if visits.is_synthetic.nunique() != 1 or bool(visits.is_synthetic.iloc[0]) != (dataset == "lei_sfd"):
        raise SchemaError(f"{dataset} visits: is_synthetic is wrong or mixed")
    if not visits.patient_id.str.fullmatch(f"{dataset}:[0-9]+").all():
        raise SchemaError(f"{dataset} visits: patient_id must carry the dataset prefix")
    if not visits.laterality.isin(["R", "L"]).all():
        raise SchemaError(f"{dataset} visits: laterality must be R or L")
    if (visits.eye_id != visits.patient_id + ":" + visits.laterality).any():
        raise SchemaError(f"{dataset} visits: eye_id does not match its patient and laterality")
    ordered = visits.sort_values(VISIT_KEY)
    steps = ordered.groupby(["eye_id", "variant"], sort=False).years.diff()
    if (steps < 0).any():
        raise SchemaError(f"{dataset} visits: time runs backwards in {int((steps < 0).sum())} places")
    first = ordered.groupby(["eye_id", "variant"], sort=False).years.first()
    if (first.abs() > 1e-9).any():
        raise SchemaError(f"{dataset} visits: the first visit of an eye must be at year 0")
    if (visits.groupby("patient_id").sex.nunique() > 1).any():
        raise SchemaError(f"{dataset} visits: a patient has two recorded sexes")
    if visits[["perimeter", "pattern"]].drop_duplicates().shape[0] != 1:
        raise SchemaError(f"{dataset} visits: more than one device or pattern")
    for column in ("mtd_db", "md_db", "ms_db", "psd_db", "iop_mmhg"):
        value_status(visits, dataset, column)
    return visits


def validate_points(points: pd.DataFrame, visits: pd.DataFrame, blind_spots: set, locations: int):
    name = f"{visits.dataset.iloc[0]} points"
    _check(points, POINT_COLUMNS, [*VISIT_KEY, "location"], name)
    if not set(points.status.unique()) <= POINT_STATUS:
        raise SchemaError(f"{name}: unknown status")
    if (points.location.isin(blind_spots) != (points.status == "blind_spot")).any():
        raise SchemaError(f"{name}: blind-spot locations and their status disagree")
    if (
        points.loc[points.status == "blind_spot", ["sensitivity_db", "total_deviation_db"]]
        .notna()
        .any()
        .any()
    ):
        raise SchemaError(f"{name}: blind-spot locations must hold no measurement")
    if (points.loc[points.status == "left_censored", "sensitivity_db"] != 0).any():
        raise SchemaError(f"{name}: censored values must be stored at the 0 dB limit")
    if (points.sensitivity_db.isna() != points.status.isin(["missing", "blind_spot"])).any():
        raise SchemaError(f"{name}: status disagrees with the stored value")
    if len(points) != len(visits) * locations:
        raise SchemaError(f"{name}: expected {locations} locations for each of {len(visits)} exams")
    known = pd.MultiIndex.from_frame(visits[VISIT_KEY])
    if not pd.MultiIndex.from_frame(points[VISIT_KEY].drop_duplicates()).isin(known).all():
        raise SchemaError(f"{name}: points without an exam")
    return points


def validate_baseline(baseline: pd.DataFrame, visits: pd.DataFrame) -> pd.DataFrame:
    _check(baseline, BASELINE_COLUMNS, ["eye_id"], "baseline structure")
    if (baseline.measured_at_years != 0).any():
        raise SchemaError("baseline structure: every measurement must be at year 0")
    if set(baseline.eye_id) != set(visits.eye_id):
        raise SchemaError("baseline structure: eyes differ from the visit table")
    return baseline


def attach_baseline(visits: pd.DataFrame, baseline: pd.DataFrame) -> pd.DataFrame:
    """Join baseline structure to visits without turning it into repeated OCT.

    The joined columns are renamed ``baseline_*`` and travel with
    ``baseline_measured_at_years``, which is 0 on every row.
    """
    _check(baseline, BASELINE_COLUMNS, ["eye_id"], "baseline structure")
    renamed = baseline.rename(columns={c: f"baseline_{c}" for c in baseline if c != "eye_id"})
    return visits.merge(renamed, on="eye_id", how="left", validate="many_to_one")


def combine_visits(*tables: pd.DataFrame) -> pd.DataFrame:
    """Stack visit tables only when they measure the same thing on the same device."""
    signature = {
        tuple(row)
        for t in tables
        for row in t[["dataset", "perimeter", "pattern", "is_synthetic"]].drop_duplicates().to_numpy()
    }
    if len(signature) != 1:
        raise IncompatibleMeasurementError(f"refusing to pool {sorted(map(str, signature))}")
    return pd.concat(tables, ignore_index=True)


def outcome(visits: pd.DataFrame, metric: str) -> pd.Series:
    """The named metric, refused when the dataset does not measure it."""
    if metric not in METRICS:
        raise IncompatibleMeasurementError(f"{metric} is not one of {METRICS}")
    datasets = visits.dataset.unique()
    if len(datasets) != 1:
        raise IncompatibleMeasurementError(f"one dataset at a time, not {sorted(datasets)}")
    if metric not in COLLECTED[datasets[0]]:
        raise IncompatibleMeasurementError(f"{datasets[0]} does not measure {metric}")
    return visits[metric]
