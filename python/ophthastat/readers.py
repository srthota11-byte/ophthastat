"""Read verified raw files into canonical tables. Unexpected layouts raise."""

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import schema
from .acquire import verified_file
from .config import Project
from .schema import SchemaError

LEI_VARIANTS = (
    "true",
    "reliable",
    "reliable_gve",
    "unreliable",
    "unreliable_gve",
    "stable_reliable",
    "stable_reliable_gve",
    "stable_unreliable",
    "stable_unreliable_gve",
)
LEI_SECTORS = ("T", "TS", "NS", "N", "NI", "TI")
GRAPE_BLIND_SPOTS = (21, 32)
GRAPE_LABELS = ("plr2", "plr3", "md_progression")


@dataclass(frozen=True)
class Tables:
    visits: pd.DataFrame
    points: pd.DataFrame
    baseline: pd.DataFrame | None = None
    structure: pd.DataFrame | None = None
    extra: dict = field(default_factory=dict)


def _finish(frame, columns):
    out = frame.reindex(columns=list(columns))
    return out.astype({c: k for c, k in columns.items()}).reset_index(drop=True)


def _points(keys: pd.DataFrame, sensitivity, deviation, locations, blind_spots, censored) -> pd.DataFrame:
    """Wide arrays (exam x location) to the long table."""
    n, m = sensitivity.shape
    out = keys.loc[keys.index.repeat(m)].reset_index(drop=True)
    out["location"] = np.tile(np.asarray(locations), n)
    value, status = sensitivity.astype(float).ravel(), np.full(n * m, "observed", dtype=object)
    td = np.full(n * m, np.nan) if deviation is None else deviation.astype(float).ravel()
    status[np.isnan(value)] = "missing"
    low = censored.ravel()
    status[low], value[low] = "left_censored", 0.0
    blind = np.isin(out["location"], list(blind_spots))
    status[blind], value[blind], td[blind] = "blind_spot", np.nan, np.nan
    out["sensitivity_db"], out["total_deviation_db"], out["status"] = value, td, status
    return _finish(out, schema.POINT_COLUMNS)


def read_uwhvf(project: Project) -> Tables:
    grid = pd.read_csv(verified_file(project, "uwhvf", "CSV/Coord_242.csv"))
    blind = set(grid.loc[grid.Cluster == 0, "LocID"])
    if len(grid) != 54 or len(blind) != 2:
        raise SchemaError("uwhvf: the coordinate file is not a 24-2 grid with two blind-spot locations")
    raw = pd.read_csv(verified_file(project, "uwhvf", "CSV/VF_Data.csv"))
    sens, dev = [f"Sens_{i}" for i in range(1, 55)], [f"TD_{i}" for i in range(1, 55)]
    needed = [
        "PatID",
        "Gender",
        "Eye",
        "FieldN",
        "Age",
        "Time_from_Baseline",
        "MS",
        "MTD",
        "PSD",
        *sens,
        *dev,
    ]
    if absent := [c for c in needed if c not in raw]:
        raise SchemaError(f"uwhvf: columns missing from the raw file: {absent}")
    if not set(raw.Eye.dropna()) <= {"Right", "Left"} or raw.Eye.isna().any():
        raise SchemaError("uwhvf: unexpected laterality code")
    if not set(raw.Gender.dropna()) <= {"F", "M", "O"}:
        raise SchemaError("uwhvf: unexpected sex code")
    seen = [i for i in range(54) if i + 1 not in blind]
    if not np.allclose(raw[sens].to_numpy()[:, seen].mean(1), raw.MS, atol=1e-6):
        raise SchemaError("uwhvf: MS is not the mean of the 52 sensitivities")
    if not np.allclose(raw[dev].to_numpy(float)[:, seen].mean(1), raw.MTD, atol=1e-6):
        raise SchemaError("uwhvf: MTD is not the mean of the 52 total deviations")
    side = raw.Eye.str[0]
    patient = "uwhvf:" + raw.PatID.astype(str)
    visits = _finish(
        pd.DataFrame(
            {
                "dataset": "uwhvf",
                "is_synthetic": False,
                "variant": "measured",
                "patient_id": patient,
                "eye_id": patient + ":" + side,
                "laterality": side,
                "visit": raw.FieldN,
                "years": raw.Time_from_Baseline,
                "age_years": raw.Age,
                "sex": raw.Gender,
                "perimeter": "Humphrey Field Analyzer",
                "pattern": "24-2",
                "strategy": "not recorded per exam",
                "mtd_db": raw.MTD,
                "ms_db": raw.MS,
                "psd_db": raw.PSD,
            }
        ),
        schema.VISIT_COLUMNS,
    )
    values = raw[sens].to_numpy(float)
    # Zero is the lowest value the file holds, so it means "0 dB or below".
    points = _points(
        visits[["eye_id", "variant", "visit"]],
        values,
        raw[dev].to_numpy(float),
        range(1, 55),
        blind,
        values == 0,
    )
    schema.validate_visits(visits, "uwhvf")
    schema.validate_points(points, visits, blind, 54)
    return Tables(visits, points)


