"""Phase 6A from the command line, with very few trials. Needs R for the lme4 comparison."""

import json
import os
import shlex
import shutil

import pandas as pd
import pytest

from conftest import REPO, fingerprint
from ophthastat.cli import main

RSCRIPT = shlex.split(os.environ.get("OPHTHASTAT_RSCRIPT", "Rscript"), posix=os.name != "nt")[0]
pytestmark = [
    pytest.mark.needs_r,
    pytest.mark.skipif(shutil.which(RSCRIPT) is None, reason="R is not installed here"),
]


@pytest.fixture(scope="module")
def finished(tmp_path_factory):
    root = tmp_path_factory.mktemp("phase6a")
    shutil.copytree(REPO / "config", root / "config")
    shutil.copytree(REPO / "r", root / "r")
    shutil.copytree(REPO / "results", root / "results")
    before = fingerprint(root / "results")
    assert main(["--root", str(root), "phase6a", "--scale", "0.004", "--workers", "2"]) == 0
    assert fingerprint(root / "results") == before, "a quick run changed the production results"
    return root / "scratch" / "smoke" / "results" / "phase6a"


def test_python_and_lme4_give_the_same_mixed_model(finished):
    d = pd.read_csv(finished / "mixed_model_reference.csv")
    assert d.agrees.all() and len(d) == 8


def test_every_result_with_an_effect_carries_the_label(finished):
    label = "Simulated: hypothetical treatment effect."
    for name in ("type_i_error", "estimation", "power", "sample_size", "sample_size_checks", "design_curves",
                 "scenarios"):  # fmt: skip
        assert (pd.read_csv(finished / f"{name}.csv").label == label).all(), name


def test_every_scenario_is_accounted_for(finished):
    scenarios = set(pd.read_csv(finished / "scenarios.csv").scenario)
    for name in ("type_i_error", "estimation"):
        d = pd.read_csv(finished / f"{name}.csv")
        assert set(d.scenario) == scenarios
        assert (d.replicates == 40).all() and d.failed.notna().all()


def test_the_manifest_says_it_was_only_a_trial_run(finished):
    m = json.loads((finished / "manifest.json").read_text(encoding="utf-8"))
    assert m["status"].startswith("trial run")
    assert m["protected_access_log_exists"] is False
    assert len(list((finished / "figures").glob("*.png"))) == 11


def test_no_patient_level_file_is_written_to_results(finished):
    for path in finished.glob("*.csv"):
        assert not {"patient", "patient_id", "eye_id"} & set(pd.read_csv(path, nrows=1).columns)
