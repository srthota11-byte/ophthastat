import numpy as np
import pandas as pd
import pytest

from conftest import grape_sheets, make_project, uwhvf_frame
from ophthastat import readers, schema
from ophthastat.schema import IncompatibleMeasurementError, SchemaError


@pytest.fixture(scope="module")
def uwhvf(built):
    return readers.read_uwhvf(built)


@pytest.fixture(scope="module")
def grape(built):
    return readers.read_grape(built)


@pytest.fixture(scope="module")
def lei(built):
    return readers.read_lei(built)


def check(visits):
    return schema.validate_visits(visits, "uwhvf")


# Bad records placed in a raw file must stop the reader.


def swap_time(f):
    f.loc[1, "Time_from_Baseline"] = f.loc[2, "Time_from_Baseline"] + 1


def duplicate_exam(f):
    f.loc[len(f)] = f.loc[0]


def set_value(column, value, row=0):
    def change(f):
        f[column] = f[column].astype(object)
        f.loc[row, column] = value

    return change


@pytest.mark.parametrize(
    "change, message",
    [
        (swap_time, "backwards"),
        (duplicate_exam, "repeat the key"),
        (set_value("Eye", "Both"), "laterality"),
        (set_value("Gender", "X"), "sex code"),
        (set_value("Gender", "M"), "two recorded sexes"),
        (set_value("Age", 150.0), "age_years fall outside"),
        (set_value("Age", -1.0), "age_years fall outside"),
        (set_value("MTD", -99.0), "MTD is not the mean"),
        (set_value("Sens_1", 99.0), "MS is not the mean"),
        (set_value("PSD", 80.0), "psd_db fall outside"),
        (set_value("Time_from_Baseline", 0.5), "year 0"),
    ],
)
def test_bad_uwhvf_records_stop_ingestion(tmp_path, change, message):
    frame = uwhvf_frame(patients=6)
    frame.loc[frame.PatID == 1, "Gender"] = "F"
    change(frame)
    project = make_project(tmp_path / "p", uwhvf=frame, freeze=False)
    with pytest.raises(SchemaError, match=message):
        readers.read_uwhvf(project)


def test_missing_uwhvf_column_stops_ingestion(tmp_path):
    project = make_project(tmp_path / "p", uwhvf=uwhvf_frame(patients=6).drop(columns="TD_7"), freeze=False)
    with pytest.raises(SchemaError, match="TD_7"):
        readers.read_uwhvf(project)


@pytest.mark.parametrize(
    "sheet, row, column, value, message",
    [
        ("Baseline", 0, 11, "RNFL", "new layout"),
        ("Follow-up", 2, 1, "R", "laterality"),
        ("Baseline", 2, 6, 9, "Total Visits"),
        ("Baseline", 2, 30, 1, "visit 1 is not the baseline"),
        ("Follow-up", 3, 4, 300, "iop_mmhg fall outside"),
        ("Follow-up", 3, 8, -5, "sensitivity code"),
        ("Follow-up", 3, 8 + 21, 12, "blind-spot"),
    ],
)
def test_bad_grape_records_stop_ingestion(tmp_path, sheet, row, column, value, message):
    sheets = grape_sheets(patients=4)
    sheets[sheet] = sheets[sheet].astype(object)
    sheets[sheet].iloc[row, column] = value
    project = make_project(tmp_path / "p", grape=sheets, freeze=False)
    with pytest.raises(SchemaError, match=message):
        readers.read_grape(project)


# The canonical tables themselves.


@pytest.mark.parametrize(
    "column, value, message",
    [
        ("patient_id", "17", "dataset prefix"),
        ("eye_id", "uwhvf:999:R", "does not match"),
        ("laterality", "X", "laterality"),
        ("md_db", -3.0, "declared not collected"),
        ("iop_mmhg", 15.0, "declared not collected"),
    ],
)
def test_visit_rules(uwhvf, column, value, message):
    visits = uwhvf.visits.copy()
    visits.loc[visits.eye_id == visits.eye_id.iloc[0], column] = value
    with pytest.raises(SchemaError, match=message):
        check(visits)


def test_types_and_columns_are_enforced(uwhvf):
    with pytest.raises(SchemaError, match="columns"):
        check(uwhvf.visits.assign(rnfl_um=80.0))
    with pytest.raises(SchemaError, match="type"):
        check(uwhvf.visits.assign(years=uwhvf.visits.years.astype(str)))