def read_grape(project: Project) -> Tables:
    path = verified_file(project, "grape", "VF and clinical information.xlsx")
    top = {s: pd.read_excel(path, sheet_name=s, header=None, nrows=2) for s in ("Baseline", "Follow-up")}
    marks = {
        "Baseline": {
            0: "Subject Number",
            1: "Laterality",
            2: "Age",
            4: "IOP",
            5: "CCT",
            11: "OCT RNFL thickness",
        },
        "Follow-up": {0: "Subject Number", 1: "Laterality", 2: "Visit Number", 3: "Interval Years", 4: "IOP"},
    }
    for sheet, width in (("Baseline", 80), ("Follow-up", 69)):
        if top[sheet].shape[1] != width or any(top[sheet].iloc[0, i] != t for i, t in marks[sheet].items()):
            raise SchemaError(f"grape: the {sheet} sheet has a new layout")
    vf = [f"vf_{i}" for i in range(61)]
    base = pd.read_excel(path, sheet_name="Baseline", header=None, skiprows=2, na_values="/")
    follow = pd.read_excel(path, sheet_name="Follow-up", header=None, skiprows=2, na_values="/")
    base.columns = [
        "subject",
        "eye",
        "age",
        "sex",
        "iop",
        "cct",
        "total_visits",
        *GRAPE_LABELS,
        "category",
        "rnfl_mean",
        "rnfl_s",
        "rnfl_n",
        "rnfl_i",
        "rnfl_t",
        "photo",
        "device",
        "resolution",
        *vf,
    ]
    follow.columns = ["subject", "eye", "visit", "years", "iop", "photo", "device", "resolution", *vf]
    for sheet in (base, follow):
        if not set(sheet.eye) <= {"OD", "OS"}:
            raise SchemaError("grape: unexpected laterality code")
        sheet["patient_id"] = "grape:" + sheet.subject.astype(str)
        sheet["laterality"] = sheet.eye.map({"OD": "R", "OS": "L"})
        sheet["eye_id"] = sheet.patient_id + ":" + sheet.laterality
    if base.eye_id.duplicated().any():
        raise SchemaError("grape: an eye appears twice in the Baseline sheet")
    if set(base.eye_id) != set(follow.eye_id):
        raise SchemaError("grape: the two sheets list different eyes")
    if not follow.groupby("eye_id").size().eq(base.set_index("eye_id").total_visits).all():
        raise SchemaError("grape: Total Visits disagrees with the Follow-up sheet")
    first = follow[follow.visit == 1].set_index("eye_id")[vf].sort_index()
    if not np.array_equal(first.to_numpy(float), base.set_index("eye_id")[vf].sort_index().to_numpy(float)):
        raise SchemaError("grape: visit 1 is not the baseline field")
    values = follow[vf].to_numpy(float)
    if not (values[:, GRAPE_BLIND_SPOTS] == -1).all():
        raise SchemaError("grape: blind-spot columns moved")
    if np.isnan(values).any() or values.min() < -1:
        raise SchemaError("grape: unexpected sensitivity code")
    seen = [i for i in range(61) if i not in GRAPE_BLIND_SPOTS]
    person = base.set_index("eye_id")
    visits = _finish(
        pd.DataFrame(
            {
                "dataset": "grape",
                "is_synthetic": False,
                "variant": "measured",
                "patient_id": follow.patient_id,
                "eye_id": follow.eye_id,
                "laterality": follow.laterality,
                "visit": follow.visit,
                "years": follow.years,
                "age_years": follow.eye_id.map(person.age) + follow.years,
                "sex": follow.eye_id.map(person.sex),
                "perimeter": "Octopus 900",
                "pattern": "G1",
                "strategy": "not recorded per exam",
                "ms_db": np.clip(values[:, seen], 0, None).mean(1),
                "iop_mmhg": follow.iop,
            }
        ),
        schema.VISIT_COLUMNS,
    )
    points = _points(
        visits[["eye_id", "variant", "visit"]], values, None, range(61), GRAPE_BLIND_SPOTS, values == -1
    )
    baseline = _finish(
        pd.DataFrame(
            {
                "eye_id": base.eye_id,
                "measured_at_years": 0.0,
                "category": base.category,
                "cct_um": base.cct,
                "rnfl_mean_um": base.rnfl_mean,
                "rnfl_superior_um": base.rnfl_s,
                "rnfl_nasal_um": base.rnfl_n,
                "rnfl_inferior_um": base.rnfl_i,
                "rnfl_temporal_um": base.rnfl_t,
            }
        ),
        schema.BASELINE_COLUMNS,
    )
    schema.validate_visits(visits, "grape")
    schema.validate_points(points, visits, set(GRAPE_BLIND_SPOTS), 61)
    schema.validate_baseline(baseline, visits)
    # The published labels were computed from follow-up fields, so they stay out of every canonical table.
    labels = base[["eye_id", *GRAPE_LABELS]].copy()
    photos = follow[["eye_id", "visit", "device"]].copy()
    return Tables(
        visits, points, baseline=baseline, extra={"followup_derived_labels": labels, "photos": photos}
    )


