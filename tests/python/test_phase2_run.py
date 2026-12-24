"""The whole of Phase 2 on made-up files. Needs R; set OPHTHASTAT_RSCRIPT if it is not on PATH."""

import json
import os
import shlex
import shutil

import pandas as pd
import pytest
import yaml

from conftest import REPO, fingerprint, make_project, uwhvf_frame
from ophthastat import phase2, pipeline
from ophthastat.forecast_inputs import folder, prepare

RSCRIPT = shlex.split(os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript"), posix=os.name != "nt")[0]
pytestmark = [
    pytest.mark.needs_r,
    pytest.mark.skipif(shutil.which(RSCRIPT) is None, reason="R is not installed here"),
]


@pytest.fixture(scope="module")
def finished(tmp_path_factory):
    project = make_project(tmp_path_factory.mktemp("phase2"), uwhvf=uwhvf_frame(patients=130, seed=11))
    shutil.copytree(REPO / "r", project.root / "r")
    path = project.root / "config" / "models.yaml"
    settings = yaml.safe_load(path.read_text(encoding="utf-8"))
    settings["bootstrap"]["resamples"] = 200
    settings["parameter_bootstrap"]["resamples"] = 4
    settings["cross_validation"].update(folds=4, repeats=2)
    settings["h1_power"]["trials"] = 2000
    path.write_text(yaml.safe_dump(settings), encoding="utf-8")
    pipeline.run(project)
    shutil.copytree(REPO / "results" / "phase2", project.results / "phase2")
    before = fingerprint(project.results)
    phase2.phase2(project, replicates=3)
    assert fingerprint(project.results) == before, "a quick run changed the production results"
    assert not (project.artifacts / "phase2").exists()
    return project.writing_to("smoke")


def table(project, name):
    return pd.read_csv(project.results / "phase2" / f"{name}.csv")


def test_every_model_is_scored_on_the_same_eyes(finished):
    d = table(finished, "cv_performance")
    main = d[(d.task == "min3") & (d.use == "own_eye")]
    assert set(main.model) == {"M0", "M1", "M2", "M3", "M7"}
    assert (d.groupby("task").eyes.nunique() == 1).all()


def test_r_and_python_agree(finished):
    d = table(finished, "implementations_forecasts")
    assert d.largest_mean_difference.max() < 1e-6 and d.largest_sd_difference.max() < 1e-6
    s = table(finished, "implementations_synthetic").set_index("quantity")
    assert s.largest_difference["slope_db_per_year"] < 0.001


def test_r_never_needs_the_target_values(finished):
    out = folder(finished)
    before = pd.read_parquet(out / "r/predictions.parquet")
    shutil.move(out / "targets", out / "hidden")
    try:
        phase2.run_r(finished, "crossval")
    finally:
        shutil.move(out / "hidden", out / "targets")
    pd.testing.assert_frame_equal(before, pd.read_parquet(out / "r/predictions.parquet"))


def test_r_refuses_a_protected_patient(finished):
    out = folder(finished)
    split = pd.read_parquet(finished.private / "uwhvf_split.parquet")
    stranger = split.patient_id[split.partition == "protected"].iloc[0]
    exams = pd.read_parquet(out / "inputs/exams.parquet")
    try:
        exams.assign(patient_id=stranger, eye_id=f"{stranger}:R").to_parquet(out / "inputs/exams.parquet")
        with pytest.raises(phase2.ModelRunError):
            phase2.run_r(finished, "crossval")
    finally:
        prepare(finished)


def test_results_are_aggregate_and_traceable(finished):
    out = finished.results / "phase2"
    for path in out.glob("*.csv"):
        assert "uwhvf:" not in path.read_text(encoding="utf-8"), path.name
        assert not {"patient_id", "eye_id"} & set(pd.read_csv(path).columns), path.name
    m = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert m["status"] == "smoke run" and m["protected_access_log_exists"] is False
    assert {
        "git_commit",
        "sap_version",
        "split_membership_sha256",
        "dataset_files",
        "seeds",
        "software",
    } <= set(m)
    export = json.loads((out / "trial_simulation_parameters.json").read_text(encoding="utf-8"))
    assert "Not untreated natural history" in export["label"]
    assert len(list((out / "figures").glob("*.png"))) == 8
