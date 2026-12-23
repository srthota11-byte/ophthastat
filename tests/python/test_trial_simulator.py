"""The trial simulator against exact answers, slow reference code and deliberately wrong versions."""

import copy

import numpy as np
import pytest
from scipy import stats

from conftest import REPO
from ophthastat import phase6a
from ophthastat import trial_analysis as analysis
from ophthastat import trial_data as data
from ophthastat import trial_theory as theory
from ophthastat import trial_validation as validation

SETTINGS = data.load_settings(REPO)
SCENARIOS = list(SETTINGS["scenarios"])


def streams(name, per_arm, replicates, first=0):
    return [data.stream(99, "validation", name, per_arm, r) for r in range(first, first + replicates)]


def simulate(name, per_arm, replicates, spec=None):
    return data.simulate(spec or data.resolve(SETTINGS, name), per_arm, streams(name, per_arm, replicates))


# Settings ----------------------------------------------------------------------------------------


def test_the_base_case_is_the_one_in_the_analysis_plan():
    base = data.resolve(SETTINGS, "base")
    assert base["slopes"] == {"shape": "exponential", "mean": -0.377}
    assert base["noise"]["sd"] == 0.94
    assert len(base["times"]) == 9 and max(base["times"]) == 2
    assert np.allclose(np.diff(base["times"]), 0.25)
    assert base["effect"]["size"] == 0.30
    assert base["missing"] == {"dropout": 0.10, "mechanism": "random"}
    run = SETTINGS["run"]
    assert (run["type_i_replicates"], run["power_replicates"], run["type_i_band"]) == (
        10000,
        2000,
        [0.045, 0.055],
    )


def test_observational_values_match_the_phase_2_export():
    import json

    p = json.loads((REPO / "results/phase2/trial_simulation_parameters.json").read_text())["parameters"]
    family = SETTINGS["families"]["uwhvf"]
    assert family["slopes"]["mean"] == pytest.approx(p["slope_db_per_year"]["estimate"], abs=0.001)
    sd = np.hypot(p["patient_slope_sd"]["estimate"], p["eye_slope_sd"]["estimate"])
    assert family["slopes"]["sd"] == pytest.approx(sd, abs=0.001)
    assert family["noise"]["sd"] == pytest.approx(p["residual_sd"]["estimate"], abs=0.002)


@pytest.mark.parametrize("name", SCENARIOS)
def test_every_scenario_generates_finite_trials(name):
    trial = simulate(name, 30, 2)
    assert np.isfinite(trial.y).all()
    assert trial.seen[..., 0].all()
    assert (trial.baseline <= -3).all() and (trial.baseline >= -18).all()


# Random numbers ----------------------------------------------------------------------------------


def test_scenarios_have_different_keys():
    names = [*SCENARIOS, *SETTINGS["structure_function"]]
    assert len({data.scenario_key(n) for n in names}) == len(names)


def test_a_replicate_does_not_depend_on_its_block():
    spec = data.resolve(SETTINGS, "combined_adverse")
    together = data.simulate(spec, 20, streams("x", 20, 6))
    alone = data.simulate(spec, 20, streams("x", 20, 1, first=4))
    assert np.array_equal(together.y[4], alone.y[0])
    assert np.array_equal(together.seen[4], alone.seen[0])


def test_streams_differ_by_purpose_size_and_replicate():
    first = [data.stream(1, *key).random() for key in (
        ("type_i", "base", 10, 0), ("recheck", "base", 10, 0), ("type_i", "base", 11, 0),
        ("type_i", "base", 10, 1), ("type_i", "noise_150", 10, 0))]  # fmt: skip
    assert len(set(first)) == 5


# Treatment effects -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "name", ["base", "effect_responders", "effect_delayed", "slopes_gaussian", "event_surgery"]
)
def test_the_null_treats_both_arms_alike(name):
    spec = data.without_effect(data.resolve(SETTINGS, name))
    trial = simulate(name, 25, 3, spec)
    other = copy.deepcopy(spec)
    other["effect"] = {"size": 0.0, "form": spec["effect"]["form"], "onset_years": 1.7}
    assert np.array_equal(trial.y, simulate(name, 25, 3, other).y)
    assert data.true_difference(spec) == 0
    # The treated half would be the same if its patients had been controls.
    spec["effect"]["size"] = 0.5
    changed = simulate(name, 25, 3, spec)
    assert np.array_equal(trial.y[:, :25], changed.y[:, :25])
    assert not np.array_equal(trial.y[:, 25:], changed.y[:, 25:])


