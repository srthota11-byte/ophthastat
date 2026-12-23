"""The boundary between what a forecast may use and what it is scored on.

Phase 1 defines and tests the boundary. No study model is implemented here.

* A ``ForecastTask`` holds permitted history, the landmark and the time of the
  target exam. It never holds a target value.
* ``PopulationParameters`` records which patients they were learned from.
* A model turns history into patient and eye effects with ``condition`` and then
  predicts with ``forecast``. Neither method receives anything else.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Protocol

import pandas as pd

from .cohorts import EPS
from .split import DEVELOPMENT


class TemporalLeakageError(ValueError):
    """Information from after the landmark reached the prediction side."""


class PatientLeakageError(ValueError):
    """Population parameters were learned from patients being predicted."""


HISTORY_COLUMNS = ["patient_id", "eye_id", "t", "age_years", "mtd_db", "psd_db"]
LANDMARK_COLUMNS = ["patient_id", "eye_id", "landmark_t", "target_t"]


@dataclass(frozen=True)
class ForecastTask:
    history: pd.DataFrame
    landmarks: pd.DataFrame

    @classmethod
    def build(cls, history: pd.DataFrame, landmarks: pd.DataFrame) -> "ForecastTask":
        if landmarks.eye_id.duplicated().any():
            raise ValueError("an eye has more than one landmark")
        if extra := set(landmarks.columns) - {*LANDMARK_COLUMNS, "landmark_visit", "history_fields"}:
            raise TemporalLeakageError(f"unexpected landmark columns: {sorted(extra)}")
        if set(history.eye_id) != set(landmarks.eye_id):
            raise ValueError("history and landmarks describe different eyes")
        limit = history.eye_id.map(landmarks.set_index("eye_id").landmark_t)
        if (history.t > limit + EPS).any():
            raise TemporalLeakageError(
                f"{int((history.t > limit + EPS).sum())} history rows postdate their landmark"
            )
        if (landmarks.target_t <= landmarks.landmark_t).any():
            raise TemporalLeakageError("a target exam does not follow its landmark")
        return cls(history[HISTORY_COLUMNS].copy(), landmarks[LANDMARK_COLUMNS].copy())


@dataclass(frozen=True)
class PopulationParameters:
    """Fixed effects, variances and priors, with the patients who informed them."""

    values: Mapping[str, float]
    training_patients: frozenset
    partition: str


class ForecastModel(Protocol):
    def condition(self, parameters: PopulationParameters, history: pd.DataFrame) -> Any:
        """Patient-specific and eye-specific effects, from permitted history only."""

    def forecast(
        self, parameters: PopulationParameters, effects: Any, landmarks: pd.DataFrame
    ) -> pd.DataFrame:
        """One row per eye: eye_id, mean_db and any interval or draw columns."""


def forecast_new_patients(model: ForecastModel, parameters: PopulationParameters, task: ForecastTask):
    """Predict patients who played no part in learning the population parameters."""
    if parameters.partition != DEVELOPMENT:
        raise PatientLeakageError("population parameters must come from development patients")
    if not parameters.training_patients:
        raise PatientLeakageError("population parameters do not say which patients they came from")
    if shared := parameters.training_patients & set(task.landmarks.patient_id):
        raise PatientLeakageError(f"{len(shared)} patients are in both training and prediction")
    effects = model.condition(parameters, task.history.copy())
    predictions = model.forecast(parameters, effects, task.landmarks.copy())
    if sorted(predictions.eye_id) != sorted(task.landmarks.eye_id):
        raise ValueError("the model must return exactly one prediction for each eye")
    return predictions


def usable_predictors(predictors: pd.DataFrame) -> pd.DataFrame:
    """Wide predictor table, refused if any value postdates its landmark."""
    late = predictors.measured_at_t > predictors.landmark_t + EPS
    if late.any() or predictors.measured_at_t.isna().any():
        names = sorted(predictors.loc[late | predictors.measured_at_t.isna(), "predictor"].unique())
        raise TemporalLeakageError(f"not available at the landmark: {names}")
    return (
        predictors.pivot(index=["patient_id", "eye_id"], columns="predictor", values="value")
        .rename_axis(columns=None)
        .reset_index()
    )
