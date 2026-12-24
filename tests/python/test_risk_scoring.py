"""Scores against independent calculations, and benchmarks against leakage."""

import numpy as np
import pandas as pd
import pytest
from scipy import optimize
from sklearn import metrics

from conftest import REPO
from ophthastat import phase5_tables as tables
from ophthastat import risk_benchmarks as bench
from ophthastat import risk_scoring as score
from ophthastat import risk_synthetic as synthetic
from ophthastat.config import Project
from ophthastat.risk_inputs import risk_settings, swap_outcomes

SETTINGS = risk_settings(Project.load(REPO))
SHORT = ["age", "mtd", "psd"]


@pytest.fixture(scope="module")
def data():
    d = synthetic.simulate(SETTINGS, "strong", 1, synthetic.truth(SETTINGS, "strong"))
    return d[d.set == "train"].reset_index(drop=True)


@pytest.fixture(scope="module")
def predicted(data):
    return bench.cross_validate(data, SETTINGS)


def test_continuous_scores_match_a_plain_loop_over_patients(data):
    d = data.assign(p=data.true_mean + 0.1, c=-0.1)
    boot = score.Resampler(d.patient_id, 200, 1)
    got = {k: v[0] for k, v in score.continuous(d.y, d.p, d.c, boot, np.full(len(d), 0.7), [0.8]).items()}
    model, base, inside = [], [], []
    for _, eyes in d.groupby("patient_id"):
        model.append(np.mean([(a - b) ** 2 for a, b in zip(eyes.p, eyes.y, strict=True)]))
        base.append(np.mean([(a - b) ** 2 for a, b in zip(eyes.c, eyes.y, strict=True)]))
        inside.append(np.mean(abs(eyes.p - eyes.y) <= 1.2815515655 * 0.7))
    assert got["mse"] == pytest.approx(np.mean(model))
    assert got["gain"] == pytest.approx(np.mean(base) - np.mean(model))
    assert got["r2"] == pytest.approx(1 - np.mean(model) / np.mean(base))
    assert got["coverage80"] == pytest.approx(np.mean(inside))
    slope, intercept = np.polyfit(d.p, d.y, 1, w=np.sqrt(bench.patient_weights(d.patient_id)))
    assert (got["calibration_slope"], got["calibration_intercept"]) == pytest.approx((slope, intercept))


def test_ranking_and_calibration_match_reference_implementations(data):
    risk = np.round(1 / (1 + np.exp(2 + 2 * data.true_mean)), 2)  # rounding makes ties
    w = bench.patient_weights(data.patient_id)
    auroc, average = score.ranking(data.fast, risk, w[None])[0]
    assert auroc == pytest.approx(metrics.roc_auc_score(data.fast, risk, sample_weight=w))
    assert average == pytest.approx(metrics.average_precision_score(data.fast, risk, sample_weight=w))
    x, z = np.log(risk / (1 - risk)), data.fast.to_numpy(float)

    def deviance(b):
        eta = b[0] + b[1] * x
        return np.sum(w * (np.logaddexp(0, eta) - z * eta))

    level, slope = score.recalibrate(data.fast, risk, w[None])[0]
    assert slope == pytest.approx(optimize.minimize(deviance, [0, 1], tol=1e-10).x[1], abs=1e-4)
    alone = optimize.minimize_scalar(lambda a: deviance([a, 1]), bounds=(-5, 5), method="bounded")
    assert level == pytest.approx(alone.x, abs=1e-4)


def test_perfect_probabilities_are_calibrated():
    rng = np.random.default_rng(2)
    risk = rng.beta(1, 6, 40_000)
    level, slope = score.recalibrate(rng.random(40_000) < risk, risk, np.ones((1, 40_000)))[0]
    assert abs(level) < 0.05 and abs(slope - 1) < 0.05


def test_flags_and_net_benefit_by_hand():
    patients = ["a", "a", "b", "c"]
    event, risk = [True, False, True, False], [0.6, 0.6, 0.1, 0.3]  # patient-weighted: tp 1/6, fp 1/6 and 1/3
    boot = score.Resampler(patients, 10, 1)
    got = {k: v[0] for k, v in score.flagged(event, np.array(risk) >= 0.2, boot).items()}
    assert got == pytest.approx(
        {"flagged": 2 / 3, "sensitivity": 1 / 3, "specificity": 0, "ppv": 1 / 4, "npv": 0}
    )
    net = score.net_benefit(event, risk, 0.2, boot)
    assert net["model"][0] == pytest.approx(1 / 6 - 0.25 / 2)
    assert net["flag_all"][0] == pytest.approx(1 / 2 - 0.25 / 2)


def test_resampling_moves_whole_patients_and_widens_intervals_for_similar_eyes():
    patients = np.repeat([f"p{i}" for i in range(200)], 2)
    boot = score.Resampler(patients, 2000, 5)
    weights = boot.by_chunk(lambda w: w)
    assert (weights[:, ::2] == weights[:, 1::2]).all()  # the eyes of a pair always have equal weight
    assert (boot.counts.sum(axis=1) == 200).all()
    x = np.repeat(np.random.default_rng(1).normal(size=200), 2)
    clustered = boot.means(x)[1:].std()
    single = score.Resampler([f"e{i}" for i in range(400)], 2000, 5).means(x)[1:].std()
    assert clustered == pytest.approx(x[::2].std() / np.sqrt(200), rel=0.06)
    assert clustered / single == pytest.approx(np.sqrt(2), rel=0.08)