def read_lei(project: Project) -> Tables:
    people = pd.read_csv(verified_file(project, "lei_sfd", "LEI_SFD1/person.csv"))
    if people.duplicated(["person", "eye"]).any():
        raise SchemaError("lei_sfd: person.csv repeats an eye")
    vf, td = [f"vf.{i}" for i in range(1, 53)], [f"td.{i}" for i in range(1, 53)]
    octs = [f"oct.{s}" for s in LEI_SECTORS]
    visits, points, structure = [], [], []
    for variant in LEI_VARIANTS:
        raw = pd.read_csv(verified_file(project, "lei_sfd", f"LEI_SFD1/{variant}.csv"))
        if list(raw.columns) != ["id", "person", "eye", "visit", *vf, *td, *octs]:
            raise SchemaError(f"lei_sfd: {variant}.csv has a new layout")
        who = raw[["person", "eye"]].merge(people, on=["person", "eye"], how="left", validate="many_to_one")
        if who.age.isna().any():
            raise SchemaError(f"lei_sfd: {variant}.csv has eyes that person.csv does not describe")
        patient = "lei_sfd:" + raw.person.astype(str)
        years = (raw.visit - 1) * 0.5  # ten visits, six months apart, per the datasheet
        table = _finish(
            pd.DataFrame(
                {
                    "dataset": "lei_sfd",
                    "is_synthetic": True,
                    "variant": variant,
                    "patient_id": patient,
                    "eye_id": patient + ":" + raw.eye,
                    "laterality": raw.eye,
                    "visit": raw.visit,
                    "years": years,
                    "sex": who.sex,
                    "perimeter": "Humphrey Field Analyzer (simulated)",
                    "pattern": "24-2",
                    "strategy": "none (known truth)" if variant == "true" else "Full Threshold (simulated)",
                    "mtd_db": raw[td].mean(axis=1),
                    "ms_db": raw[vf].clip(lower=0).mean(axis=1),
                }
            ),
            schema.VISIT_COLUMNS,
        )
        # person.csv gives one age per eye without saying at which visit, so no per-visit age is derived.
        values = raw[vf].to_numpy(float)
        low = values < 0 if variant == "true" else values <= 0
        visits.append(table)
        points.append(
            _points(
                table[["eye_id", "variant", "visit"]], values, raw[td].to_numpy(float), range(1, 53), (), low
            )
        )
        long = (
            raw[octs]
            .set_axis(LEI_SECTORS, axis=1)
            .assign(eye_id=table.eye_id, variant=variant, visit=raw.visit, years=years, is_synthetic=True)
        )
        structure.append(
            _finish(
                long.melt(
                    ["eye_id", "variant", "visit", "years", "is_synthetic"],
                    var_name="sector",
                    value_name="rnfl_um",
                ),
                schema.SYNTHETIC_STRUCTURE_COLUMNS,
            )
        )
    visits, points = pd.concat(visits, ignore_index=True), pd.concat(points, ignore_index=True)
    schema.validate_visits(visits, "lei_sfd")
    schema.validate_points(points, visits, set(), 52)
    return Tables(visits, points, structure=pd.concat(structure, ignore_index=True), extra={"people": people})
