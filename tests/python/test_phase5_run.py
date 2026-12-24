"""The whole of Phase 5 on made-up files. Needs R; set OPHTHASTAT_RSCRIPT if it is not on PATH."""

import json
import os
import shlex
import shutil

import numpy as np
import pandas as pd
import pytest
import yaml

from conftest import REPO, fingerprint, make_project, uwhvf_frame
from ophthastat import phase5, pipeline, risk_inputs
from ophthastat.access import load
from ophthastat.split import SplitError

RSCRIPT = shlex.split(os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript"), posix=os.name != "nt")[0]
pytestmark = [
    pytest.mark.needs_r,
    pytest.mark.skipif(shutil.which(RSCRIPT) is None, reason="R is not installed here"),
]


def made_up_fields():
    frame = uwhvf_frame(patients=150, seed=21)
    frame["PSD"] = np.random.default_rng(22).uniform(1.5, 12, len(frame)).round(2)
    return frame


@pytest.fixture(scope="module")
def finished(tmp_path_factory):
    project = make_project(tmp_path_factory.mktemp("phase5"), uwhvf=made_up_fields())
    shutil.copytree(REPO / "r", project.root / "r")
    pipeline.run(project)
    eyes = load(project, "uwhvf", "risk_landmarks")
    path = project.root / "config" / "risk_models.yaml"
    s = yaml.safe_load(path.read_text(encoding="utf-8"))
    s["expected"] = {"patients": eyes.patient_id.nunique(), "eyes": len(eyes)}
    s["cross_validation"].update(folds=4, repeats=2)
    s["bootstrap"]["resamples"] = 60
    s["benchmarks"]["boosting"].update(trees=[0, 5], leaves=[2], minimum_leaf=5)
    s["negative_controls"].update(mixed=8, benchmarks=3)
    s["reliability"]["draws"], s["h3_power"]["trials"] = 2, 200
    s["subgroups"]["minimum_patients"] = 5
    s["outcome"]["fast_db_per_year"] = -0.2  # made-up eyes hardly change; some must count as fast
    rule = s["synthetic"]
    rule.update(replicates=6, benchmark_replicates=2, patients=80, new_patients=40)
    rule["benchmark_scenarios"] = ["no_signal"]
    rule["scenarios"] = {k: rule["scenarios"][k] for k in ("no_signal", "weak")}
    rule["gate"].update(linear=["weak"], no_signal=["no_signal"])
    path.write_text(yaml.safe_dump(s), encoding="utf-8")
    with pytest.raises(phase5.RiskGateError, match="run the synthetic validation"):
        phase5.phase5(project, stages=["inputs", "develop"])
    phase5.phase5(project, stages=["synthetic", "validate"])
    gate = project.results / "phase5" / "validation_gate.json"
    found = json.loads(gate.read_text()) | {"passed": False}
    gate.write_text(json.dumps(found))
    with pytest.raises(phase5.RiskGateError, match="did not pass"):
        phase5.phase5(project, stages=["develop"])
    gate.write_text(json.dumps(found | {"passed": True}))  # six data sets cannot decide this
    phase5.phase5(project, stages=["develop", "controls", "tables", "figures"])
    return project


def table(project, name):
    return pd.read_csv(project.results / "phase5" / f"{name}.csv")


def test_a_quick_run_changes_no_production_file(finished):
    kept = fingerprint(finished.results), fingerprint(finished.artifacts)
    phase5.phase5(
        finished, scale=0.5, stages=["inputs", "synthetic", "validate", "develop", "controls", "tables"]
    )
    assert (fingerprint(finished.results), fingerprint(finished.artifacts)) == kept
    quick = finished.writing_to("smoke").results / "phase5"
    assert json.loads((quick / "manifest.json").read_text())["output"] == "smoke"


def test_all_models_are_scored_on_the_same_eyes(finished):
    d = table(finished, "repeats")
    assert not {"t", "p"} & set(d.columns), "no p-value on development data"
    assert set(d.model) >= {"H3", "severity_only", "ridge", "boosting", "logistic"}
    assert d.eyes.nunique() == 1 and d.patients.nunique() == 1


def test_h3_scores_match_a_direct_calculation(finished):
    folder = phase5.folder(finished)
    eyes = pd.read_parquet(folder / "inputs" / "eyes.parquet")
    eyes = eyes[eyes.run == "repeat_1"].set_index("eye_id")
    p = pd.read_parquet(folder / "r" / "development_predictions.parquet")
    p = p[(p.run == "repeat_1") & (p.model == "H3")].set_index("eye_id")["mean"]
    model, base = [], []
    for patient, d in eyes.groupby("patient_id"):
        train = eyes[eyes.fold != d.fold.iloc[0]]
        assert patient not in set(train.patient_id)
        centre = train.groupby("patient_id").y.mean().mean()
        model.append(((d.y - p[d.index]) ** 2).mean())
        base.append(((d.y - centre) ** 2).mean())
    got = table(finished, "performance").query("model == 'H3' and measure == 'r2'").estimate.item()
    assert got == pytest.approx(1 - np.mean(model) / np.mean(base), rel=1e-4)


def test_no_protected_patient_is_in_any_file(finished):
    split = pd.read_parquet(finished.private / "uwhvf_split.parquet").set_index("patient_id").partition
    for path in phase5.folder(finished).rglob("*.parquet"):
        d = pd.read_parquet(path)
        if "patient_id" in d and not d.patient_id.str.startswith("S").all():
            assert (split.reindex(d.patient_id.unique()) == "development").all(), path


def test_protected_patients_are_refused_by_python_and_r(finished):
    split = pd.read_parquet(finished.private / "uwhvf_split.parquet")
    hidden = split.patient_id[split.partition == "protected"].iloc[0]
    source = finished.processed / "uwhvf" / "development" / "risk_predictors.parquet"
    kept = source.read_bytes()
    d = pd.read_parquet(source)
    first = d.patient_id == d.patient_id.iloc[0]
    d.loc[first, "eye_id"] = d.eye_id[first].str.replace(d.patient_id.iloc[0], hidden)
    d.loc[first, "patient_id"] = hidden
    try:
        d.to_parquet(source, index=False)
        with pytest.raises(SplitError, match="protected"):
            risk_inputs.frozen_tables(finished, risk_inputs.risk_settings(finished))
    finally:
        source.write_bytes(kept)
    path = phase5.folder(finished) / "inputs" / "eyes.parquet"
    eyes = pd.read_parquet(path)
    eyes = eyes[eyes.run == "repeat_1"].drop(columns="precision")
    eyes.loc[eyes.patient_id == eyes.patient_id.iloc[0], "patient_id"] = hidden
    eyes["eye_id"] = eyes.patient_id + eyes.eye_id.str[-2:]
    with pytest.raises(phase5.ModelRunError):
        phase5.cross_validate_in_r(finished.writing_to("smoke"), "broken", eyes)


def test_a_different_cohort_size_stops_the_run(finished):
    settings = risk_inputs.risk_settings(finished)
    settings["expected"]["eyes"] += 1
    with pytest.raises(risk_inputs.RiskInputError, match="risk cohort has"):
        risk_inputs.frozen_tables(finished, settings)


def test_only_aggregates_reach_the_results(finished):
    for path in (finished.results / "phase5").glob("*"):
        if path.suffix in {".csv", ".json"}:
            text = path.read_text(encoding="utf-8")
            assert "uwhvf:" not in text and "eye_id" not in text and "patient_id" not in text, path
    export = json.loads((finished.results / "phase5" / "enrichment_inputs.json").read_text())
    assert {"accuracy", "selection", "label"} <= set(export)
    assert "H3, patients, faster_predicted" in export["selection"]
