import numpy as np
import pandas as pd
import pytest
from scipy import integrate, stats

from ophthastat import scoring
from ophthastat.forecasting import ForecastTask, PopulationParameters, forecast_new_patients
from ophthastat.reference_model import NestedGaussian, covariances, fit_reml
from ophthastat.reliability import lines, residual_links, slope_reliability
from ophthastat.visit_timing import PREDICTORS, clustered_ols, timing_rows

VALUES = {
    "intercept_db": -6.0, "slope_db_per_year": -0.3, "residual_sd": 1.3, "patient_intercept_sd": 3.0,
    "patient_slope_sd": 0.25, "patient_correlation": 0.2, "eye_intercept_sd": 2.5, "eye_slope_sd": 0.2,
    "eye_correlation": 0.1,
}  # fmt: skip


def nested(patients=150, seed=3):
    rng = np.random.default_rng(seed)
    gp, ge = covariances(VALUES)
    rows = []
    for i in range(patients):
        u = rng.multivariate_normal([0, 0], gp)
        for eye in "RL":
            a, b = u + rng.multivariate_normal([0, 0], ge) + [-6.0, -0.3]
            t = np.r_[0, np.cumsum(rng.uniform(0.4, 1.8, rng.integers(3, 8)))]
            y = a + b * t + rng.normal(0, 1.3, len(t))
            rows += [(f"p{i}", f"p{i}:{eye}", *ty) for ty in zip(t, y, strict=True)]
    return pd.DataFrame(rows, columns=["patient_id", "eye_id", "t", "y"])


def test_reml_recovers_known_parameters_and_its_likelihood_is_right():
    d = nested()
    fit = fit_reml(d)
    assert abs(fit["slope_db_per_year"] + 0.3) < 3 * fit["slope_se"]
    assert abs(fit["residual_sd"] - 1.3) < 0.1
    # The same likelihood from one large multivariate normal.
    gp, ge = covariances(fit)
    x = np.column_stack([np.ones(len(d)), d.t])
    p, e = (d[c].to_numpy() for c in ("patient_id", "eye_id"))
    v = (p[:, None] == p) * (x @ gp @ x.T) + (e[:, None] == e) * (x @ ge @ x.T)
    v += fit["residual_sd"] ** 2 * np.eye(len(d))
    vi = np.linalg.inv(v)
    beta = np.linalg.solve(x.T @ vi @ x, x.T @ vi @ d.y)
    r = d.y - x @ beta
    dense = -0.5 * ((len(d) - 2) * np.log(2 * np.pi) + np.linalg.slogdet(v)[1]
                    + np.linalg.slogdet(x.T @ vi @ x)[1] + r @ vi @ r)  # fmt: skip
    assert fit["reml_log_likelihood"] == pytest.approx(dense, abs=1e-4)


def test_conditional_forecast_equals_the_joint_normal_formula():
    t, y, target = np.array([0.0, 1.1, 2.3]), np.array([-8.0, -7.0, -9.5]), 4.0
    history = pd.DataFrame({"patient_id": "uwhvf:1", "eye_id": "uwhvf:1:R", "t": t, "age_years": 60 + t,
                            "mtd_db": y, "psd_db": 2.0})  # fmt: skip
    marks = pd.DataFrame(
        {"patient_id": ["uwhvf:1"], "eye_id": ["uwhvf:1:R"], "landmark_t": [2.3], "target_t": [target]}
    )
    p = PopulationParameters(VALUES, frozenset({"uwhvf:2"}), "development")
    out = forecast_new_patients(NestedGaussian(), p, ForecastTask.build(history, marks)).iloc[0]
    g, z = sum(covariances(VALUES)), np.column_stack([np.ones(4), np.r_[t, target]])
    joint, mean = z @ g @ z.T + 1.69 * np.eye(4), z @ [-6.0, -0.3]
    w = np.linalg.solve(joint[:3, :3], joint[:3, 3])
    assert out.mean_db == pytest.approx(mean[3] + w @ (y - mean[:3]))
    assert out.sd_db == pytest.approx(np.sqrt(joint[3, 3] - w @ joint[:3, 3]))


