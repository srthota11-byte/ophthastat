"""Anomaly counts for the data quality report. Nothing is changed or removed here."""

import pandas as pd

from .readers import Tables

DAY = 1 / 365.25


def _row(dataset, check, frame, action, rows=None):
    empty = len(frame) == 0
    return {
        "dataset": dataset,
        "check": check,
        "records": len(frame) if rows is None else rows,
        "eyes": 0 if empty else frame.eye_id.nunique(),
        "patients": 0 if empty else frame.eye_id.str.rsplit(":", n=1).str[0].nunique(),
        "action": action,
    }


def uwhvf_findings(t: Tables, study: dict, people: dict, duplicates: set) -> list:
    v = t.visits.sort_values(["eye_id", "years", "visit"])
    first = v.groupby("patient_id").age_years.transform("min")
    gap = v.groupby("eye_id").years.diff()
    limit = study["exams"]["maximum_mtd_db"]
    wide = t.points[t.points.status != "blind_spot"].pivot(
        index=["eye_id", "visit"], columns="location", values="sensitivity_db"
    )
    nonzero = (wide > 0).sum(axis=1)
    least = study["linkage"]["minimum_nonzero_locations"]
    repeated = wide.duplicated(keep=False)
    dark, near_dark = (
        wide[nonzero == 0].reset_index(),
        wide[repeated & nonzero.between(1, least - 1)].reset_index(),
    )
    return [
        _row("uwhvf", "Patient first recorded before age 18", v[first < 18], "Patient excluded from cohorts"),
        _row("uwhvf", "Patient first recorded before age 5", v[first < 5], "Included in the row above"),
        _row("uwhvf", f"Exam MTD above +{limit:g} dB", v[v.mtd_db > limit], "Exam excluded, eye kept"),
        _row(
            "uwhvf",
            "Same-day repeat of the same eye",
            v[gap < study["exams"]["same_day_tolerance_years"]],
            "First exam kept",
        ),
        _row("uwhvf", "Exam within 7 days of the previous one", v[gap < 7 * DAY], "Kept as a separate exam"),
        _row("uwhvf", "Sex not recorded", v[v.sex.isna()], "Kept as missing"),
        _row("uwhvf", "Every location at the 0 dB limit", dark, "Kept as censored"),
        _row(
            "uwhvf",
            f"Identical to another exam, {least} or more locations above 0 dB",
            wide[repeated & (nonzero >= least)].reset_index(),
            "Record numbers linked as one person",
        ),
        _row(
            "uwhvf",
            f"Identical to another exam, 1 to {least - 1} locations above 0 dB",
            near_dark,
            "Kept; can happen by chance in very damaged eyes",
        ),
        _row(
            "uwhvf", "Record number linked to another", v[v.patient_id.isin(people)], "Same side of the split"
        ),
        _row(
            "uwhvf",
            "Second record number of a linked person",
            v[v.patient_id.isin(duplicates)],
            "Excluded from cohorts",
        ),
    ]


def grape_findings(t: Tables) -> list:
    v, b = t.visits, t.baseline
    ages = v[v.visit == 1].groupby("patient_id").age_years.agg(["min", "max"])
    differ = ages.index[ages["max"] - ages["min"] > 0]
    iop = v[v.iop_mmhg > 40]
    photos = t.extra["photos"].dropna(subset=["device"])
    cameras = photos.groupby("eye_id").device.nunique()
    return [
        _row(
            "grape",
            "Two eyes of a patient have different ages",
            v[(v.visit == 1) & v.patient_id.isin(differ)],
            "Each eye keeps its recorded age",
        ),
        _row(
            "grape", "Baseline RNFL missing", b[b.rnfl_mean_um.isna()], "Excluded from the RNFL association"
        ),
        _row(
            "grape",
            "Baseline mean RNFL at or below 60 um",
            b[b.rnfl_mean_um <= 60],
            "Kept; sensitivity analysis",
        ),
        _row(
            "grape",
            "Baseline mean RNFL at or below 57 um",
            b[b.rnfl_mean_um <= 57],
            "Included in the row above",
        ),
        _row("grape", "IOP above 40 mmHg", iop, "Kept; plausible in glaucoma but influential"),
        _row(
            "grape",
            "Eye photographed on more than one camera",
            photos[photos.eye_id.isin(cameras.index[cameras > 1])].drop_duplicates("eye_id"),
            "Images are not used",
        ),
    ]


def lei_findings(t: Tables) -> list:
    v = t.visits
    truth = t.points[(t.points.variant == "true") & (t.points.status == "left_censored")]
    return [
        _row(
            "lei_sfd", "SYNTHETIC: true sensitivity below 0 dB", truth, "Stored at the 0 dB limit as censored"
        ),
        _row(
            "lei_sfd",
            "SYNTHETIC: age has no stated visit",
            v[(v.visit == 1) & (v.variant == "true")],
            "No age per visit is derived",
        ),
    ]


def report(uwhvf: Tables, grape: Tables, lei: Tables, study: dict, people: dict, duplicates: set):
    return pd.DataFrame(
        uwhvf_findings(uwhvf, study, people, duplicates) + grape_findings(grape) + lei_findings(lei)
    )
