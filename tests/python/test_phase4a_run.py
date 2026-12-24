"""The whole of Phase 4A on made-up files. Needs R; set OPHTHASTAT_RSCRIPT if it is not on PATH."""

import json
import os
import shlex
import shutil

import numpy as np
import pandas as pd
import pytest
import yaml

from conftest import REPO, fingerprint, grape_sheets, make_project
from ophthastat import phase4a, pipeline

RSCRIPT = shlex.split(os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript"), posix=os.name != "nt")[0]
pytestmark = [
    pytest.mark.needs_r,
    pytest.mark.skipif(shutil.which(RSCRIPT) is None, reason="R is not installed here"),
]


def made_up_grape(patients=60):
    """The usual fixture, with predictors that differ between eyes. Patients 1 to 3 stay special."""
    sheets, rng = grape_sheets(patients=patients, seed=5), np.random.default_rng(6)
    base, follow = sheets["Baseline"], sheets["Follow-up"]
    n = len(base) - 2
    base.iloc[2:, 2] = np.repeat(rng.integers(25, 75, patients), 2)
    base.iloc[2:, 5] = rng.integers(480, 600, n)
    pressure = rng.integers(10, 28, n)
    base.iloc[2:, 4] = pressure
    follow.iloc[2:, 4] = np.where(follow.iloc[2:, 2] == 1, np.repeat(pressure, 4), 16)
    free = np.arange(2 + 6, len(base))
    base.iloc[free, 11] = rng.integers(62, 110, len(free))
    # Eyes differ in level; otherwise there is no intercept variance and beta-star is undefined.
    level = np.repeat(rng.normal(0, 3, patients), 2) + rng.normal(0, 2, n)
    for sheet, shift in ((base, level), (follow, np.repeat(level, 4))):
        values = sheet.iloc[2:, -61:].astype(float)
        moved = values.add(shift, axis=0).clip(lower=0).round()
        sheet.iloc[2:, -61:] = moved.where(values >= 0, values)
    return sheets


@pytest.fixture(scope="module")
def finished(tmp_path_factory):
    project = make_project(tmp_path_factory.mktemp("phase4a"), grape=made_up_grape())
    shutil.copytree(REPO / "r", project.root / "r")
    path = project.root / "config" / "biomarker_models.yaml"
    settings = yaml.safe_load(path.read_text(encoding="utf-8"))
    # Patient 1 has no RNFL, patient 2 is under the floor, patient 3 has angle closure.
    settings["expected"] = {"main": {"patients": 58, "eyes": 116, "exams": 464}}
    settings["structure_rule"] = "full"
    settings["validation"]["coverage"].update(replicates=2, resamples=10)
    settings["validation"]["imputation"].update(replicates=2, datasets=2, iterations=2)
    settings["bootstrap"].update(main=30, sensitivity=20)
    settings["imputation"].update(datasets=3, iterations=3, resamples_per_dataset=10)
    settings["validation"]["replicates"] = 12
    settings["post_hoc_validation"]["replicates"] = 3
    settings["validation"]["scenarios"]["many_patients"] = {"patients": 116, "replicates": 2}
    path.write_text(yaml.safe_dump(settings), encoding="utf-8")
    pipeline.run(project)
    with pytest.raises(phase4a.ValidationGateError):
        phase4a.phase4a(project, stages=["inputs", "fit"])
    phase4a.phase4a(project, stages=["inputs", *phase4a.VALIDATION])
    gate = project.results / "phase4a" / "validation_gate.json"
    found = json.loads(gate.read_text())
    found["structures"]["full"]["passed"] = True  # twelve data sets cannot decide this
    gate.write_text(json.dumps(found))
    phase4a.phase4a(project, stages=["fit", "validate_post_hoc", "figures"])
    return project


def test_a_quick_run_changes_no_production_file(finished):
    kept = fingerprint(finished.results), fingerprint(finished.artifacts)
    phase4a.phase4a(finished, scale=0.2)  # every stage, with the gate of the full-size validation
    assert (fingerprint(finished.results), fingerprint(finished.artifacts)) == kept
    quick = finished.writing_to("smoke").results / "phase4a"
    assert len(list(quick.glob("*.csv"))) == len(list((finished.results / "phase4a").glob("*.csv")))
    assert json.loads((quick / "manifest.json").read_text())["output"] == "smoke"


def table(project, name):
    return pd.read_csv(project.results / "phase4a" / f"{name}.csv", keep_default_na=False, na_values=[""])


def test_the_three_estimands_always_appear_together(finished):
    d = table(finished, "estimates")
    for _, part in d.groupby(["analysis", "predictor"]):
        assert {"beta_star", "b3", "later"} <= set(part.estimand)
        assert part[["estimate", "low", "high"]].notna().all().all()
    assert set(d[d.analysis == "e2_all_open_angle"].predictor) == {"cct", "age", "iop"}


def test_a_failed_gate_stops_the_fit(finished):
    path = finished.results / "phase4a" / "validation_gate.json"
    kept = path.read_text()
    path.write_text(kept.replace("true", "false"))
    try:
        with pytest.raises(phase4a.ValidationGateError):
            phase4a.phase4a(finished, stages=["fit"])
    finally:
        path.write_text(kept)


def test_validation_never_sees_an_outcome(finished):
    design = pd.read_parquet(phase4a.folder(finished) / "inputs" / "design.parquet")
    assert set(design) == {"patient_id", "eye_id", "visit", "t"}


def test_every_failure_and_refit_is_counted(finished):
    d = table(finished, "bootstrap_stability")
    assert (d.resamples == np.where(d.analysis == "main", 30, 20)).all()
    assert d[["failed", "singular"]].notna().all().all()
    assert len(table(finished, "model_attempts")) >= 2 * d.analysis.nunique()


def test_no_identity_reaches_a_result(finished):
    eyes = pd.read_parquet(phase4a.folder(finished) / "inputs" / "eyes.parquet")
    ids = {*eyes.eye_id.astype(str), *eyes.patient_id.astype(str)}
    for path in (finished.results / "phase4a").glob("*.csv"):
        d = pd.read_csv(path, dtype=str)
        assert not {"patient_id", "eye_id"} & set(d.columns), path.name
        assert not any(ids & set(d[c].dropna()) for c in d if c != "n"), path.name


def test_the_run_never_opens_uwhvf(finished):
    log = finished.root / "governance"
    assert not log.exists()
    manifest = json.loads((finished.results / "phase4a" / "manifest.json").read_text())
    assert set(manifest["stages"]) == set(phase4a.STAGES)


def test_all_figures_are_drawn(finished):
    names = {p.stem for p in (finished.results / "phase4a" / "figures").glob("*.png")}
    assert len(names) == 10
