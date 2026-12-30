"""The joint model against independent calculations. Invented numbers only."""

from pathlib import Path

import numpy as np
import pytest
from scipy import optimize, stats

from ophthastat import joint_data as data
from ophthastat import joint_model as jm
from ophthastat import joint_studies as studies
from ophthastat.forecasting import PatientLeakageError, TemporalLeakageError

ROOT = Path(__file__).parents[2]
SETTINGS = data.load_settings(ROOT)
FEW = {"one_eye": 12, "two_eyes": 9}


def cohort(name="moderate_shared_noise", people=FEW, seed=1, first=0):
    case = data.scenario(SETTINGS, name)
    return data.generate(SETTINGS, case, people, np.random.default_rng(seed), first)


def dense(c, p):
    """Mean and covariance of everything measured in one cohort, written out one pair at a time."""
    items = [
        (i, m, t, values[i, j])
        for i in range(len(c.patient))
        for m, values, times in ((0, c.field, c.field_t), (1, c.scan, c.scan_t))
        for j, t in enumerate(times)
        if np.isfinite(values[i, j])
    ]
    n = len(items)
    x, y, v = np.zeros((n, 4)), np.array([k[3] for k in items]), np.zeros((n, n))
    for a, (i, m, t, _) in enumerate(items):
        x[a, 2 * m : 2 * m + 2] = 1, t
        for b, (j, q, s, _) in enumerate(items):
            if c.patient[i] != c.patient[j]:
                continue
            latent = p.patient + (p.eye if i == j else 0)
            v[a, b] = np.array([1, t]) @ latent[2 * m : 2 * m + 2, 2 * q : 2 * q + 2] @ np.array([1, s])
            if i == j and t == s:
                v[a, b] += p.noise[m] * p.noise[q] * (1 if m == q else p.noise_link)
    return items, x, y, v


def test_likelihood_equals_a_direct_calculation():
    c, _ = cohort()
    c = data.shorten(c, [3, 5], np.random.default_rng(3))
    problem = jm.Problem(c, True)
    rng, values = np.random.default_rng(0), []
    for _ in range(2):
        theta = jm._start(4, True) + rng.normal(0, 0.1, 23)
        _, x, y, v = dense(c, problem.natural(theta))
        inverse = np.linalg.inv(v)
        m = x.T @ inverse @ x
        r = y - x @ np.linalg.solve(m, x.T @ inverse @ y)
        direct = 0.5 * (np.linalg.slogdet(v)[1] + np.linalg.slogdet(m)[1] + r @ inverse @ r)
        values.append((problem(theta)[0], direct))
    # Scaling the data adds the same constant at every parameter value.
    assert values[0][0] - values[1][0] == pytest.approx(values[0][1] - values[1][1], abs=1e-6)


def test_gradient_is_exact():
    c, _ = cohort()
    problem = jm.Problem(data.shorten(c, [4, 10], np.random.default_rng(2)), True)
    theta = jm._start(4, True) + np.random.default_rng(1).normal(0, 0.05, 23)
    numeric = optimize.approx_fprime(theta, lambda x: problem(x)[0], 1e-6)
    np.testing.assert_allclose(problem(theta)[1], numeric, rtol=1e-3, atol=1e-2)


@pytest.mark.parametrize("schedule", ["same", "thinned"])
def test_forecast_equals_the_normal_conditional_distribution(schedule):
    c, _ = cohort(people={"one_eye": 1, "two_eyes": 1})
    p = data.truth_parameters(data.scenario(SETTINGS, "moderate_shared_noise"))
    h = c.until(2.0)
    if schedule == "thinned":
        h = h.keep([1, 4], [2, 4, 5])
    f = jm.forecast(p, h, 2.0, [3.5])
    items, x, y, v = dense(h, p)
    for i in range(3):
        cross = np.array(
            [
                (c.patient[i] == c.patient[j])
                * (
                    np.array([1, 3.5])
                    @ (p.patient + (p.eye if i == j else 0))[:2, 2 * m : 2 * m + 2]
                    @ np.array([1, t])
                )
                for j, m, t, _ in items
            ]
        )
        w = np.linalg.solve(v, cross)
        assert f.mean[i, 0] == pytest.approx(p.beta[:2] @ [1, 3.5] + w @ (y - x @ p.beta))
        prior = np.array([1, 3.5]) @ p.total[:2, :2] @ np.array([1, 3.5]) + p.noise[0] ** 2
        assert f.sd[i, 0] ** 2 == pytest.approx(prior - w @ cross)


