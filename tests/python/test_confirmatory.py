"""Statistics of the protected evaluation, checked against hand calculations. Made-up numbers only."""

import copy
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from ophthastat import confirm_report, confirmatory, multiplicity, scoring
from ophthastat.config import Project

REPO = Path(__file__).parents[2]
RULE = {"sign_flips": 5000, "seeds": {"sign_flips": 1}}
THRESHOLDS = {"H1": 0.10, "H2": 0.05, "H3": 0.05}
DONE = dict.fromkeys(("H1", "H2", "H3"), "evaluated")


@pytest.fixture(scope="module")
def project():
    return Project.load(REPO)


def forecasts(errors: dict, eyes) -> tuple:
    """Point forecasts of 10 dB plus the wanted error, for targets of 10 dB."""
    patients = [e.rsplit(":", 1)[0] for e in eyes]
    point = pd.concat(
        pd.DataFrame(
            {"model": m, "eye_id": eyes, "patient_id": patients, "mean": 10 + np.array(e), "sd": 1.0}
        )
        for m, e in errors.items()
    )
    return point, pd.DataFrame({"eye_id": eyes, "patient_id": patients, "y": 10.0})


def one(gain=0.5, low=0.4, p=1e-6, flip=1e-5, **extra):
    return {"comparator": "x", "patients": 10, "gain": gain, "gain_low": low, "gain_high": 1.0, "p": p,
            "p_sign_flip": flip, **extra}  # fmt: skip


def test_h1_averages_eyes_within_patients_before_patients(project):
    # Patient a has errors of M0 minus M3 of 1 and 3 (mean 2), patient b of 0.5, patient c of 0.2.
    eyes = ["a:R", "a:L", "b:R", "c:R"]
    point, targets = forecasts({"M0": [2, -4, 1.5, 1.2], "M1": [1, 1, 3, -2], "M3": [1, 1, -1, 1]}, eyes)
    (first, second), losses = confirmatory.score_h1(point, targets, project, RULE)
    assert first["patients"] == 3
    assert first["gain"] == pytest.approx((2 + 0.5 + 0.2) / 3)  # not the eye average (4.7 / 4)
    assert second["gain"] == pytest.approx((0 + 2 + 1) / 3)
    assert first["p"] == pytest.approx(stats.ttest_1samp([2, 0.5, 0.2], 0).pvalue)
    assert len(losses) == 12


def test_h3_gain_r2_and_p_match_hand_calculation(project):
    eyes = ["a:R", "a:L", "b:R", "c:R"]
    patients = ["a", "a", "b", "c"]
    y, mean, constant = np.array([-1.0, 0.0, 0.5, -0.4]), np.array([-0.8, -0.1, 0.2, -0.4]), -0.2
    predicted = pd.DataFrame({"eye_id": eyes, "patient_id": patients, "mean": mean})
    (h3,), _ = confirmatory.score_h3(
        predicted, pd.DataFrame({"eye_id": eyes, "y": y}), constant, project, RULE
    )
    model, base = (mean - y) ** 2, (constant - y) ** 2
    by_patient = lambda v: np.array([v[:2].mean(), v[2], v[3]])  # noqa: E731
    gains = by_patient(base) - by_patient(model)
    assert h3["gain"] == pytest.approx(gains.mean())
    assert h3["r2"] == pytest.approx(1 - by_patient(model).mean() / by_patient(base).mean())
    assert h3["p"] == pytest.approx(stats.ttest_1samp(gains, 0).pvalue)


def test_h2_uses_the_crps_of_the_mixture(project):
    # With one repeated component the mixture is a normal distribution, whose CRPS has a formula.
    eyes = ["a:R", "b:R", "c:R"]
    rows = [
        {"model": m, "eye_id": e, "draw": k, "mean": mu, "sd": 1.0}
        for m, shift in (("M3", 1.0), ("M4", 0.0))
        for e, mu in zip(eyes, (0.1 + shift, 0.4 + shift, -0.3 + shift), strict=True)
        for k in range(5)
    ]
    targets = pd.DataFrame({"eye_id": eyes, "patient_id": ["a", "b", "c"], "y": 0.0})
    (h2,), _ = confirmatory.score_h2(pd.DataFrame(rows), targets, project, RULE)
    mu = np.array([0.1, 0.4, -0.3])
    gains = scoring.crps_normal(0, mu + 1, 1) - scoring.crps_normal(0, mu, 1)
    assert h2["gain"] == pytest.approx(gains.mean(), abs=1e-4)


def test_forecasts_and_targets_must_cover_the_same_eyes(project):
    point, targets = forecasts({"M0": [1, 2], "M1": [1, 2], "M3": [1, 2]}, ["a:R", "b:R"])
    with pytest.raises(scoring.UnpairedError):
        confirmatory.score_h1(point, targets.iloc[:1], project, RULE)