@pytest.mark.parametrize("form", ["proportional", "shift", "responders"])
def test_an_effect_never_makes_a_patient_worse(form):
    spec = data.resolve(SETTINGS, "slopes_gaussian")
    spec["effect"] = {"size": 0.3, "form": form, "onset_years": 0.0}
    slope = np.linspace(-3, 3, 61)
    for responder in (0.0, 1.0):
        gain = data.benefit(slope, spec, responder)
        assert (gain >= 0).all()
        if form != "shift":
            assert (gain[slope >= 0] == 0).all()
    naive = slope * (1 - 0.3)  # the mistake this guards against
    assert (naive[slope > 0] < slope[slope > 0]).all()


def test_all_effect_forms_have_the_same_mean_difference():
    for name in ("base", "effect_responders", "slopes_gaussian", "slopes_loggamma", "slopes_cv_050"):
        assert data.true_difference(data.resolve(SETTINGS, name)) == pytest.approx(0.3 * 0.377)


def test_delayed_onset_has_the_projected_slope():
    t = np.linspace(0, 2, 200001)
    late = np.maximum(t - 0.5, 0)
    wanted = 0.3 * 0.377 * np.sum((t - 1) * late) / np.sum((t - 1) ** 2)
    assert data.true_difference(data.resolve(SETTINGS, "effect_delayed")) == pytest.approx(wanted, rel=0.01)


def test_the_course_after_stopping_and_after_surgery():
    t = np.array([0, 1.0, 2.0])
    assert data.course(t, -1.0, 0.3, stop=1.0) == pytest.approx([0, -0.7, -1.7])
    assert data.course(t, -1.0, 0.0, surgery=1.0, slowing=0.5) == pytest.approx([0, -1.0, -1.5])


# Data-generating mechanisms ----------------------------------------------------------------------


def test_recovery_of_the_settings():
    d = validation.recovery(SETTINGS, 5, per_arm=1000, replicates=20)
    worst = ((d.found - d.setting).abs() / d.mcse).max()
    assert worst < 4, d.assign(z=(d.found - d.setting) / d.mcse).sort_values("z")


def test_recovery_catches_a_wrong_noise_size(monkeypatch):
    right = data.noise_sd
    monkeypatch.setattr(data, "noise_sd", lambda md, spec: right(md, spec) ** 2)  # variance used as an SD
    d = validation.recovery(SETTINGS, 5, per_arm=500, replicates=10)
    assert not d[d.quantity == "noise SD (dB)"].within_3_mcse.all()


def test_severity_noise_uses_the_true_level_only():
    spec = data.without_effect(data.resolve(SETTINGS, "noise_severity"))
    spec["slopes"], spec["missing"] = {"shape": "gaussian", "mean": 0.0, "sd": 0.0}, {"dropout": 0.0}
    trial = simulate("severity", 4000, 5, spec)
    noise, level = (trial.y - trial.baseline[..., None])[:, :, 0], trial.baseline[..., 0]
    for low, high in ((-6, -3), (-18, -12)):
        part = noise[(level > low) & (level < high)]
        assert abs(part.mean()) < 4 * part.std() / np.sqrt(part.size)  # no pull towards either side
    assert noise[level < -12].std() > 1.5 * noise[level > -5].std()


def test_dropout_is_monotone_and_latent_dropout_removes_fast_progressors():
    trial = simulate("missing_latent_20", 3000, 4)
    assert (trial.seen[..., 1:] <= trial.seen[..., :-1]).all()
    gone = ~trial.seen[..., -1]
    assert trial.true_slope[..., 0][gone].mean() < trial.true_slope[..., 0][~gone].mean() - 0.15
    random = simulate("missing_random_20", 3000, 4)
    gone = ~random.seen[..., -1]
    assert abs(random.true_slope[..., 0][gone].mean() - random.true_slope[..., 0][~gone].mean()) < 0.03


