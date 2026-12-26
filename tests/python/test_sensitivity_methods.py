"""Phase 7's methods against known answers, and the rules that label each conclusion."""

from copy import copy
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml
from scipy import stats

from ophthastat import conclusions
from ophthastat import enrichment_sensitivity as enrich
from ophthastat import noise_model as nm
from ophthastat import rnfl_sensitivity as rnfl
from ophthastat import sensitivity_checks as checks
from ophthastat import trial_missing as trials
from ophthastat.enrichment_data import load_settings as phase6b_settings

ROOT = Path(__file__).parents[2]
SETTINGS = yaml.safe_load((ROOT / "config/sensitivity_scenarios.yaml").read_text(encoding="utf-8"))
TRUE = {
    "intercept_db": -7.0,
    "slope_db_per_year": -0.2,
    "patient_intercept_sd": 3.0,
    "patient_slope_sd": 0.4,
    "patient_correlation": 0.2,
    "eye_intercept_sd": 2.0,
    "eye_slope_sd": 0.2,
    "eye_correlation": 0.0,
    "residual_sd": 1.0,
}


def visits(patients=12, exams=6) -> pd.DataFrame:
    rows = [(p, f"{p}{e}", float(t), 60.0 + t) for p in range(patients) for e in "RL" for t in range(exams)]
    return pd.DataFrame(rows, columns=["patient_id", "eye_id", "t", "visit"])


def invented(patients=12, exams=6, seed=1, **more) -> pd.DataFrame:
    return nm.synthetic(np.random.default_rng(seed), visits(patients, exams), TRUE, **more)


# Noise model ---------------------------------------------------------------------------------------


def dense_reml(d, f) -> float:
    """Restricted log likelihood written out in full, up to a constant."""
    x, total = np.column_stack([np.ones(len(d)), d.t]), 0.0
    xvx, xvy, parts = np.zeros((2, 2)), np.zeros(2), []
    for _, rows in d.groupby("patient_id").groups.items():
        t, eye, y = d.t[rows].to_numpy(), d.eye_id[rows].to_numpy(), d.y[rows].to_numpy()
        z = x[d.index.get_indexer(rows)]
        same = eye[:, None] == eye
        v = z @ f.patient @ z.T + (z @ f.eye @ z.T) * same + f.sigma**2 * np.eye(len(t))
        w = np.linalg.inv(v)
        xvx, xvy = xvx + z.T @ w @ z, xvy + z.T @ w @ y
        parts.append((z, y, w, np.linalg.slogdet(v)[1]))
    beta = np.linalg.solve(xvx, xvy)
    for z, y, w, logdet in parts:
        e = y - z @ beta
        total -= 0.5 * (logdet + e @ w @ e)
    return total - 0.5 * np.linalg.slogdet(xvx)[1]


def test_the_fitted_model_maximises_the_full_restricted_likelihood():
    d = invented(30)
    f = nm.fit(d)
    best = dense_reml(d, f)
    for name, factor in (("sigma", 1.02), ("sigma", 0.98), ("patient", 1.1), ("patient", 0.9), ("eye", 1.1)):
        other = copy(f)
        setattr(other, name, getattr(f, name) * factor)
        assert dense_reml(d, other) <= best + 1e-6, name
    assert f.loglik - best == pytest.approx(nm.fit(d.assign(y=d.y + 3)).loglik - best, abs=1e-4)


def test_noise_that_grows_with_damage_is_recovered():
    kind = {"level_slopes": np.array([0.5, 0.4, -0.3]), "knots": (0.0, -6.0, -18.0, -30.0)}
    f = nm.fit(invented(500, 7, kind=kind), "level")
    ratio = nm.relative_sd([-1.0, -6.0, -15.0], f.noise, f.extra["level_slopes"])
    want = np.exp(nm.level_basis([-1.0, -6.0, -15.0], kind["knots"]) @ kind["level_slopes"])
    assert ratio == pytest.approx(want, rel=0.15)


def test_a_forecast_is_the_best_linear_prediction_from_the_history():
    f = nm.fit(invented(30))
    history = pd.DataFrame({"eye_id": "a", "t": [0.0, 1.0, 2.0], "y": [-5.0, -4.0, -6.0]})
    out = nm.forecast(f, pd.DataFrame({"eye_id": ["a"], "target_t": [3.0]}), history).iloc[0]
    z = np.column_stack([np.ones(4), [0.0, 1, 2, 3]])
    v = z @ (f.patient + f.eye) @ z.T + f.sigma**2 * np.eye(4)
    w = np.linalg.solve(v[:3, :3], v[:3, 3])
    assert out["mean"] == pytest.approx(z[3] @ f.beta + w @ (history.y - z[:3] @ f.beta))
    assert out["sd"] == pytest.approx(np.sqrt(v[3, 3] - w @ v[:3, 3]))


# Missing values ------------------------------------------------------------------------------------


