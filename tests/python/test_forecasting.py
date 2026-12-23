import dataclasses

import pandas as pd
import pytest

from ophthastat.access import load
from ophthastat.forecasting import (
    ForecastTask,
    PatientLeakageError,
    PopulationParameters,
    TemporalLeakageError,
    forecast_new_patients,
    usable_predictors,
)


class ToyModel:
    """Shrinks each eye's mean towards a fixed value. A test double, not a study model."""

    def condition(self, parameters, history):
        return 0.5 * history.groupby("eye_id").mtd_db.mean() + 0.5 * parameters.values["mean"]

    def forecast(self, parameters, effects, landmarks):
        return pd.DataFrame({"eye_id": landmarks.eye_id, "mean_db": landmarks.eye_id.map(effects)})


@pytest.fixture
def tables(built):
    return {n: load(built, "uwhvf", f"forecast_{n}") for n in ("history", "landmarks", "targets")}


@pytest.fixture
def task(tables):
    return ForecastTask.build(tables["history"], tables["landmarks"])


def parameters(patients=("uwhvf:900",), partition="development"):
    return PopulationParameters({"mean": -5.0}, frozenset(patients), partition)


def test_task_has_no_place_for_a_target_value(task):
    assert [f.name for f in dataclasses.fields(task)] == ["history", "landmarks"]
    assert "target_mtd_db" not in {*task.history.columns, *task.landmarks.columns}


def test_target_values_cannot_enter_through_the_landmark_table(tables):
    leaked = tables["landmarks"].merge(tables["targets"][["eye_id", "target_mtd_db"]], on="eye_id")
    with pytest.raises(TemporalLeakageError, match="target_mtd_db"):
        ForecastTask.build(tables["history"], leaked)


def test_a_future_exam_in_the_history_is_caught(tables):
    target = tables["targets"].iloc[[0]].rename(columns={"target_mtd_db": "mtd_db"})
    with pytest.raises(TemporalLeakageError, match="postdate"):
        ForecastTask.build(pd.concat([tables["history"], target]), tables["landmarks"])


def test_target_before_landmark_is_caught(tables):
    with pytest.raises(TemporalLeakageError, match="follow"):
        ForecastTask.build(tables["history"], tables["landmarks"].assign(target_t=0.0))


def test_forecasts_use_only_permitted_history(task):
    everyone = forecast_new_patients(ToyModel(), parameters(), task).set_index("eye_id").mean_db
    # Changing one patient's history moves that patient's forecasts and nobody else's.
    patient = task.history.patient_id.iloc[0]
    changed = task.history.assign(mtd_db=task.history.mtd_db.where(task.history.patient_id != patient, -30.0))
    other = forecast_new_patients(ToyModel(), parameters(), ForecastTask(changed, task.landmarks))
    moved = everyone[(other.set_index("eye_id").mean_db - everyone).abs() > 0].index
    assert set(moved.str.rsplit(":", n=1).str[0]) == {patient}


def test_model_cannot_modify_the_task(task):
    class Vandal(ToyModel):
        def condition(self, parameters, history):
            history["mtd_db"] = 0.0
            return super().condition(parameters, history)

    before = task.history.copy()
    forecast_new_patients(Vandal(), parameters(), task)
    pd.testing.assert_frame_equal(before, task.history)


def test_population_parameters_must_come_from_other_development_patients(task):
    with pytest.raises(PatientLeakageError, match="both training and prediction"):
        forecast_new_patients(ToyModel(), parameters([task.landmarks.patient_id.iloc[0]]), task)
    with pytest.raises(PatientLeakageError, match="development"):
        forecast_new_patients(ToyModel(), parameters(partition="protected"), task)
    with pytest.raises(PatientLeakageError, match="which patients"):
        forecast_new_patients(ToyModel(), parameters([]), task)


def test_every_eye_needs_exactly_one_forecast(task):
    class Partial(ToyModel):
        def forecast(self, *args):
            return super().forecast(*args).iloc[1:]

    with pytest.raises(ValueError, match="exactly one"):
        forecast_new_patients(Partial(), parameters(), task)


def test_predictors_must_exist_at_the_landmark(built):
    predictors = load(built, "uwhvf", "risk_predictors")
    wide = usable_predictors(predictors)
    assert {"baseline_age_years", "baseline_mtd_db", "baseline_psd_db"} <= set(wide.columns)
    late = predictors.copy()
    late.loc[0, "measured_at_t"] = late.loc[0, "landmark_t"] + 0.1
    with pytest.raises(TemporalLeakageError):
        usable_predictors(late)
    late.loc[0, "measured_at_t"] = None
    with pytest.raises(TemporalLeakageError):
        usable_predictors(late)