# Analysis methods --------------------------------------------------------------------------------


def test_two_stage_equals_a_line_per_patient_and_welch():
    trial = simulate("missing_random_20", 30, 3)
    fit = analysis.two_stage(trial.t, trial.y[:, :, 0], trial.seen)
    for r in range(3):
        slopes = [np.polyfit(trial.t[s], y[s], 1)[0] if s.sum() >= 3 else np.nan
                  for y, s in zip(trial.y[r, :, 0], trial.seen[r], strict=True)]  # fmt: skip
        a, b = np.array(slopes[:30]), np.array(slopes[30:])
        check = stats.ttest_ind(b, a, equal_var=False, nan_policy="omit")
        assert fit.p[r] == pytest.approx(check.pvalue, rel=1e-9)
        assert fit.unused[r] == np.isnan(slopes).sum()


def dense_reml(theta, t, y, seen):
    """REML likelihood from full covariance matrices, one patient at a time."""
    half = len(y) // 2
    a, b, yy, logdet = np.zeros((4, 4)), np.zeros(4), 0.0, 0.0
    g = np.array([[theta[1], theta[2]], [theta[2], theta[3]]])
    for i, on in enumerate(seen):
        ti = (t if t.ndim == 1 else t[i])[on]
        z = np.column_stack([np.ones(len(ti)), ti])
        x = np.column_stack([z, z * (i >= half)])
        v = z @ g @ z.T + theta[0] * np.eye(len(ti))
        inverse = np.linalg.inv(v)
        a, b = a + x.T @ inverse @ x, b + x.T @ inverse @ y[i][on]
        yy, logdet = yy + y[i][on] @ inverse @ y[i][on], logdet + np.linalg.slogdet(v)[1]
    beta = np.linalg.solve(a, b)
    return -0.5 * (logdet + np.linalg.slogdet(a)[1] + yy - b @ beta), beta, np.linalg.inv(a)


@pytest.mark.parametrize("name", ["missing_random_20", "missing_intermittent", "visits_windows"])
def test_mixed_model_matches_a_dense_calculation(name):
    trial = simulate(name, 40, 2)
    y = trial.y[:, :, 0]
    fit = analysis.mixed_model(trial.t, y, trial.seen)
    groups = analysis.grouped(trial.t, trial.seen, analysis.sums(trial.t, y, trial.seen))
    for r in range(2):
        t = trial.t if trial.t.ndim == 1 else trial.t[r]
        top, beta, cov = dense_reml(fit.theta[r], t, y[r], trial.seen[r])
        assert analysis.reml(groups, fit.theta)[r] == pytest.approx(top, rel=1e-9)
        assert fit.estimate[r] == pytest.approx(beta[3], rel=1e-7)
        assert fit.se[r] == pytest.approx(np.sqrt(cov[3, 3]), rel=1e-7)
        for change in np.array([[0.02, 0, 0, 0], [0, 0.2, 0, 0], [0, 0, 0.02, 0], [0, 0, 0, 0.01]]):
            for sign in (1, -1):
                assert dense_reml(fit.theta[r] + sign * change, t, y[r], trial.seen[r])[0] < top


def test_mixed_model_equals_the_t_test_in_complete_data():
    trial = simulate("missing_none", 50, 20)
    y = trial.y[:, :, 0]
    mixed, simple = (f(trial.t, y, trial.seen) for f in (analysis.mixed_model, analysis.two_stage))
    inside = ~mixed.singular
    assert mixed.estimate == pytest.approx(simple.estimate, rel=1e-7)
    assert mixed.df[inside] == pytest.approx(98, rel=1e-4)
    assert mixed.se[inside] == pytest.approx(simple.se[inside], rel=1e-5)


def test_boundary_fits_are_kept_and_counted():
    spec = data.resolve(SETTINGS, "uwhvf_annual")
    spec["slopes"]["sd"] = 0.0
    trial = simulate("boundary", 40, 40, spec)
    fit = analysis.mixed_model(trial.t, trial.y[:, :, 0], trial.seen)
    assert fit.singular.sum() > 5
    assert not fit.failed.any() and np.isfinite(fit.p).all()