def test_without_a_link_the_joint_model_is_the_field_model():
    c, _ = cohort("none")
    p = data.truth_parameters(data.scenario(SETTINGS, "none"))
    h = c.until(2.0)
    b, joint = (jm.forecast(q, h, 2.0, [3.5]) for q in (p.fields_only(), p))
    np.testing.assert_allclose(b.mean, joint.mean)
    np.testing.assert_allclose(b.sd, joint.sd)


def test_cross_modality_covariance_is_built_as_stated():
    case = data.scenario(SETTINGS, "moderate_levels")
    p = data.truth_parameters(case)
    q = jm.quantities(p)
    assert q["rate_link"] == pytest.approx(0.4) and q["level_link"] == pytest.approx(0.5)
    assert q["field_rate_sd"] == pytest.approx(0.35) and q["scan_rate_sd"] == pytest.approx(0.85)
    np.testing.assert_allclose(p.patient, p.eye)
    with pytest.raises(ValueError):
        data.truth_parameters(case | {"rate_link": 0.99})


def test_generated_data_have_the_stated_moments():
    people = {"one_eye": 0, "two_eyes": 20000}
    case = data.scenario(SETTINGS, "moderate_lasting_noise")
    c, truth = data.generate(SETTINGS, case, people, np.random.default_rng(5))
    assert np.corrcoef(truth.field_rate, truth.scan_rate)[0, 1] == pytest.approx(0.4, abs=0.015)
    assert np.corrcoef(truth.field_rate[::2], truth.field_rate[1::2])[0, 1] == pytest.approx(0.5, abs=0.02)
    assert truth.field_rate.std() == pytest.approx(0.35, abs=0.005)
    e = c.field - truth.field
    assert e.std() == pytest.approx(1.0, abs=0.01)
    assert np.corrcoef(e[:, 0], e[:, 2])[0, 1] == pytest.approx(0.5, abs=0.015)
    skewed = data.scenario(SETTINGS, "moderate_skewed")
    _, truth = data.generate(SETTINGS, skewed, people, np.random.default_rng(5))
    assert stats.skew(truth.field_rate) < -1
    assert truth.field_rate.std() == pytest.approx(0.35, abs=0.01)
    assert np.corrcoef(truth.field_rate, truth.scan_rate)[0, 1] == pytest.approx(0.4, abs=0.03)


@pytest.mark.parametrize("name", ["none", "strong"])
def test_parameters_are_recovered(name):
    c, _ = cohort(name, {"one_eye": 1000, "two_eyes": 1000}, seed=8)
    f = jm.fit(c, True)
    assert f.converged and not f.singular
    known = jm.quantities(data.truth_parameters(data.scenario(SETTINGS, name)))
    for k, (value, low, high) in jm.intervals(f).items():
        assert low < value < high, k
        assert abs(value - known[k]) < 2.2 * (high - low) / 2, k  # more than four standard errors


def test_a_later_start_that_converges_at_the_same_optimum_is_kept(monkeypatch):
    """Rounding can stop the first start just short of the limit, on some processors only."""
    c, _ = cohort("moderate", {"one_eye": 60, "two_eyes": 40})
    minimize, sizes = jm.optimize.minimize, iter([2e-3, 5e-4])

    def stalls_once(*args, **kwargs):
        done = minimize(*args, **kwargs)
        done.jac = np.full_like(done.jac, next(sizes))
        return done

    monkeypatch.setattr(jm.optimize, "minimize", stalls_once)
    f = jm.fit(c, False)
    assert f.converged and f.gradient == 5e-4


