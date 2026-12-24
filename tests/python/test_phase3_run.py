"""Phase 3 on made-up files. Needs R with cmdstanr, and CmdStan."""

import json
import os
import shlex
import shutil
import subprocess

import pandas as pd
import pytest
import yaml

from conftest import REPO, fingerprint, grape_sheets, make_project, uwhvf_frame
from ophthastat import phase3, pipeline
from ophthastat.phase2 import ModelRunError


def stan_is_here() -> bool:
    command = shlex.split(os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript"), posix=os.name != "nt")
    if shutil.which(command[0]) is None:
        return False
    return (
        subprocess.run([*command, "-e", "cmdstanr::cmdstan_version()"], capture_output=True).returncode == 0
    )


pytestmark = [
    pytest.mark.needs_r,
    pytest.mark.needs_stan,
    pytest.mark.skipif(not stan_is_here(), reason="R with cmdstanr and CmdStan is not installed here"),
]


@pytest.fixture(scope="module")
def finished(tmp_path_factory):
    project = make_project(
        tmp_path_factory.mktemp("phase3"),
        uwhvf=uwhvf_frame(patients=130, seed=11),
        grape=grape_sheets(patients=40, seed=5),
    )
    for name in ("r", "stan"):
        shutil.copytree(REPO / name, project.root / name)
    path = project.root / "config" / "bayesian_models.yaml"
    s = yaml.safe_load(path.read_text(encoding="utf-8"))
    s["sbc"]["models"] = {"M3": 1, "M4": 1}
    s["sbc"]["patients"] = {"M3": 30, "M4": 30}
    s["recovery"]["scenarios"] = {k: s["recovery"]["scenarios"][k] for k in ("gaussian", "skewed")}
    s["recovery"]["base_design"]["patients"] = 40
    s["forecast"].update(draws=60, repeats=1, tasks=["min3"])
    path.write_text(yaml.safe_dump(s), encoding="utf-8")
    path = project.root / "config" / "models.yaml"
    models = yaml.safe_load(path.read_text(encoding="utf-8"))
    models["cross_validation"].update(folds=4, repeats=1)
    path.write_text(yaml.safe_dump(models), encoding="utf-8")
    path = project.root / "config" / "biomarker_models.yaml"
    grape = yaml.safe_load(path.read_text(encoding="utf-8"))
    grape["expected"] = {"main": {"patients": 38, "eyes": 76, "exams": 304}}
    path.write_text(yaml.safe_dump(grape), encoding="utf-8")
    pipeline.run(project)
    shutil.copytree(REPO / "results", project.results, dirs_exist_ok=True)
    before = fingerprint(project.results)
    stages = ["inputs", "versions", "prior", "sbc", "recovery", "fit", "crossval", "tables"]
    phase3.phase3(project, scale=0.01, stages=stages)
    assert fingerprint(project.results) == before, "a quick run changed the production results"
    assert not (project.artifacts / "phase3").exists()
    return project.writing_to("smoke")


def table(project, name):
    return pd.read_csv(project.results / "phase3" / f"{name}.csv")


def test_m3_and_m4_are_scored_on_the_same_eyes(finished):
    d = table(finished, "cv_performance")
    assert set(d.model) == {"M3", "M4"}
    assert (d.groupby("task")[["patients", "eyes"]].nunique() == 1).all(axis=None)


def test_every_fit_leaves_a_diagnostic_row(finished):
    d = table(finished, "diagnostics")
    folds = d[d.run == "cross-validation"]
    assert folds.groupby("model").fold.nunique().tolist() == [4, 4]
    assert d.computation_ok.notna().all() and d.highest_rhat.notna().any()


def test_real_outcomes_need_the_synthetic_checks_first(finished):
    ranks = phase3.folder(finished) / "r" / "sbc_M4.parquet"
    hidden = ranks.with_suffix(".hidden")
    ranks.rename(hidden)
    try:
        with pytest.raises(ModelRunError, match="sbc_M4"):
            phase3.phase3(finished.writing_to("production"), scale=0.01, stages=["fit"])
    finally:
        hidden.rename(ranks)


def test_stan_refuses_a_protected_patient(finished):
    path = phase3.folder(finished) / "inputs" / "exams.parquet"
    before = path.read_bytes()
    split = pd.read_parquet(finished.private / "uwhvf_split.parquet")
    stranger = split.patient_id[split.partition == "protected"].iloc[0]
    exams = pd.read_parquet(path)
    other_eye, other_patient = exams.eye_id.to_numpy(copy=True), exams.patient_id.to_numpy(copy=True)
    other_eye[0], other_patient[0] = f"{stranger}:R", stranger
    try:
        for changed in (
            exams.assign(eye_id=other_eye, patient_id=other_patient),
            exams.assign(patient_id=other_patient),
        ):
            changed.to_parquet(path, index=False)
            with pytest.raises(ModelRunError):
                phase3.run_r(finished, "fit", 0.01)
    finally:
        path.write_bytes(before)


def test_the_manifest_says_what_ran(finished):
    m = json.loads((finished.results / "phase3" / "manifest.json").read_text(encoding="utf-8"))
    assert m["output"] == "smoke" and m["stages"]["fit"]["scale"] == 0.01
    assert m["software"]["CmdStan"] == "2.39.0"
    assert m["protected_access_log_exists"] is False


def test_no_patient_number_reaches_the_results(finished):
    exams = pd.read_parquet(phase3.folder(finished) / "inputs" / "exams.parquet")
    names = set(exams.eye_id) | set(exams.patient_id)
    for path in (finished.results / "phase3").glob("*.csv"):
        cells = pd.read_csv(path, dtype=str).to_numpy().ravel()
        assert not names & set(cells), path.name