def test_failed_fits_count_as_not_significant():
    fit = analysis.t_test(
        np.array([5.0, 5.0]), np.array([1.0, np.nan]), np.array([50.0, 50.0]), np.array([False] * 2)
    )
    row = phase6a._summary(fit, 5.0)
    assert (row["failed"], row["rejected"], row["covered"]) == (1, 1, 1)


def test_event_dates_match_a_plain_loop():
    spec = data.resolve(SETTINGS, "missing_random_20")
    spec["slopes"]["mean"] = -1.5
    trial = simulate("event", 40, 2, spec)
    found = analysis.progression_exam(trial.t, trial.y[:, :, 0], trial.seen)
    for r in range(2):
        for i in range(80):
            on, y = trial.seen[r, i], trial.y[r, i, 0]
            steep = [False, False]
            for k in range(3, on.sum() + 1):
                line = stats.linregress(trial.t[:k], y[:k])
                steep.append(line.slope < 0 and line.pvalue < 0.05)
            wanted = next((k for k in range(1, len(steep)) if steep[k] and steep[k - 1]), 9)
            assert found[r, i] == wanted


def test_log_rank_against_a_direct_calculation():
    event = np.array([[3, 9, 5, 9, 2, 9, 9, 4]])
    last = np.array([[8, 8, 8, 6, 8, 8, 3, 8]])
    fit = analysis.log_rank(event, last, 9)
    end, has = np.where(event[0] < 9, event[0], last[0]), event[0] < 9
    observed = expected = variance = 0
    for j in np.unique(end[has]):
        risk = end >= j
        n, n1, d = risk.sum(), risk[4:].sum(), ((end == j) & has).sum()
        observed += ((end == j) & has)[4:].sum()
        expected += d * n1 / n
        variance += d * n1 / n * (1 - n1 / n) * (n - d) / (n - 1)
    assert fit.p[0] == pytest.approx(2 * stats.norm.sf(abs(observed - expected) / np.sqrt(variance)))


def test_hochberg_decisions():
    p1, p2 = np.array([0.04, 0.02, 0.03, 0.2, np.nan]), np.array([0.05, 0.30, 0.06, 0.024, 0.01])
    first, second = analysis.hochberg(p1, p2)
    assert first.tolist() == [True, True, False, False, False]
    assert second.tolist() == [True, False, False, True, True]


def test_joint_test_matches_a_regression_form():
    rng = np.random.default_rng(3)
    x = rng.normal(size=(1, 30, 2)) + 0.4 * (np.arange(30) >= 15)[None, :, None]
    p = analysis.joint_test(x[..., 0], x[..., 1], np.ones((1, 30), bool))[0]
    arm = (np.arange(30) >= 15).astype(float)
    full = np.linalg.lstsq(np.column_stack([np.ones(30), x[0]]), arm, rcond=None)[1][0]
    f = ((arm - 0.5) @ (arm - 0.5) - full) / 2 / (full / 27)
    assert p == pytest.approx(stats.f.sf(f, 2, 27))


# Theory ------------------------------------------------------------------------------------------


def test_known_sample_sizes_and_the_plan_table():
    assert validation.known_sizes().agrees_within_1.all()
    # SAP section 13 used equal spread in both arms.
    for noise, schedule, wanted in ((1.0, "even_9_24", 458), (1.0, "clustered_9_24", 319),
                                    (1.97, "even_9_24", 1400), (1.97, "clustered_9_24", 863)):  # fmt: skip
        arm = 0.5 * 0.377**2 * (1 + 0.49) + noise**2 / theory.sxx(SETTINGS["schedules"][schedule])
        assert theory.per_arm_normal(arm, 0.1131, 0.8) == pytest.approx(wanted, rel=0.02)


def test_slope_variance_on_regular_and_irregular_visits():
    assert validation.slope_checks(4, replicates=50000).within_3_mcse.all()


def test_a_proportional_effect_narrows_the_treated_arm():
    base = data.resolve(SETTINGS, "base")
    assert theory.average_arm_variance(base) == pytest.approx(0.377**2 * (1 + 0.49) / 2, rel=2e-3)
    responders = data.resolve(SETTINGS, "effect_responders")
    halted = 0.7 * 2 * 0.377**2 - (0.7 * 0.377) ** 2
    assert theory.average_arm_variance(responders) == pytest.approx((0.377**2 + halted) / 2, rel=2e-3)


