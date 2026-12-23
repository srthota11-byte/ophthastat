import json

import numpy as np
import pandas as pd
import pytest

from ophthastat import forecast_inputs
from ophthastat.access import load
from ophthastat.cohorts import EPS
from ophthastat.forecast_inputs import build_task, make_folds, model_settings, truncated, with_history
from ophthastat.split import SplitError


@pytest.fixture(scope="module")
def prepared(built):
    forecast_inputs.prepare(built)
    folder = forecast_inputs.folder(built)
    return {p.stem: pd.read_parquet(p) for p in folder.rglob("*.parquet")}


def test_folds_are_fixed_by_patient_and_reproducible():
    patients = [f"uwhvf:{i}" for i in range(1, 104)]
    a = make_folds(patients, 10, 2, 7)
    pd.testing.assert_frame_equal(a, make_folds(list(reversed(patients)) * 2, 10, 2, 7))
    first = a[a.repeat_id == 1]
    assert first.patient_id.is_unique and set(first.fold) == set(range(1, 11))
    assert first.fold.value_counts().max() - first.fold.value_counts().min() <= 1
    second = a[a.repeat_id == 2].set_index("patient_id").fold
    assert (first.set_index("patient_id").fold != second.loc[first.patient_id]).mean() > 0.5
    # Fixed values: a change of algorithm would silently change every result.
    assert first.set_index("patient_id").fold[["uwhvf:1", "uwhvf:2", "uwhvf:3"]].tolist() == [2, 9, 2]


def test_both_eyes_of_a_patient_share_a_fold(prepared):
    folds = prepared["folds"]
    eyes = prepared["tasks"].merge(folds[folds.repeat_id == 1], on="patient_id", how="left")
    assert eyes.fold.notna().all()
    assert (eyes.groupby("patient_id").fold.nunique() == 1).all()


def test_no_protected_patient_reaches_the_model_inputs(built, prepared):
    split = pd.read_parquet(built.private / "uwhvf_split.parquet")
    protected = set(split.patient_id[split.partition == "protected"])
    for name in ("exams", "tasks", "histories", "folds", "targets", "timing"):
        assert not protected & set(prepared[name].patient_id), name


def test_an_injected_protected_patient_stops_the_run(built, monkeypatch):
    split = pd.read_parquet(built.private / "uwhvf_split.parquet")
    path = built.processed / "uwhvf" / "development" / "visits.parquet"
    original = path.read_bytes()
    visits = pd.read_parquet(path)
    stranger = split.patient_id[split.partition == "protected"].iloc[0]
    leaked = visits.iloc[[0]].assign(patient_id=stranger, eye_id=f"{stranger}:R")
    try:
        pd.concat([visits, leaked]).to_parquet(path, index=False)
        with pytest.raises(SplitError, match="protected"):
            forecast_inputs.prepare(built)
    finally:
        path.write_bytes(original)


def test_target_values_are_kept_apart_from_everything_r_reads(built, prepared):
    folder = forecast_inputs.folder(built)
    assert [p.name for p in (folder / "targets").iterdir()] == ["targets.parquet"]
    assert set(prepared["tasks"].columns) == set(forecast_inputs.TASK_COLUMNS)
    script = (built.root / "config").parent / "r"
    assert not script.exists() or "targets" not in (script / "phase2.R").read_text(encoding="utf-8")
    joined = prepared["histories"].merge(prepared["targets"], on=["task", "eye_id"], suffixes=("", "_target"))
    own = joined[joined.same_eye]
    assert (own.t < own.t_target).all()


def test_history_is_untouched_by_later_values_in_either_eye(built):
    visits = load(built, "uwhvf", "visits")
    tasks, before, targets = build_task("min3", visits, built.study, set())
    # Replace every value after each patient's last landmark. No history may move.
    last = visits.patient_id.map(tasks.groupby("patient_id").landmark_age.max())
    changed = visits.assign(mtd_db=visits.mtd_db.where(~(visits.age_years > last + EPS), -29.0))
    after_tasks, after, after_targets = build_task("min3", changed, built.study, set())
    pd.testing.assert_frame_equal(before, after)
    pd.testing.assert_frame_equal(tasks, after_tasks)
    assert not np.allclose(targets.y, after_targets.y)
    # Control: changing an early value does move the history.
    early = visits.assign(mtd_db=visits.mtd_db - 1.0)
    assert not before.y.equals(build_task("min3", early, built.study, set())[1].y)


def test_other_eye_exams_are_dated_on_or_before_the_landmark(prepared):
    h = prepared["histories"].merge(prepared["tasks"], on=["task", "eye_id"], suffixes=("", "_task"))
    other = h[~h.same_eye]
    assert len(other) and (other.age_years <= other.landmark_age + EPS).all()
    assert (other.source_eye_id != other.eye_id).all() and (other.patient_id == other.patient_id_task).all()


def test_longer_history_moves_the_landmark_but_truncation_does_not(built):
    visits = load(built, "uwhvf", "visits")
    parts = build_task("min5", visits, with_history(built.study, 5), set())
    assert (parts[0].history_fields >= 5).all()
    tasks, history, targets = truncated("last3", 3, *parts)
    pd.testing.assert_frame_equal(
        tasks[["eye_id", "landmark_t", "target_t"]], parts[0][["eye_id", "landmark_t", "target_t"]]
    )
    assert (history.groupby("eye_id").size() == 3).all()
    assert (
        history.groupby("eye_id").t.max().loc[tasks.eye_id].to_numpy() == tasks.landmark_t.to_numpy()
    ).all()
    assert built.study["forecast"]["minimum_history_fields"] == 3  # the study rules are not modified


def test_precomputed_uwhvf_slopes_are_neither_configured_nor_read(built):
    files = [f["path"] for f in built.datasets["uwhvf"]["files"]]
    assert not [f for f in files if any(word in f.lower() for word in ("slope", "progress", "rate"))]
    assert "slope" not in " ".join(load(built, "uwhvf", "visits").columns)


def test_settings_repeat_the_plan(built):
    s = model_settings(built)
    assert [step["name"] for step in s["ladder"]] == [
        "full", "no eye correlation", "no patient correlation", "no eye slope",
    ]  # fmt: skip
    assert s["bootstrap"]["resamples"] == 10000 and s["sap_version"] == built.study["sap_version"]
    json.dumps(s)
