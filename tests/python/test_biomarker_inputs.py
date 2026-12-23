"""Cohorts, predictors and the estimand arithmetic of Phase 4A, on made-up data."""

import numpy as np
import pandas as pd
import pytest
import yaml

from conftest import REPO
from ophthastat import phase4a
from ophthastat.biomarker_inputs import (
    CohortError,
    check_size,
    eye_table,
    low_assigned_mean,
    model_rows,
    unseen_share,
)
from ophthastat.biomarker_precision import precision_table

SETTINGS = yaml.safe_load((REPO / "config" / "biomarker_models.yaml").read_text(encoding="utf-8"))


@pytest.fixture
def grape():
    eyes = [(f"p{i // 2}", f"p{i // 2}{'LR'[i % 2]}") for i in range(40)]
    rng = np.random.default_rng(1)
    visits = pd.DataFrame(
        [
            {"patient_id": p, "eye_id": e, "visit": v + 1, "years": v * 0.8, "ms_db": rng.uniform(5, 28),
             "ms_low_db": 1.0, "age_years": 40 + v, "iop_mmhg": 14 + 3 * v}
            for p, e in eyes for v in range(4)
        ]
    )  # fmt: skip
    baseline = pd.DataFrame(
        {"eye_id": [e for _, e in eyes], "category": "OAG", "rnfl_mean_um": rng.normal(80, 15, 40),
         "cct_um": rng.normal(540, 30, 40), "measured_at_years": 0.0}
    )  # fmt: skip
    return visits, baseline


def test_predictors_come_from_the_first_visit_only(grape):
    visits, baseline = grape
    eyes = eye_table(visits, baseline)
    assert (eyes.age_years == 40).all() and (eyes.iop_mmhg == 14).all()
    rows = model_rows(visits, eyes, SETTINGS)
    assert (rows.groupby("eye_id")[["rnfl", "age", "iop", "cct"]].nunique() == 1).all().all()
    assert abs(rows.drop_duplicates("eye_id").rnfl.mean()) < 1e-12


def test_a_later_or_repeated_rnfl_is_refused(grape):
    visits, baseline = grape
    with pytest.raises(CohortError):
        eye_table(visits, baseline.assign(measured_at_years=1.0))
    with pytest.raises(CohortError):
        eye_table(visits, pd.concat([baseline, baseline]))


@pytest.mark.parametrize("metric", ["mtd_db", "md_db", "psd_db"])
def test_only_mean_sensitivity_can_be_the_outcome(grape, metric):
    visits, baseline = grape
    with pytest.raises(CohortError):
        model_rows(visits, eye_table(visits, baseline), SETTINGS, metric)


def test_a_changed_cohort_stops_the_run(grape):
    visits, baseline = grape
    rows = model_rows(visits, eye_table(visits, baseline), SETTINGS)
    check_size("made up", rows, {"patients": 20, "eyes": 40, "exams": 160})
    with pytest.raises(CohortError):
        check_size("made up", rows, SETTINGS["expected"]["main"])


def test_missing_censored_and_blind_locations_stay_apart():
    points = pd.DataFrame(
        {"eye_id": "a", "visit": 1, "location": [1, 2, 3, 4, 5],
         "status": ["observed", "observed", "left_censored", "left_censored", "blind_spot"],
         "sensitivity_db": [20.0, 10.0, 0.0, 0.0, np.nan]}
    )  # fmt: skip
    assert unseen_share(points).unseen_share.item() == 0.5
    assert low_assigned_mean(points, 0).ms_low_db.item() == 7.5
    assert low_assigned_mean(points, -5).ms_low_db.item() == 5.0


def test_truths_follow_from_the_settings():
    truth = phase4a.truths(SETTINGS)
    assert truth.beta_star["confounded"] == 0 and truth.b3["confounded"] == pytest.approx(0.084375)
    assert 0 < truth.later["confounded"] < truth.b3["confounded"]
    assert (truth.loc["null"] == 0).all()


def test_expected_precision_behaves(grape):
    visits, baseline = grape
    rows = model_rows(visits, eye_table(visits, baseline), SETTINGS)
    rng = np.random.default_rng(2)
    for c in ("age", "iop"):  # constant in the fixture
        rows[c] = rows.eye_id.map({e: rng.normal() for e in rows.eye_id.unique()})
    t = precision_table(rows, SETTINGS)
    more = t[t.varied == "followup_multiplier"].sort_values("followup_multiplier").se
    assert more.is_monotonic_decreasing and t.power_at_reference_size.between(0, 1).all()


def test_the_gate_judges_each_structure():
    table = pd.DataFrame(
        {"scenario": "confounded", "estimand": "beta_star", "structure": ["plan", "full"],
         "bias": [0.03, 0.001], "bias_mcse": 0.001, "bias_in_mcse": [30.0, 1.0]}
    )  # fmt: skip
    g = phase4a.gate(table, SETTINGS)["structures"]
    assert not g["plan"]["passed"] and g["full"]["passed"]