def test_crps_matches_its_definition():
    y, m, s = -7.0, -5.0, 1.7
    value = integrate.quad(
        lambda x: (stats.norm.cdf(x, m, s) - (x >= y)) ** 2, -40, 30, points=[y], limit=200
    )[0]
    assert scoring.crps_normal(y, m, s) == pytest.approx(value, abs=1e-6)


def forecasts(shift):
    eyes = ["a:R", "a:L", "b:R"]
    return pd.DataFrame({"task": "min3", "model": "M3", "use": "own_eye", "eye_id": eyes,
                         "patient_id": ["a", "a", "b"], "mean": -5.0 + shift, "sd": 1.0,
                         "sd_with_beta": 1.1, "sd_own": np.nan, "df_own": np.nan})  # fmt: skip


TARGETS = pd.DataFrame({"task": "min3", "eye_id": ["a:R", "a:L", "b:R"], "y": [-5.0, -7.0, -8.0]})


def test_patients_count_equally_whatever_their_number_of_eyes():
    rows = scoring.losses(forecasts(0.0), TARGETS, [0.95])
    s = scoring.summarise(rows, scoring.Bootstrap(200, 1), [0.95])
    assert s["mae"] == pytest.approx(((0 + 2) / 2 + 3) / 2)  # not (0 + 2 + 3) / 3
    assert s["rmse"] == pytest.approx(np.sqrt(((0 + 4) / 2 + 9) / 2))
    assert s["coverage95"] == pytest.approx(0.25)


def test_models_scored_on_different_eyes_are_refused():
    other = forecasts(1.0).assign(model="M0")
    good = scoring.losses(pd.concat([forecasts(0.0), other]), TARGETS, [0.95])
    d = scoring.paired(good, ("M3", "own_eye"), ("M0", "own_eye"))
    assert d.to_dict() == pytest.approx({"a": 1.0, "b": 1.0})
    with pytest.raises(scoring.UnpairedError):
        scoring.losses(pd.concat([forecasts(0.0), other.iloc[:2]]), TARGETS, [0.95])
    with pytest.raises(scoring.UnpairedError):
        scoring.paired(
            good[~((good.model == "M0") & (good.eye_id == "b:R"))], ("M3", "own_eye"), ("M0", "own_eye")
        )


def test_joint_power_is_simulated_and_differs_from_single_power():
    rng = np.random.default_rng(1)
    z = rng.multivariate_normal([0, 0], [[0.36, 0.09], [0.09, 1.0]], 5000)
    rule = {
        "protected_patients": 323,
        "true_gain_db": 0.1,
        "alphas": {"unadjusted": 0.05},
        "trials": 20000,
        "seed": 1,
    }
    spread, power = scoring.h1_power(pd.Series(z[:, 0]), pd.Series(z[:, 1]), rule, 200)
    assert spread.estimate.to_numpy() == pytest.approx([0.6, 1.0, 0.15], abs=0.05)
    row = power[(power.method == "normal") & power.assumption.str.startswith("true")].iloc[0]
    assert row.power_vs_M0 == pytest.approx(0.85, abs=0.03) and row.power_vs_M1 == pytest.approx(
        0.43, abs=0.03
    )
    assert row.power_vs_M0 == pytest.approx(row.power_vs_M0_formula, abs=0.015)
    assert row.power_vs_M0 * row.power_vs_M1 - 0.02 < row.joint_power_H1 < row.power_vs_M1