def test_bootstrap_resamples_patients_and_keeps_their_eyes_together(project):
    # Every gain comes from one patient with two eyes: a resample holds a multiple of 1/20 of it.
    values = np.r_[1.0, np.zeros(19)]
    draws = scoring.Bootstrap(10000, 1).means(values[:, None])[:, 0]
    assert np.allclose(draws * 20, np.round(draws * 20))
    assert abs((draws == 0).mean() - (19 / 20) ** 20) < 0.02
    low, high = scoring.Bootstrap(10000, 1).interval(np.arange(50.0))
    half = 1.96 * np.arange(50.0).std() / np.sqrt(50)
    assert (low, high) == pytest.approx((24.5 - half, 24.5 + half), abs=0.3)


def test_the_plan_has_ten_thousand_resamples(project):
    from ophthastat.forecast_inputs import model_settings
    from ophthastat.risk_inputs import risk_settings

    assert model_settings(project)["bootstrap"]["resamples"] == 10000
    assert risk_settings(project)["bootstrap"]["resamples"] == 10000


def test_sign_flip_check_matches_all_possible_flips():
    d = np.array([0.9, 0.2, -0.3, 0.7, 0.4, 0.1, 0.6, -0.1])
    every = [abs(np.dot(s, d)) >= abs(d.sum()) - 1e-12 for s in itertools.product((-1, 1), repeat=len(d))]
    found = scoring.confirmatory_test(pd.Series(d), 100000, 3)["p_sign_flip"]
    assert found == pytest.approx(np.mean(every), abs=0.005)


def test_h1_contributes_its_larger_p_value():
    family = confirmatory.family({"H1": [one(p=0.001), one(p=0.04)], "H2": [one()], "H3": [one(r2=0.1, r2_low=0.06)]},
                                 DONE, THRESHOLDS)  # fmt: skip
    assert family[0]["p"] == 0.04 and family[0]["p_holm"] == 0.04 and family[0]["significant"]
    family = confirmatory.family(
        {"H1": [one(p=0.001), one(p=1.0)]}, DONE | {"H2": "x", "H3": "x"}, THRESHOLDS
    )
    assert family[0]["p_holm"] == 1 and family[0]["conclusion"] == "not_shown"


@pytest.mark.parametrize(
    ("p", "adjusted"),
    [
        ([0.01, 0.02, 0.03], [0.03, 0.04, 0.04]),
        ([0.03, 0.01, 0.02], [0.04, 0.03, 0.04]),
        ([0.04, 0.04, 0.04], [0.12, 0.12, 0.12]),
        ([0.016, 0.6, 1.0], [0.048, 1.0, 1.0]),
        ([1.0, 1.0, 1.0], [1.0, 1.0, 1.0]),
    ],
)
def test_holm_by_hand(p, adjusted):
    assert confirmatory.holm(p) == pytest.approx(adjusted)


def test_holm_equals_closed_testing_and_refuses_a_missing_value():
    p = np.random.default_rng(1).beta(0.3, 3, (3000, 3))
    mine = np.array([confirmatory.holm(row) <= 0.05 for row in p])
    assert np.array_equal(mine, multiplicity.closed_testing(p)) and 0.1 < mine.mean() < 0.9
    with pytest.raises(ValueError, match="use 1"):
        confirmatory.holm([0.01, np.nan, 0.2])


def test_a_gain_in_the_wrong_direction_has_p_of_one(project):
    point, targets = forecasts(
        {"M0": [1, 1.1, 0.9], "M1": [2, 2.3, 2.1], "M3": [1.5, 1.7, 1.6]}, ["a:R", "b:R", "c:R"]
    )
    (worse, better), _ = confirmatory.score_h1(point, targets, project, RULE)
    assert worse["gain"] < 0 and worse["p"] == worse["p_sign_flip"] == 1 and better["p"] < 0.05


def test_a_hypothesis_that_cannot_be_evaluated_stays_in_the_family():
    status = DONE | {"H2": "not evaluable: M4_stan did not converge"}
    family = confirmatory.family(
        {"H1": [one(p=0.02)], "H3": [one(p=0.03, r2=0.1, r2_low=0.06)]}, status, THRESHOLDS
    )
    assert [h["p"] for h in family] == [0.02, 1, 0.03]
    assert [h["p_holm"] for h in family] == pytest.approx([0.06, 1, 0.06])  # three tests, not two
    none = confirmatory.family({}, dict.fromkeys(DONE, "not evaluable"), THRESHOLDS)
    assert all(h["p_holm"] == 1 and h["conclusion"] == "not_shown" for h in none)
    with pytest.raises(confirmatory.EvaluationError, match="status"):
        confirmatory.family({}, {"H1": "evaluated"}, THRESHOLDS)