def test_units_do_not_change_the_fit():
    c, _ = cohort("moderate", {"one_eye": 60, "two_eyes": 40})
    metres = jm.replace(c, scan=c.scan / 1000)
    a, b = (jm.quantities(jm.fit(x, True).parameters) for x in (c, metres))
    assert a["rate_link"] == pytest.approx(b["rate_link"], abs=1e-3)
    assert a["scan_rate_mean"] == pytest.approx(1000 * b["scan_rate_mean"], rel=1e-3)
    assert a["field_rate_mean"] == pytest.approx(b["field_rate_mean"], abs=1e-4)


def test_a_field_after_the_landmark_is_refused_and_changes_nothing():
    c, _ = cohort()
    p = data.truth_parameters(data.scenario(SETTINGS, "moderate"))
    with pytest.raises(TemporalLeakageError):
        jm.forecast(p, c, 2.0, [3.5])
    with pytest.raises(TemporalLeakageError):
        jm.forecast(p, jm.replace(c.until(2.0), scan=c.scan), 2.0, [3.5])
    with pytest.raises(TemporalLeakageError):
        jm.forecast_lines(1.0, c, 2.0, [3.5])
    with pytest.raises(TemporalLeakageError):
        jm.forecast(p, c.until(2.0), 2.0, [2.0])
    changed = jm.replace(
        c, field=np.where(c.field_t > 2, 99.0, c.field), scan=np.where(c.scan_t > 2, 0, c.scan)
    )
    a, b = (jm.forecast(p, x.until(2.0), 2.0, [3.5]) for x in (c, changed))
    np.testing.assert_array_equal(a.mean, b.mean)


def test_training_people_cannot_be_forecast():
    c, _ = cohort()
    p = jm.fit(c, False).parameters
    with pytest.raises(PatientLeakageError):
        jm.forecast(p, c.until(2.0), 2.0, [3.5])


def test_both_eyes_stay_in_one_fold():
    c, _ = cohort(people={"one_eye": 66, "two_eyes": 48})
    fold = data.folds(c.patient, 5, np.random.default_rng(1))
    assert all(len(set(fold[c.patient == p])) == 1 for p in set(c.patient))
    assert set(fold) == set(range(5))


def test_broken_link_keeps_every_scan_and_the_pairs_of_eyes():
    c, _ = cohort()
    d = data.break_link(c, np.random.default_rng(4))
    np.testing.assert_array_equal(d.field, c.field)
    assert not np.array_equal(d.scan, c.scan)
    np.testing.assert_array_equal(np.sort(d.scan, axis=0), np.sort(c.scan, axis=0))
    pairs = {tuple(c.scan[c.patient == p, 0]) for p in set(c.patient)}
    assert {tuple(d.scan[d.patient == p, 0]) for p in set(d.patient)} == pairs


def test_every_model_is_scored_on_the_same_fields():
    training, _ = cohort(people={"one_eye": 30, "two_eyes": 20})
    test, truth = cohort(seed=2, first=1000)
    done = studies.evaluate(SETTINGS, studies.fit_all(training), test, truth)
    assert len(done) == 4 * 3
    for d in done:
        measured = {k: v.shape for k, v in d["scores"].items()}
        assert set(measured.values()) == {(len(test.patient), 2)}
        assert np.isfinite(d["scores"]["absolute"]).all()
    holes = jm.replace(test, field=test.field.copy())
    holes.field[0, 5] = np.nan
    with pytest.raises(studies.UnequalOutcomesError):
        studies.evaluate(SETTINGS, studies.fit_all(training), holes, truth)


def test_people_count_equally():
    values, patient = np.array([1.0, 3.0, 10.0]), np.array([5, 5, 7])
    np.testing.assert_array_equal(studies.by_person(values, patient), [2.0, 10.0])


def test_best_possible_gain_is_zero_without_a_link_and_grows_with_it():
    gain = {}
    for name in ("none", "weak", "moderate", "strong"):
        d = studies.best_possible(SETTINGS, data.scenario(SETTINGS, name))
        b, c = (np.mean([r["expected_mae"] for r in d if r["model"] == m]) for m in ("B", "C"))
        gain[name] = b - c
    assert gain["none"] == pytest.approx(0, abs=1e-12)
    assert 0 < gain["weak"] < gain["moderate"] < gain["strong"]
    assert studies.best_possible(SETTINGS, data.scenario(SETTINGS, "moderate_skewed")) == []
