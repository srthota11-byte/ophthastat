"""Phase 3: scoring of mixture forecasts, calibration tests, and the guards of the driver."""

import dataclasses

import numpy as np
import pandas as pd
import pytest

from conftest import REPO
from ophthastat import mixture, phase3, phase3_tables, scoring
from ophthastat.config import Project
from ophthastat.phase2 import ModelRunError


@pytest.fixture
def forecast():
    rng = np.random.default_rng(1)
    return rng.normal(-8, 1, (40, 300)), rng.gamma(9, 0.2, (40, 300)), rng.normal(-8, 3, 40)


def components(mean, sd, eyes):
    eye, draw = np.meshgrid(np.arange(len(eyes)), np.arange(mean.shape[1]), indexing="ij")
    return pd.DataFrame(
        {"eye_id": np.array(eyes)[eye.ravel()], "draw": draw.ravel(), "mean": mean.ravel(), "sd": sd.ravel()}
    )


def test_a_mixture_of_equal_parts_scores_like_one_normal(forecast):
    _, _, y = forecast
    mean, sd = np.full((40, 50), -7.5), np.full((40, 50), 1.8)
    assert np.allclose(mixture.crps(y, mean, sd), scoring.crps_normal(y, -7.5, 1.8), atol=1e-5)
    assert np.allclose(mixture.quantile(0.975, mean, sd), -7.5 + 1.959964 * 1.8, atol=1e-5)


def test_mixture_scores_agree_with_a_large_sample(forecast):
    mean, sd, y = (x[:4] for x in forecast)
    rng = np.random.default_rng(2)
    x = np.sort(
        (mean[..., None] + sd[..., None] * rng.normal(size=(*mean.shape, 1000))).reshape(4, -1), axis=1
    )
    n = x.shape[1]
    spread = (x * (2 * np.arange(1, n + 1) - n - 1)).sum(axis=1) / n**2
    assert np.allclose(mixture.crps(y, mean, sd), np.abs(x - y[:, None]).mean(axis=1) - spread, atol=0.01)
    assert np.allclose(mixture.quantile(0.05, mean, sd), np.quantile(x, 0.05, axis=1), atol=0.02)
    assert np.allclose(mixture.cdf(y, mean, sd), (x <= y[:, None]).mean(axis=1), atol=0.003)


def test_scores_do_not_depend_on_row_order_and_need_every_eye(forecast):
    mean, sd, y = forecast
    eyes = [f"e{i:02d}" for i in range(40)]
    targets = pd.DataFrame({"eye_id": eyes, "patient_id": [f"p{i // 2}" for i in range(40)], "y": y})
    rows = components(mean, sd, eyes)
    a = phase3_tables.score(rows, targets)
    b = phase3_tables.score(rows.sample(frac=1, random_state=1), targets.sample(frac=1, random_state=2))
    numbers = [c for c in a if c not in ("eye_id", "patient_id")]
    assert np.allclose(a[numbers], b.set_index("eye_id").loc[a.eye_id, numbers])
    with pytest.raises(scoring.UnpairedError):
        phase3_tables.score(rows[rows.eye_id != "e00"], targets)


def test_the_target_changes_scores_but_no_forecast(forecast):
    mean, sd, y = forecast
    eyes = [f"e{i:02d}" for i in range(40)]
    targets = pd.DataFrame({"eye_id": eyes, "patient_id": eyes, "y": y})
    a = phase3_tables.score(components(mean, sd, eyes), targets)
    b = phase3_tables.score(components(mean, sd, eyes), targets.assign(y=y + 5))
    assert np.allclose(a["median"], b["median"]) and np.allclose(a.width95, b.width95)
    assert not np.allclose(a.crps, b.crps)


def test_uniform_ranks_pass_and_biased_ranks_fail():
    rng = np.random.default_rng(3)
    good = phase3_tables.rank_test(rng.integers(0, 100, 1000), 99, 20)
    assert good["p"] > 0.001 and good["largest_gap"] < 1.5 * good["gap_expected_95"]
    narrow = np.clip(rng.normal(50, 20, 1000).round(), 0, 99)  # posteriors that are too wide
    assert phase3_tables.rank_test(narrow, 99, 20)["p"] < 1e-6
    shifted = np.minimum(rng.integers(0, 115, 1000), 99)  # posteriors that sit too low
    assert phase3_tables.rank_test(shifted, 99, 20)["p"] < 1e-6


def test_holm_adjustment():
    assert np.allclose(phase3_tables.holm(np.array([0.01, 0.04, 0.03])), [0.03, 0.06, 0.06])


def test_real_outcomes_wait_for_the_synthetic_checks(tmp_path):
    project = dataclasses.replace(Project.load(REPO), root=tmp_path)
    for stage in sorted(phase3.REAL_DATA):
        with pytest.raises(ModelRunError, match="first run the synthetic checks"):
            phase3.require_synthetic_checks(project, stage)
    for stage in ("prior", "sbc", "recovery", "slopes"):
        phase3.require_synthetic_checks(project, stage)
    (project.artifacts / "phase3" / "r").mkdir(parents=True)
    for name in phase3.BEFORE_REAL_DATA:
        (project.artifacts / "phase3" / "r" / f"{name}.parquet").touch()
    phase3.require_synthetic_checks(project, "fit")


def test_every_stage_is_known_and_real_data_stages_are_listed():
    assert set(phase3.REAL_DATA) < set(phase3.STAGES)
    text = (REPO / "r" / "phase3.R").read_text(encoding="utf-8")
    for stage in phase3.R_STAGES:
        assert f'step == "{stage}"' in text


def test_the_subset_depends_on_patient_numbers_only():
    patients = [f"p{i}" for i in range(50)]
    a = phase3.by_hash(patients, 1, 10)
    assert a == phase3.by_hash(patients[::-1] * 2, 1, 10) and len(set(a)) == 10
    assert a != phase3.by_hash(patients, 2, 10)


def test_settings_keep_the_plan():
    s = phase3.settings_of(Project.load(REPO))
    assert s["priors"]["slope"] == {"mean": -0.3, "sd": 0.5, "source": "plan"}
    assert s["priors"]["residual_sd"]["scale"] == 2 and s["priors"]["slope_sd"]["scale"] == 0.5
    assert s["interpretation"] == {"rhat_below": 1.01, "ess_above": 400, "maximum_divergences": 0}
    assert s["h2"]["threshold_db"] == 0.05
    assert len(set(s["seeds"].values())) == len(s["seeds"])


def test_committed_tables_hold_no_identifier_or_small_group():
    for path in sorted((REPO / "results" / "phase3").glob("*.csv")):
        d = pd.read_csv(path)
        assert not {"eye_id", "patient_id", "source_eye_id"} & set(d.columns), path.name
        if "patients" in d:
            assert d.patients.min() >= 20, path.name


def test_the_confirmatory_test_follows_the_plan():
    rng = np.random.default_rng(4)
    gain = pd.Series(rng.normal(0.1, 0.6, 300))
    a = scoring.confirmatory_test(gain, 5000, 1)
    assert a["p"] < 0.05 and abs(a["p"] - a["p_sign_flip"]) < 0.02
    b = scoring.confirmatory_test(-gain, 5000, 1)  # a clear difference in the wrong direction
    assert b["p"] == 1 and b["p_sign_flip"] == 1
    null = [
        scoring.confirmatory_test(pd.Series(rng.normal(0, 1, 50)), 200, i)["p"] < 0.05 for i in range(400)
    ]
    assert np.mean(null) < 0.05  # one direction only, so about 2.5%