def test_blind_spots_hold_no_values(uwhvf):
    points = uwhvf.points
    blind = points[points.location.isin([26, 35])]
    assert (blind.status == "blind_spot").all() and blind.sensitivity_db.isna().all()
    assert not (points[~points.location.isin([26, 35])].status == "blind_spot").any()
    bad = points.copy()
    bad.loc[bad.location == 26, "sensitivity_db"] = 20.0
    with pytest.raises(SchemaError, match="blind-spot"):
        schema.validate_points(bad, uwhvf.visits, {26, 35}, 54)


def test_censored_values_are_marked_not_dropped(grape):
    low = grape.points[grape.points.status == "left_censored"]
    assert len(low) == 24  # one per eye, placed at visit 2 by the fixture
    assert (low.sensitivity_db == 0).all() and (low.visit == 2).all()


def test_missing_censored_and_not_collected_are_different(uwhvf, grape):
    assert set(schema.value_status(uwhvf.visits, "uwhvf", "sex")) == {"observed", "missing"}
    assert set(schema.value_status(uwhvf.visits, "uwhvf", "iop_mmhg")) == {"not_collected"}
    assert set(schema.value_status(grape.baseline, "grape", "rnfl_mean_um")) == {"observed", "missing"}


def test_metrics_and_devices_cannot_be_mixed(uwhvf, grape, lei):
    with pytest.raises(IncompatibleMeasurementError):
        schema.combine_visits(uwhvf.visits, grape.visits)
    with pytest.raises(IncompatibleMeasurementError):
        schema.combine_visits(uwhvf.visits, lei.visits)
    with pytest.raises(IncompatibleMeasurementError, match="does not measure"):
        schema.outcome(uwhvf.visits, "md_db")
    with pytest.raises(IncompatibleMeasurementError, match="does not measure"):
        schema.outcome(grape.visits, "mtd_db")
    with pytest.raises(IncompatibleMeasurementError, match="one dataset"):
        schema.outcome(pd.concat([uwhvf.visits, grape.visits]), "ms_db")
    assert schema.outcome(uwhvf.visits, "mtd_db").notna().all()


def test_baseline_oct_stays_baseline_after_a_join(grape):
    joined = schema.attach_baseline(grape.visits, grape.baseline)
    assert len(joined) == len(grape.visits)
    assert (joined.baseline_measured_at_years == 0).all()
    assert "rnfl_mean_um" not in joined
    assert (joined.groupby("eye_id").baseline_rnfl_mean_um.nunique() <= 1).all()


def test_repeated_or_later_oct_cannot_pose_as_baseline(grape):
    with pytest.raises(SchemaError, match="repeat the key"):
        schema.attach_baseline(
            grape.visits, pd.concat([grape.baseline, grape.baseline.head(1)], ignore_index=True)
        )
    with pytest.raises(SchemaError, match="year 0"):
        schema.validate_baseline(grape.baseline.assign(measured_at_years=1.0), grape.visits)


def test_followup_derived_labels_stay_out_of_the_tables(grape):
    for frame in (grape.visits, grape.points, grape.baseline):
        assert not set(readers.GRAPE_LABELS) & set(frame.columns)


def test_synthetic_data_are_labelled_everywhere(uwhvf, grape, lei):
    assert lei.visits.is_synthetic.all() and lei.structure.is_synthetic.all()
    assert not uwhvf.visits.is_synthetic.any() and not grape.visits.is_synthetic.any()
    assert uwhvf.structure is None and grape.structure is None
    with pytest.raises(SchemaError, match="is_synthetic"):
        schema.validate_visits(lei.visits.assign(is_synthetic=False), "lei_sfd")


def test_both_eyes_belong_to_one_patient(uwhvf):
    owners = uwhvf.visits.groupby("eye_id").patient_id.nunique()
    assert (owners == 1).all()
    assert uwhvf.visits.groupby("patient_id").eye_id.nunique().max() == 2


def test_true_lei_values_below_zero_are_censored_at_zero(lei):
    truth = lei.points[(lei.points.variant == "true")]
    assert (truth.status == "left_censored").any() and np.nanmin(truth.sensitivity_db) == 0
