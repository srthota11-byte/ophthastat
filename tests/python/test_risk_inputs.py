"""Phase 5 inputs: nothing from the future may reach a predictor, and corrupted inputs must stop the run."""

import numpy as np
import pandas as pd
import pytest

from conftest import REPO
from ophthastat import risk_inputs as inputs
from ophthastat.cohorts import risk_cohort
from ophthastat.config import Project

PROJECT = Project.load(REPO)
SETTINGS, STUDY = inputs.risk_settings(PROJECT), PROJECT.study


def visits(patients=30, seed=1) -> pd.DataFrame:
    rng, rows = np.random.default_rng(seed), []
    for p in range(1, patients + 1):
        age = rng.uniform(40, 80)
        for side in "RL" if p % 3 else "R":
            n = rng.integers(6, 12)
            years = np.r_[0, np.cumsum(rng.uniform(0.6, 1.4, n - 1))].round(3)
            mtd = rng.uniform(-12, -4) + rng.normal(-0.3, 0.4) * years + rng.normal(0, 1, n)
            for i in range(n):
                rows.append(
                    (f"uwhvf:{p}", f"uwhvf:{p}:{side}", i + 1, years[i], age + years[i], mtd[i], 4 + 0.1 * i)
                )
    names = ["patient_id", "eye_id", "visit", "years", "age_years", "mtd_db", "psd_db"]
    return pd.DataFrame(rows, columns=names)


def table(v):
    return inputs.eye_table(risk_cohort(v, STUDY)[1], SETTINGS, STUDY)


@pytest.fixture
def parts():
    t = risk_cohort(visits(), STUDY)[1]
    return t["risk_predictors"], t["risk_landmarks"], t["risk_outcomes"]


def test_the_slope_uses_only_exams_after_the_two_baseline_exams():
    v = visits()
    got = table(v).set_index("eye_id")
    for eye, d in v.groupby("eye_id"):
        later = d.sort_values("years").iloc[2:]
        assert got.y[eye] == pytest.approx(np.polyfit(later.years, later.mtd_db, 1)[0])
        assert got.baseline_mtd_db[eye] == pytest.approx(d.sort_values("years").mtd_db.iloc[:2].mean())
        assert got.baseline_age_years[eye] == pytest.approx(d.age_years.min())


def test_changing_the_baseline_exams_leaves_the_slope_and_changing_the_future_leaves_the_predictors():
    v = visits()
    before = table(v)
    baseline = v.visit <= 2
    moved = table(v.assign(mtd_db=v.mtd_db - 3 * baseline * v.visit))
    np.testing.assert_allclose(moved.y, before.y)
    assert not np.allclose(moved.mtd, before.mtd)
    later = table(v.assign(mtd_db=v.mtd_db - 5 * ~baseline * v.years, psd_db=v.psd_db + 9 * ~baseline))
    pd.testing.assert_frame_equal(
        later[["eye_id", "age", "mtd", "psd"]], before[["eye_id", "age", "mtd", "psd"]]
    )
    assert not np.allclose(later.y, before.y)


def test_every_predictor_is_measured_by_the_landmark_and_every_outcome_exam_after_it(parts):
    predictors, landmarks, outcomes = parts
    at = landmarks.set_index("eye_id").landmark_t
    assert (predictors.measured_at_t <= predictors.eye_id.map(at)).all()
    assert (outcomes.t > outcomes.eye_id.map(at)).all()


CORRUPTED_PREDICTORS = {
    "measured after": lambda p: p.assign(measured_at_t=p.measured_at_t + 0.5),
    "has no time": lambda p: p.assign(measured_at_t=np.nan),
    "not a permitted": lambda p: p.replace({"predictor": {"baseline_psd_db": "later_visits"}}),
    "unexpected columns": lambda p: p.assign(mtd_slope=1.0),
    "is missing": lambda p: p.assign(value=p.value.mask(p.index == 0)),
    "two values": lambda p: pd.concat([p, p.iloc[:1]]),
    "different eyes": lambda p: p[p.eye_id != p.eye_id.iloc[0]],
}


@pytest.mark.parametrize("message", CORRUPTED_PREDICTORS)
def test_corrupted_predictors_are_refused(parts, message):
    predictors, landmarks, _ = parts
    with pytest.raises(inputs.RiskInputError, match=message):
        inputs.baseline_table(CORRUPTED_PREDICTORS[message](predictors), landmarks, SETTINGS)


CORRUPTED_OUTCOMES = {
    "no precomputed slope": lambda o: o.assign(slope=-1.0),
    "not later than the landmark": lambda o: o.assign(t=o.t.mask(o.index == 0, 0.0)),
    "missing or repeated": lambda o: o.assign(mtd_db=o.mtd_db.mask(o.index == 0)),
    "too few later exams": lambda o: o[~((o.eye_id == o.eye_id.iloc[0]) & (o.visit > 5))],
    "different eyes": lambda o: o[o.eye_id != o.eye_id.iloc[0]],
}


@pytest.mark.parametrize("message", CORRUPTED_OUTCOMES)
def test_corrupted_outcomes_are_refused(parts, message):
    _, landmarks, outcomes = parts
    with pytest.raises(inputs.RiskInputError, match=message):
        inputs.later_slopes(CORRUPTED_OUTCOMES[message](outcomes), landmarks, STUDY["risk"])


def test_swapped_outcomes_keep_pairs_together_and_predictors_in_place():
    d = table(visits())
    swapped = inputs.swap_outcomes(d, np.random.default_rng(3))
    columns = ["patient_id", "eye_id", "age", "mtd", "psd"]
    pd.testing.assert_frame_equal(
        swapped[columns], d.sort_values(["patient_id", "eye_id"])[columns].reset_index(drop=True)
    )

    def bundles(x):
        return sorted(tuple(sorted(y)) for y in x.groupby("patient_id").y.apply(list))

    assert bundles(swapped) == bundles(d)  # the same pairs and singles, with new owners
    assert (swapped.y.to_numpy() != d.sort_values(["patient_id", "eye_id"]).y.to_numpy()).mean() > 0.8
    assert (swapped.fast == (swapped.y < -1)).all()


def test_the_study_eye_does_not_depend_on_outcomes():
    d = table(visits()).assign(mean=lambda x: -x.mtd)
    chosen = inputs.study_eye(d, "faster_predicted")
    again = inputs.study_eye(d.assign(y=-d.y, fast=~d.fast), "faster_predicted")
    assert list(chosen.eye_id) == list(again.eye_id)
    assert chosen.patient_id.is_unique and set(chosen.patient_id) == set(d.patient_id)
    tie = pd.DataFrame({"patient_id": ["a", "a"], "eye_id": ["a:L", "a:R"], "mean": [0.0, 0.0]})
    assert inputs.study_eye(tie, "faster_predicted").eye_id.item() == "a:R"
