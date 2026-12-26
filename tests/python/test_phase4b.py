"""Phase 4B as a whole: sources, separation of the answer, trial run, rules. Synthetic data only."""

import ast
import json
import shutil

import numpy as np
import pandas as pd
import pytest

from conftest import REPO, fingerprint
from ophthastat import access, joint_data, phase4b, readers
from ophthastat.acquire import ChecksumError
from ophthastat.cli import main
from ophthastat.config import Project

MODULES = ("joint_model", "joint_data", "joint_studies", "phase4b", "phase4b_figures")
SETTINGS = joint_data.load_settings(REPO)
needs_lei = pytest.mark.skipif(
    not (REPO / "data/interim/lei_sfd/visits.parquet").is_file(), reason="needs the local LEI-SFD files"
)


def test_no_module_can_reach_real_or_protected_patients():
    for name in MODULES:
        tree = ast.parse((REPO / f"python/ophthastat/{name}.py").read_text(encoding="utf-8"))
        text = [
            n.value.lower()
            for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and isinstance(n.value, str)
        ]
        docs = {ast.get_docstring(n, clean=False) for n in ast.walk(tree)
                if isinstance(n, ast.FunctionDef | ast.ClassDef | ast.Module)}  # fmt: skip
        docs = {d.lower() for d in docs if d}
        for word in ("uwhvf", "grape", "data/protected"):
            assert not [t for t in text if word in t and t not in docs], f"{name} names {word}"
        used = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
        used |= {a.name for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) for a in n.names}
        assert not used & {"protected_gate", "open_protected", "read_uwhvf", "read_grape"}, name


def test_the_protected_set_is_refused():
    with pytest.raises(KeyError):
        access.load(Project.load(REPO), "uwhvf", "protected_visits")


@needs_lei
def test_the_answer_is_no_model_input():
    lei = joint_data.Lei(Project.load(REPO), SETTINGS["lei"]["expected"])
    with pytest.raises(ValueError):
        lei.measured("true")
    m = lei.measured("reliable")
    assert set(vars(m)) == {"patient", "field", "scan", "field_t", "scan_t"}
    assert not np.array_equal(m.field, lei.truth().field)
    assert np.abs(lei.truth("stable_reliable").field_rate).max() < 1e-12


@needs_lei
def test_a_changed_source_file_is_refused(tmp_path):
    project = Project.load(REPO)
    assert len(joint_data.check_sources(project)) == 14
    folder = tmp_path / "data/raw/lei_sfd"
    shutil.copytree(REPO / "data/raw/lei_sfd", folder)
    shutil.copytree(REPO / "config", tmp_path / "config")
    target = folder / "LEI_SFD1/true.csv"
    target.chmod(0o644)
    target.write_bytes(target.read_bytes().replace(b"1", b"2", 1))
    with pytest.raises(ChecksumError):
        readers.verified_file(Project.load(tmp_path), "lei_sfd", "LEI_SFD1/true.csv")


@needs_lei
def test_a_trial_run_is_labelled_repeatable_and_leaves_the_results_alone():
    smoke, before = REPO / "scratch/smoke/results/phase4b", fingerprint(REPO / "results")
    kept = []
    for workers in ("1", "4"):
        run = (
            "phase4b",
            "--scale",
            "0.004",
            "--workers",
            workers,
            "--stages",
            "sources",
            "simulation",
            "lei",
        )
        assert main(list(run)) == 0
        names = ("recovery", "gains", "zero_link_controls", "schedules", "lei_gains", "lei_broken_link")
        kept.append({n: (smoke / f"{n}.csv").read_bytes() for n in names})
    assert kept[0] == kept[1]
    assert fingerprint(REPO / "results") == before
    for p in smoke.glob("*.csv"):
        d = pd.read_csv(p)
        assert (d.label == phase4b.LABEL).all(), p.stem
        assert not {"patient_id", "eye_id", "person", "eye"} & set(d), f"{p.stem} has rows of single people"
    record = json.loads((smoke / "manifest_sources_simulation_lei.json").read_text())
    assert record["status"].startswith("trial run") and record["real_patient_data_read"] is False


def test_failures_are_reported():
    d = pd.DataFrame(
        {"scenario": "none", "model": "C", "replicate": range(20), "quantity": "rate_link", "estimate": 0.3,
         "low": [np.nan] * 5 + [0.1] * 15, "high": [np.nan] * 5 + [0.5] * 15,
         "converged": [False] * 4 + [True] * 16, "singular": False, "iterations": 9}
    )  # fmt: skip
    fits = phase4b.summarise_fits(d, SETTINGS, {"none": 1.0}).iloc[0]
    assert fits.replicates == 20 and fits.not_converged == 4 and fits.verdict == "flagged"
    r = phase4b.summarise_recovery(d, SETTINGS).iloc[0]
    assert r.intervals_failed == 5 and r.replicates == 20 and r.verdict == "flagged"
    assert r.excludes_zero == 1.0


def test_committed_results_are_complete_and_synthetic():
    folder = REPO / "results/phase4b"
    if not (folder / "manifest.json").is_file():
        pytest.skip("no production run yet")
    record = json.loads((folder / "manifest.json").read_text())
    assert record["status"] == "complete" and not record["uncommitted_code"]
    controls = pd.read_csv(folder / "zero_link_controls.csv")
    wanted = {k for k, v in SETTINGS["simulation"]["scenarios"].items() if "control" in v}
    assert set(controls.scenario) == wanted
    gains = pd.read_csv(folder / "gains.csv")
    assert set(gains.scenario) == set(SETTINGS["simulation"]["scenarios"])
    assert (gains.replicates == SETTINGS["simulation"]["replicates"]).all()