def test_imputed_values_follow_the_model_given_what_was_seen():
    d = invented(2, 6, seed=4)
    seen, gone = d[d.t < 4].reset_index(drop=True), d[d.t >= 4].reset_index(drop=True)
    rng = np.random.default_rng(5)
    draws = np.array([checks.impute(rng, seen, gone, TRUE) for _ in range(6000)])
    p, e = checks.matrices(TRUE)
    both = pd.concat([seen, gone])
    who, eye, z = both.patient_id.to_numpy(), both.eye_id.to_numpy(), np.column_stack([np.ones(24), both.t])
    v = (z @ p @ z.T) * (who[:, None] == who) + (z @ e @ z.T) * (eye[:, None] == eye) + np.eye(24)
    mean, k = -7.0 - 0.2 * both.t.to_numpy(), len(seen)
    w = np.linalg.solve(v[:k, :k], v[:k, k:])
    expected = mean[k:] + w.T @ (seen.y.to_numpy() - mean[:k])
    spread = v[k:, k:] - w.T @ v[:k, k:]
    assert draws.mean(0) == pytest.approx(expected, abs=0.09)
    assert np.cov(draws.T) == pytest.approx(spread, abs=0.15)


def test_rubins_rules_on_a_worked_example():
    out = checks.rubin(np.array([1.0, 2.0, 3.0]), np.array([0.5, 0.5, 0.5]))
    assert out["estimate"] == 2.0
    assert out["se"] == pytest.approx(np.sqrt(0.5 + 4 / 3))
    df = 2 * (1 + 0.5 / (4 / 3)) ** 2
    assert out["high"] == pytest.approx(2 + stats.t.ppf(0.975, df) * out["se"])


# Visit timing ----------------------------------------------------------------------------------------


def test_cox_finds_the_maximum_of_the_partial_likelihood():
    rng = np.random.default_rng(2)
    z = rng.normal(size=(300, 2))
    wait = np.round(rng.exponential(np.exp(-z @ [0.5, -0.2])), 2) + 0.01  # with ties

    def loglik(b):
        r = z @ b
        return sum(r[i] - np.log(np.exp(r[wait >= wait[i]]).sum()) for i in range(300))

    beta, inverse, residual = checks.cox(z, wait)
    assert beta == pytest.approx([0.5, -0.2], abs=0.2)
    assert residual.sum(0) == pytest.approx([0, 0], abs=1e-6)
    for step in np.vstack([np.eye(2), -np.eye(2)]) * 0.02:
        assert loglik(beta + step) < loglik(beta)
        curve = 2 * (loglik(beta) - loglik(beta + step)) / 0.02**2
        k = int(np.flatnonzero(step)[0])
        assert curve == pytest.approx(np.linalg.inv(inverse)[k, k], rel=0.05)


def test_weights_are_cut_and_centred_and_equal_weights_change_nothing():
    w = checks.truncate(np.r_[np.ones(98), 100.0, 0.001], (0.01, 0.99))
    assert w.mean() == pytest.approx(1) and w.max() < 100
    assert checks.effective(np.ones(50)) == 50
    d = invented(20)
    one, two = checks.weighted_slopes(d, np.ones(len(d))), checks.weighted_slopes(d, np.full(len(d), 7.0))
    assert one["population line"][0] == pytest.approx(np.polyfit(d.t, d.y, 1)[0])
    for k in one:
        assert one[k] == pytest.approx(two[k])


# One eye ----------------------------------------------------------------------------------------------


def test_the_random_eye_depends_on_no_outcome():
    d = invented(200)
    a = checks.chosen_eyes(d, 7, 0)
    assert a == checks.chosen_eyes(d.assign(y=0.0).sample(frac=1, random_state=1), 7, 0)
    assert len(a) == 200 and a != checks.chosen_eyes(d, 7, 1)
    assert {e[:-1] for e in a} == {str(p) for p in range(200)}
    assert 60 < sum(e.endswith("R") for e in a) < 140


# RNFL ---------------------------------------------------------------------------------------------------


def test_simex_reads_a_quadratic_at_no_error():
    steps = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    assert rnfl.extrapolate(steps, 3 + 2 * steps - steps**2) == pytest.approx(0.0)


def test_the_three_true_associations_are_linked_as_in_phase_4a():
    base = SETTINGS["rnfl"]["base"]
    t = rnfl.truth(base)
    assert t["b3"] == pytest.approx(t["beta_star"] + t["gamma"] * base["b1"])
    assert t["b3"] < t["later"] < t["beta_star"]  # a negative link hides part of the association
    assert rnfl.truth(base | {"correlation": 0.0})["later"] == pytest.approx(base["beta_star"])


# Trials ------------------------------------------------------------------------------------------------