def test_slopes_and_reliability():
    d = nested(5)
    got = lines(d).set_index("eye_id")
    for eye, part in d.groupby("eye_id"):
        assert got.slope[eye] == pytest.approx(np.polyfit(part.t, part.y, 1)[0])
        assert got.sxx[eye] == pytest.approx(((part.t - part.t.mean()) ** 2).sum())
    assert slope_reliability(0.3, 1.0, 1 / 0.09) == pytest.approx(0.5)


def timing_exams(effect, patients=1500, seed=5):
    """The wait shrinks when the last field is worse, by ``effect`` per 5 dB."""
    rng, rows = np.random.default_rng(seed), []
    for i in range(patients):
        y, t, age = rng.uniform(-15, -3), 0.0, rng.uniform(40, 80)
        for k in range(rng.integers(3, 8)):
            rows.append((f"p{i}", f"p{i}:R", t, k + 1, age + t, y))
            t += np.exp(effect * y / 5 + rng.normal(0, 0.3))
            y += rng.normal(-0.2, 1)
    return pd.DataFrame(rows, columns=["patient_id", "eye_id", "t", "position", "age_years", "mtd_db"])


def test_visit_timing_model_finds_a_planted_effect_and_no_false_one():
    for effect in (0.2, 0.0):
        fit = clustered_ols(timing_rows(timing_exams(effect), 5.0), "log_wait", PREDICTORS).set_index("term")
        assert abs(fit.estimate["last_mtd"] - effect) < 3 * fit.se["last_mtd"]
        assert fit.se["last_mtd"] < 0.02


def test_visit_timing_predictors_do_not_look_ahead():
    d = timing_exams(0.2, 30)
    before = timing_rows(d, 5.0)
    final = ~d.duplicated("eye_id", keep="last")
    after = timing_rows(d.assign(mtd_db=d.mtd_db.where(~final, -30.0), t=d.t + final * 5.0), 5.0)
    known = before.returned == 1
    pd.testing.assert_frame_equal(before.loc[known, PREDICTORS], after.loc[known, PREDICTORS])


def test_clustered_errors_match_a_direct_calculation():
    d = pd.DataFrame({"patient_id": list("aabbccdd"), "eye_id": list("abcdefgh"), "x": np.arange(8.0) % 3,
                      "y": [1.0, 2, 0, 4, 3, 3, 1, 5]})  # fmt: skip
    out = clustered_ols(d, "y", ["x"]).set_index("term")
    x = np.column_stack([np.ones(8), d.x])
    b = np.linalg.lstsq(x, d.y, rcond=None)[0]
    r, bread = d.y.to_numpy() - x @ b, np.linalg.inv(x.T @ x)
    meat = sum(np.outer(s, s) for s in (x[i : i + 2].T @ r[i : i + 2] for i in range(0, 8, 2)))
    v = bread @ meat @ bread * (4 / 3) * (7 / 6)
    assert out.estimate["x"] == pytest.approx(b[1]) and out.se["x"] == pytest.approx(np.sqrt(v[1, 1]))


def test_shared_visit_effects_are_detected_only_when_present():
    rng, p = np.random.default_rng(2), pd.Series(VALUES)
    gp, ge = covariances(VALUES)
    for shared in (0.0, 1.0):
        rows = []
        for i in range(250):
            t, u = np.arange(6) * 0.9, rng.multivariate_normal([0, 0], gp)
            visit = rng.normal(0, shared, 6)
            for eye in "RL":
                a, b = u + rng.multivariate_normal([0, 0], ge) + [-6.0, -0.3]
                y = a + b * t + visit + rng.normal(0, 1.3, 6)
                rows += [(f"p{i}", f"p{i}:{eye}", s, 60 + s, v) for s, v in zip(t, y, strict=True)]
        d = pd.DataFrame(rows, columns=["patient_id", "eye_id", "t", "age_years", "y"])
        same_day = residual_links(d, p, 1, 20).iloc[0]
        assert same_day.pairs == 1500
        assert (same_day.observed_spearman > same_day.expected_high + 0.1) == (shared > 0)