def test_simulated_power_matches_the_closed_form():
    cases = [i for i, c in enumerate(validation.CLOSED_FORM) if c[3] == 400][:4]
    blocks = [row for i in cases for row in validation.closed_form_block(SETTINGS, 8, i, 0, 1500)]
    d = validation.closed_form_table(SETTINGS, blocks)
    assert d.within_3_mcse.all(), d


def test_the_closed_form_check_catches_months_used_as_years(monkeypatch):
    right = data.course
    monkeypatch.setattr(data, "course", lambda t, slope, gain, *rest: right(t, slope, gain / 12, *rest))
    d = validation.closed_form_table(SETTINGS, validation.closed_form_block(SETTINGS, 8, 2, 0, 500))
    assert not d.within_3_mcse.any()


def test_published_detectable_differences_are_reproduced():
    cases = validation.proudfoot_cases(SETTINGS)
    d = validation.proudfoot_table(
        SETTINGS, [validation.proudfoot_block(SETTINGS, 1, i, 0, 40) for i in range(len(cases))]
    )
    detectable = d[d.what == "detectable difference"]
    assert len(detectable) == 12 and detectable.agrees_after_rounding.all()
    assert d[d.what == "patients per arm"].relative_difference.abs().max() < 0.03


# Deliberately wrong analyses must be visible ------------------------------------------------------


def false_positive_rate(method, name, per_arm=100, replicates=2000):
    spec = data.without_effect(data.resolve(SETTINGS, name))
    trial = simulate(f"null {name}", per_arm, replicates, spec)
    return (method(trial).p < 0.05).mean()


def test_wrong_analyses_inflate_type_i_error_and_right_ones_do_not():
    limit = 0.05 + 4 * np.sqrt(0.05 * 0.95 / 2000)
    assert (
        false_positive_rate(lambda x: analysis.pooled_regression(x.t, x.y[:, :, 0], x.seen), "base") > limit
    )
    assert (
        false_positive_rate(lambda x: analysis.eyes_as_patients(x.t, x.y, x.seen), "two_eyes_visit") > limit
    )
    for name in ("base", "two_eyes_visit"):
        for method in (analysis.two_stage, analysis.mixed_model):
            assert false_positive_rate(lambda x, m=method: m(x.t, x.y.mean(2), x.seen), name) < limit


# Sample-size search ------------------------------------------------------------------------------


def test_the_search_finds_a_known_size_and_admits_when_it_cannot():
    n = np.array([200, 300, 400, 500, 600, 800])
    power = np.array([theory.t_test_power(0.2, 1, k) for k in n])
    rng = np.random.default_rng(1)
    found = phase6a.solve_size(n, np.round(power * 20000), 20000, [0.8, 0.9], 200, rng)
    assert found[0.8][0] == pytest.approx(393, abs=6)
    assert found[0.8][1] < 393 < found[0.8][2]
    assert found[0.9][0] == pytest.approx(526, abs=8)
    small = phase6a.solve_size(n[:4], np.round(power[:4] * 20000), 20000, [0.9], 200, rng)
    assert small is None or small[0.9] is None


def test_wilson_interval():
    low, high = phase6a.wilson(50, 1000)
    assert (low, high) == pytest.approx((0.0381, 0.0653), abs=2e-4)


# Workers -----------------------------------------------------------------------------------------


def test_workers_do_not_change_results():
    import pandas as pd

    requests = [("power", "base", False, 40, 60, False),
                ("power", "missing_intermittent", False, 40, 60, False),
                ("type_i", "sf_correlated", True, 40, 60, True)]  # fmt: skip
    tables = []
    for workers in (1, 3):
        settings = copy.deepcopy(SETTINGS)
        settings["run"]["block"] = 20
        runner = phase6a.Runner(settings, workers)
        try:
            tables.append(runner.trials(requests)[0])
        finally:
            runner.close()
    pd.testing.assert_frame_equal(*tables, check_exact=True)