@pytest.mark.parametrize(
    ("significant", "estimate", "low", "expected"),
    [
        (False, 9.0, 8.0, "not_shown"),
        (True, 0.09, 0.01, "too_small"),
        (True, 0.10, 0.05, "uncertain_size"),
        (True, 0.30, 0.11, "relevant"),
    ],
)
def test_wording_follows_the_table_of_the_plan(significant, estimate, low, expected):
    assert confirmatory.wording(significant, estimate, low, 0.10) == expected
    plan = (REPO / "docs/STATISTICAL_ANALYSIS_PLAN.md").read_text(encoding="utf-8")
    assert f"| {confirm_report.WORDING[expected]} |" in plan


def test_the_weaker_comparison_decides_the_size_of_h1():
    comparisons = [one(gain=0.9, low=0.8), one(gain=0.12, low=0.02)]
    assert confirmatory.practical_size("H1", comparisons) == (0.12, 0.02)
    assert confirmatory.practical_size("H3", [one(gain=9, r2=0.04, r2_low=0.01)]) == (0.04, 0.01)


def test_a_sign_flip_disagreement_is_flagged():
    values = {"H1": [one(p=0.049, flip=0.052)]}
    family = confirmatory.family(values, DONE | {"H2": "x", "H3": "x"}, THRESHOLDS)
    assert family[0]["sign_flip_agrees"]  # after Holm neither is significant
    values = {"H1": [one(p=0.016, flip=0.018)]}
    assert not confirmatory.family(values, DONE | {"H2": "x", "H3": "x"}, THRESHOLDS)[0]["sign_flip_agrees"]


def test_familywise_error_of_a_small_simulation_is_controlled():
    rule = {"seed": 5, "replicates": 4000, "patients": {"forecasting": 60, "risk": 40}}
    for name in ("all null, correlated hypotheses", "H1 null in one comparison only", "only H2 null"):
        row = multiplicity.simulate(name, "normal", rule, None, 1)
        assert row["within_limit"] and row["familywise_error"] < 0.05
    assert multiplicity.simulate("all null, none evaluable", "normal", rule, None, 1)["familywise_error"] == 0


def test_fast_p_values_equal_the_frozen_test():
    assert multiplicity.same_as_the_plan(np.random.default_rng(1), None, 80) < 1e-12


# The record and the report


def body(**changes):
    comparisons = {"H1": [one(), one()], "H2": [one()], "H3": [one(r2=0.1, r2_low=0.06, r2_high=0.2)]}
    return {
        "namespace": "synthetic", "run": "r", "finished_utc": "t", "commit": "c", "interval_note": "n",
        "cohorts": {"forecasting": [10, 12], "risk": [5, 6]},
        "hypotheses": confirmatory.family(comparisons, DONE, THRESHOLDS), "diagnostics": [],
    } | changes  # fmt: skip


def test_result_schema(project):
    confirm_report.validate(body(), project)
    json.dumps(body(), allow_nan=False)
    for change, message in (
        (lambda b: b.pop("commit"), "lacks"),
        (lambda b: b.update(boosting=1), "unknown fields"),
        (lambda b: b["hypotheses"].pop(), "length"),
        (lambda b: b["hypotheses"][0].update(p=1.2), "limits"),
        (lambda b: b["hypotheses"][0].update(significant=1), "type"),
        (lambda b: b["hypotheses"].reverse(), "order"),
    ):
        bad = copy.deepcopy(body())
        change(bad)
        with pytest.raises(confirm_report.SchemaMismatchError, match=message):
            confirm_report.validate(bad, project)


def test_report_has_every_required_column_and_marks_made_up_data():
    columns = ["Hypothesis", "Evaluated cohort", "Comparator", "Loss improvement", "95% interval", "Raw p", "Holm p",
               "Sign-flip check", "Useful size", "Statistical conclusion", "Practical interpretation", "Model status"]  # fmt: skip
    assert list(confirm_report.table(None)) == list(confirm_report.table(body())) == columns
    assert "REHEARSAL on made-up data" in confirm_report.render(body())
    unavailable = confirmatory.family({}, dict.fromkeys(DONE, "not evaluable: x"), THRESHOLDS)
    text = confirm_report.render(body(hypotheses=unavailable))
    assert text.count("not available") == 9 and "p = 1" in text


def test_the_committed_template_is_empty_and_current():
    text = (REPO / "docs/PROTECTED_RESULT_TEMPLATE.md").read_text(encoding="utf-8")
    assert text == confirm_report.render(None)
    rows = [line for line in text.split("## Interpretation")[0].splitlines() if line.startswith("| H")]
    assert len(rows) == 5 and all(row.count(confirm_report.BLANK) == 9 for row in rows[1:])
    assert "not evidence that the models perform equally" in text