def test_full_attendance_gives_equal_weights_and_the_plain_answer():
    rng = np.random.default_rng(3)
    t = np.array([0.0, 6, 12, 18, 24]) / 12
    y = rng.normal(size=(4, 60, 5))
    seen = np.ones(y.shape, bool)
    w, failed = trials.attendance_weights(t, y, seen, (0.01, 0.99))
    assert not failed.any() and w == pytest.approx(np.ones(w.shape))
    fit = trials.weighted_lines(t, y, w, failed)
    slope = [np.polyfit(np.tile(t, 30), y[0, half].ravel(), 1)[0] for half in (slice(0, 30), slice(30, 60))]
    assert fit.estimate[0] == pytest.approx(slope[1] - slope[0])


def test_an_assumed_decline_after_leaving_moves_only_those_who_left():
    t = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    seen = np.array([[[1, 1, 1, 1, 1], [1, 0, 0, 0, 0], [1, 1, 1, 0, 0]]], bool)
    k = trials.after_leaving(t, seen)[0]
    assert k[0] == pytest.approx(0, abs=1e-12) and k[1] == pytest.approx(1)
    assert 0 < k[2] < 1


# Enrichment ----------------------------------------------------------------------------------------------


def test_correcting_for_noise_never_lowers_the_accuracy():
    assert enrich.latent(0.03819, 0.454) == pytest.approx(0.0841, abs=1e-3)
    assert enrich.latent(0.5, 0.25) == 1.0
    before = phase6b_settings(ROOT)
    enrich.settings_with(before, SETTINGS)
    assert before == phase6b_settings(ROOT), "Phase 6B's settings were changed"


# Labels -----------------------------------------------------------------------------------------------------


def label(kind, rows, threshold=None):
    columns = ["estimate", "low", "high", "status", "counts", "holds"]
    default = {"status": "sap", "counts": True, "holds": None}
    d = pd.DataFrame([default | dict(zip(columns, r, strict=False)) for r in rows], columns=columns)
    return conclusions.classify(kind, threshold, d)[0]


@pytest.mark.parametrize(
    ("kind", "rows", "threshold", "expected"),
    [
        ("gain", [(0.2, 0.1, 0.3), (0.3, 0.2, 0.4)], 0.1, "robust"),
        ("gain", [(0.2, 0.1, 0.3), (0.09, 0.05, 0.4)], 0.1, "sensitive"),  # below the useful size
        ("gain", [(0.2, 0.1, 0.3), (0.2, -0.1, 0.4)], 0.1, "sensitive"),  # interval includes zero
        ("gain", [(0.2, 0.1, 0.3), (-0.1, -0.2, 0.1)], 0.1, "reversed"),
        ("gain", [(0.2, 0.1, 0.3), (-0.1, -0.2, 0.1, "extension")], 0.1, "sensitive"),
        ("gain", [(0.2, 0.1, 0.3), (-0.1, -0.2, 0.1, "sap", False)], 0.1, "robust"),  # not counted
        ("gain", [(0.2, 0.1, 0.3), (np.nan, np.nan, np.nan)], 0.1, "unresolved"),
        ("decline", [(-0.2, -0.3, -0.1)], None, "robust"),
        ("decline", [(-0.2, -0.3, 0.1)], None, "sensitive"),
        ("not_shown", [(0.01, -0.01, 0.04)], 0.05, "robust"),
        ("not_shown", [(0.01, -0.01, 0.09)], 0.05, "unresolved"),  # a wide interval is no proof
        ("not_shown", [(0.06, -0.01, 0.09)], 0.05, "sensitive"),
        ("not_shown", [(0.09, 0.06, 0.12)], 0.05, "reversed"),
        ("not_shown", [(0.01, -0.01, 0.04), (np.nan, np.nan, np.nan)], 0.05, "unresolved"),
        ("statement", [(1, 1, 1, "sap", True, True)] * 2, None, "robust"),
        ("statement", [(1, 1, 1, "sap", True, True), (1, 1, 1, "sap", True, False)], None, "sensitive"),
        ("statement", [(1, 1, 1, "sap", True, False)], None, "reversed"),
        ("statement", [(1, 1, 1, "sap", False, True)], None, "unresolved"),
    ],
)
def test_labels_follow_the_written_rules(kind, rows, threshold, expected):
    assert label(kind, rows, threshold) == expected


def test_the_specification_lists_every_conclusion_and_the_plans_values():
    text = (ROOT / "docs/PHASE_7_SPECIFICATION.md").read_text(encoding="utf-8")
    for key in SETTINGS["conclusions"]:
        assert f"| {key} |" in text, key
    assert {-0.25, -0.5, -0.75, -1.0} < set(SETTINGS["r1"]["shifts_db"])
    planned = {k for k, v in SETTINGS["r5"].items() if v["status"] == "sap"} - {"main"}
    assert planned == {
        "cutoff_4",
        "high_exams_kept",
        "history_4",
        "history_5",
        "first_dropped",
        "linked_removed",
    }
    assert SETTINGS["r4"]["noises"] == ["constant", "level", "heavy_tails"]