def test_the_two_calculations_of_the_training_mean_agree(data, predicted):
    base = tables.comparators(data).set_index("eye_id")
    p = predicted[0][predicted[0].model == "training_mean"].set_index("eye_id")
    np.testing.assert_allclose(p["mean"], base.base.loc[p.index])
    np.testing.assert_allclose(p.risk, base.base_risk.loc[p.index])
    one = data[data.fold == 3].index[0]
    train = data[data.fold != 3]
    assert base.base[data.eye_id[one]] == pytest.approx(train.groupby("patient_id").y.mean().mean())


def test_every_benchmark_predicts_every_eye_once(data, predicted):
    for _, p in predicted[0].groupby("model"):
        assert sorted(p.eye_id) == sorted(data.eye_id)


def test_held_out_outcomes_change_no_prediction_of_their_fold(data, predicted):
    changed = data.assign(y=data.y.mask(data.fold == 1, 50.0), fast=data.fast.mask(data.fold == 1, True))
    again = bench.cross_validate(changed, SETTINGS)[0]
    pd.testing.assert_frame_equal(again[again.fold == 1], predicted[0][predicted[0].fold == 1])
    assert not np.allclose(
        again[again.fold == 2]["mean"].dropna(), predicted[0][predicted[0].fold == 2]["mean"].dropna()
    )


def test_scaling_uses_training_rows_only():
    rng = np.random.default_rng(4)
    x, new = rng.normal(size=(80, 9)), rng.normal(size=(5, 9))
    y, w = x[:, 0] + rng.normal(size=80), np.ones(80)
    one = bench.ridge_paths(x, y, w, new, [10.0])
    far = bench.ridge_paths(x, y, w, np.vstack([new, 1e6 * np.ones(9)]), [10.0])
    np.testing.assert_allclose(far[:5], one)
    z = (x - x.mean(0)) / x.std(0)
    beta = np.linalg.solve(z.T @ z + 10 * np.eye(9), z.T @ (y - y.mean()))
    np.testing.assert_allclose(one[:, 0], y.mean() + (new - x.mean(0)) / x.std(0) @ beta)


def test_leaks_are_refused(data):
    train, held = data[data.fold > 1], data[data.fold == 1]
    blank = held.assign(y=np.nan, fast=np.nan)
    with pytest.raises(bench.LeakError, match="must be blank"):
        bench.fold_benchmarks(train, held, SETTINGS, [1, 1], ())
    with pytest.raises(bench.LeakError, match="both training and validation"):
        bench.fold_benchmarks(data, blank, SETTINGS, [1, 1], ())
    split = data.assign(fold=np.arange(len(data)) % 10 + 1)
    with pytest.raises(bench.LeakError, match="more than one fold"):
        bench.cross_validate(split, SETTINGS)


def test_inner_folds_keep_both_eyes_together(data):
    inner = bench.balanced_folds(data.patient_id, 5, np.random.default_rng(1))
    assert pd.Series(inner).groupby(data.patient_id).nunique().max() == 1
    assert set(inner) == set(range(5))


def test_models_must_cover_the_same_eyes(data, predicted):
    p = predicted[0][predicted[0].model == "ridge"]
    with pytest.raises(ValueError, match="does not cover every eye"):
        tables.joined(tables.comparators(data.astype({"run": str})), p.iloc[1:], SETTINGS)


def test_the_synthetic_truth_has_the_stated_strength():
    true = synthetic.truth(SETTINGS, "moderate")
    d = pd.concat([synthetic.simulate(SETTINGS, "moderate", r, true) for r in range(15)])
    assert np.cov(d.true_mean, d.true_slope)[0, 1] / d.true_slope.var() == pytest.approx(0.15, abs=0.03)
    x = np.column_stack([np.ones(len(d)), d[SHORT]])
    np.testing.assert_allclose(
        np.linalg.lstsq(x, d.true_slope, rcond=None)[0][1:], [true[k] for k in SHORT], atol=0.03
    )
    pairs = d[d.groupby(["run", "patient_id"]).eye_id.transform("size") == 2]
    assert np.corrcoef(pairs.true_slope.to_numpy().reshape(-1, 2).T)[0, 1] > 0.6
    assert d.groupby(["run", "patient_id"]).fold.nunique().max() == 1


def test_the_gate_needs_every_check():
    rule = SETTINGS["synthetic"]["gate"]
    recovery = pd.DataFrame(
        {"scenario": rule["linear"], "bias_in_mcse": 1.0, "coverage": 0.95, "data_sets": 9}
    )
    rows = [
        {"scenario": s, "model": "H3", "patients": p, "r2": -0.01, "r2_mcse": 0.001, "auroc": 0.48,
         "auroc_mcse": 0.001, "rejected": 0.01}
        for s in rule["no_signal"] for p in ("train", "new")
    ]  # fmt: skip
    performance = pd.DataFrame(rows)
    assert tables.gate(recovery, performance, SETTINGS)["passed"]
    assert not tables.gate(recovery.assign(coverage=0.9), performance, SETTINGS)["passed"]
    assert not tables.gate(recovery.assign(bias_in_mcse=-4.0), performance, SETTINGS)["passed"]
    for bad in ({"r2": 0.01}, {"auroc": 0.52}, {"rejected": 0.06}):
        assert not tables.gate(recovery, performance.assign(**bad), SETTINGS)["passed"]


def test_swapped_outcomes_leave_no_gain_although_the_real_ones_do(data):
    data = data.astype({"run": str})

    def r2(d):
        p = bench.cross_validate(d, SETTINGS, ("ridge",))[0]
        joined = tables.joined(tables.comparators(d), p[p.model == "ridge"], SETTINGS)
        return tables.one_run(joined)["r2"]

    assert r2(data) > 0.08
    null = [r2(swap_outcomes(data, np.random.default_rng(i))) for i in range(20)]
    assert np.mean(null) <= 3 * np.std(null, ddof=1) / np.sqrt(20)
